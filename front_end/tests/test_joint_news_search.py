import io
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import call, patch

import mcp.combined_search_v1.service as joint
from mcp.local_search.service import _utc_timestamp, digest, serve, load_context
from env.runtime.evaluation import _search_receipts, _capture_trace, _save_cli_events, AIHubPricePredictor
from front_end.neodata import publication_time, NeoDataClient
from mcp.local_search.review import SearchReviewFailed
from front_end.tests.test_env01_search import article
from front_end.trading_return import _case_for_cutoff, run_mcp_test, catalog

CUTOFF = "2026-10-20T07:00:00Z"
QUESTION = "2026年10月21日crude oil收盘价是多少？"


def provider_row(**changes):
    row = {"title": "crude oil inventories报告预告", "content": "分析师预计库存下降。", "source": "Fixture",
           "url": "https://example.invalid/neodata", "publishTime": 1792468800}
    row.update(changes)
    return row


def review(model, prompt, **kwargs):
    data = json.loads(prompt.split("\n", 1)[1])
    accepted, rejected = [], []
    for row in data["articles"]:
        if "已收盘99元" in row["body"] or "已收盘99元" in row["summary"]:
            rejected.append({"id": row["id"], "reason": "Direct target answer"})
        else:
            accepted.append(row["id"])
    return {"accepted_ids": accepted, "rejected": rejected}


class JointSearchTests(unittest.TestCase):
    def setUp(self):
        sleeper = patch("mcp.local_search.review.time.sleep")
        self.sleep = sleeper.start()
        self.addCleanup(sleeper.stop)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cutoff = _utc_timestamp(CUTOFF)
        self.case = _case_for_cutoff(QUESTION, self.cutoff, "all", "joint-fixture")

    def search(self, local=None, remote=None, error=None):
        with patch.object(joint.NeoDataClient, "__init__", return_value=None), \
             patch.object(joint.NeoDataClient, "search", return_value=remote or [], side_effect=error), \
             patch("front_end.trading_return._call_aihub_json", side_effect=review) as llm:
            search = joint.JointNewsSearch(self.case, local or [], self.root / "search")
            result = search.search("crude oil", 5)
        return search, result, llm

    def test_both_sources_recalled_and_answer_removed_in_body_and_summary(self):
        local = [article("safe"), article("leak", body="crude oil：已收盘99元"),
                 article("summary-leak", summary="crude oil已收盘99元")]
        search, result, llm = self.search(local, [provider_row(), provider_row(content="crude oil已收盘99元", url="https://example.invalid/leak")])
        self.assertEqual(result["status"], "ok")
        self.assertEqual({row["retrieval_source"] for row in result["articles"]}, {"local", "neodata"})
        self.assertEqual(result["returned_count"], 2)
        self.assertNotIn("已收盘99元", json.dumps(result, ensure_ascii=False))
        for call in llm.call_args_list:
            self.assertEqual(call.args[0], "gpt-6.1-sol")
            self.assertIn(QUESTION, call.args[1])
        self.assertTrue(search.tool["annotations"]["openWorldHint"])

    def test_time_code_rejects_equal_future_unknown_and_late_revision_before_llm(self):
        rows = [joint._article(article("safe"), "local")]
        for value in (CUTOFF, "2026-10-20T15:00:00+08:00", "2026-10-20T07:00:01Z", "2026-10-20", "2026-10-20T06:00:00"):
            rows.append(joint._article(article(value, published_at=value), "local"))
        rows.append(joint._article(article("revised", source_modified_at=CUTOFF), "local"))
        with patch("front_end.trading_return._call_aihub_json", side_effect=review) as llm:
            approved, gate = joint.release(QUESTION, self.cutoff, rows, self.root)
        self.assertEqual(len(approved), 1)
        self.assertEqual(gate["prefilter_rejected"], 6)
        self.assertEqual(len(json.loads(llm.call_args.args[1].split("\n", 1)[1])["articles"]), 1)

    def test_full_local_content_after_excerpt_is_checked(self):
        _, result, llm = self.search([article(body="crude oil" + "背景" * 2300 + "已收盘99元")])
        self.assertEqual(result["status"], "no_results")
        self.assertEqual(result["articles"], [])
        self.assertIn("已收盘99元", llm.call_args.args[1])

    def test_gate_failures_and_inconsistent_decisions_fail_closed(self):
        candidate = joint._article(article(), "local")
        outputs = [{"accepted_ids": [candidate["id"]], "rejected": [{"id": candidate["id"], "reason": "leak"}]},
                   {"accepted_ids": [], "rejected": []}, {"accepted_ids": ["invented"], "rejected": []},
                   {"accepted_ids": [True], "rejected": []}, RuntimeError("fixture_failure")]
        for index, output in enumerate(outputs):
            with self.subTest(index=index), patch("front_end.trading_return._call_aihub_json",
                    **({"side_effect": output} if isinstance(output, Exception) else {"return_value": output})) as llm:
                approved, gate = joint.release(QUESTION, self.cutoff, [candidate], self.root / str(index))
                self.assertEqual(approved, [])
                self.assertEqual(gate["status"], "failed")
                self.assertEqual(gate["error"]["code"], "news_review_failed")
                self.assertEqual(llm.call_count, 5)
                self.assertEqual(self.sleep.call_args_list[-4:], [call(10)] * 4)
                self.assertTrue(all(row.kwargs["request_attempts"] == 1 for row in llm.call_args_list))

    def test_transient_review_failure_recovers_and_preserves_attempt_audit(self):
        candidate = joint._article(article(), "local")
        with patch("front_end.trading_return._call_aihub_json", side_effect=[
                RuntimeError("HTTP 429"), TimeoutError(), {"accepted_ids": [candidate["id"]], "rejected": []}]) as llm:
            approved, gate = joint.release(QUESTION, self.cutoff, [candidate], self.root)
        self.assertEqual(approved, [candidate])
        self.assertEqual(gate["status"], "ok")
        self.assertEqual(llm.call_count, 3)
        self.assertEqual(self.sleep.call_args_list, [call(10)] * 2)
        retry = json.loads((self.root / "review-1/retry.json").read_text())
        self.assertEqual([row["status"] for row in retry["attempts"]], ["failed", "failed", "ok"])

    def test_combined_long_reports_reach_reviewer_and_model_in_full(self):
        local_body = "crude oil分析" * 9000 + "本地报告结尾"
        remote_body = "库存分析" * 10000 + "远端报告结尾"
        _, result, llm = self.search([article(body=local_body)], [provider_row(content=remote_body)])
        self.assertEqual(result["returned_count"], 2)
        self.assertEqual({row["body"] for row in result["articles"]}, {local_body, remote_body})
        self.assertTrue(all(row["provided_content_scope"] == "stored_body" for row in result["articles"]))
        self.assertIn(local_body, llm.call_args.args[1])
        self.assertIn(remote_body, llm.call_args.args[1])

    def test_exhaustion_is_fatal_in_mcp_and_frozen_receipt_and_latched_on_restart(self):
        with patch.object(joint.NeoDataClient, "__init__", return_value=None), \
             patch.object(joint.NeoDataClient, "search", return_value=[]), \
             patch("front_end.trading_return._call_aihub_json", side_effect=RuntimeError("HTTP 401")) as llm:
            search = joint.JointNewsSearch(self.case, [article()], self.root / "search")
            output = io.StringIO()
            serve(search, io.StringIO(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                  "params": {"name": "search_news", "arguments": {"keywords": "crude oil"}}}) + "\n"), output)
            result = json.loads(output.getvalue())["result"]
            self.assertTrue(result["isError"])
            response = json.loads(result["content"][0]["text"])
            self.assertEqual(response["status"], "failed")
            restarted = joint.JointNewsSearch(self.case, [article()], self.root / "search")
            self.assertTrue(restarted.search("other keywords")["fatal"])
            self.assertEqual(llm.call_count, 5)
        context = {"case": self.case, "news_service": joint.SERVICE_ID, "news_snapshot_sha256": search.snapshot_sha256}
        (self.root / "search-context.json").write_text(json.dumps(context))
        with self.assertRaisesRegex(SearchReviewFailed, "本题测试失败"):
            _search_receipts(self.root)
        event = {"type": "item.completed", "item": {"id": "search-1", "type": "mcp_tool_call",
                 "server": "env01", "tool": "search_news", "arguments": {"keywords": "crude oil"},
                 "status": "failed", "result": result}}
        _save_cli_events(self.root, [event])
        # Even a CLI that ignores the error and produces a forecast cannot pass.
        with self.assertRaisesRegex(SearchReviewFailed, "本题测试失败"):
            _capture_trace(self.root, '{"direction":"long"}', strict=False)
        trace = json.loads((self.root / "conversation.json").read_text())
        self.assertEqual(trace["status"], "failed")
        self.assertEqual(trace["conversation"][1]["result"]["status"], "failed")

    def test_failed_later_batch_discards_earlier_approved_batch(self):
        rows = [joint._article(article(str(i)), "local") for i in range(5)]
        with patch("front_end.trading_return._call_aihub_json", side_effect=[
                {"accepted_ids": [row["id"] for row in rows[:4]], "rejected": []}] + [TimeoutError()] * 5) as llm:
            approved, gate = joint.release(QUESTION, self.cutoff, rows, self.root)
        self.assertEqual(approved, [])
        self.assertEqual(gate["status"], "failed")
        self.assertEqual(llm.call_count, 6)

    def test_partial_provider_failure_is_explicit_and_only_gated_news_returned(self):
        _, result, _ = self.search([article()], error=RuntimeError("private provider data"))
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["retrieval_status"], "partial")
        self.assertEqual(result["sources"]["neodata"]["status"], "unavailable")
        self.assertNotIn("private provider data", json.dumps(result))

    def test_frozen_receipts_replay_without_network_or_llm_and_reject_mutation(self):
        search, result, _ = self.search([article()], [provider_row()])
        context = {"case": self.case, "news_service": joint.SERVICE_ID, "news_snapshot_sha256": search.snapshot_sha256}
        (self.root / "search-context.json").write_text(json.dumps(context))
        with patch.object(joint.NeoDataClient, "search", side_effect=AssertionError("no network")), \
             patch("front_end.trading_return._call_aihub_json", side_effect=AssertionError("no inference")):
            calls = _search_receipts(self.root)
        self.assertEqual(calls[0]["response"], result)
        receipt = search.summary()["receipts"][0]
        raw = json.loads(Path(receipt["files"]["raw_recall"]["path"]).read_text())
        gate = json.loads(Path(receipt["files"]["time_gate"]["path"]).read_text())
        forged = json.loads(json.dumps(result))
        forged["articles"][0]["body"] = "future secret"
        with self.assertRaises(ValueError):
            joint.verify_release(self.case, raw, gate, forged)
        wrong_case = dict(self.case, question="different target")
        with self.assertRaises(ValueError):
            joint.verify_release(wrong_case, raw, gate, result)

    def test_budget_and_model_cannot_override_frozen_question_or_cutoff(self):
        search, result, _ = self.search([article()])
        search.max_calls = 1
        self.assertEqual(search.search("crude oil")["error"]["code"], "search_call_limit_reached")
        source = io.StringIO(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
            "name": "search_news", "arguments": {"keywords": "crude oil", "question": "changed", "cutoff_utc": "2099-01-01T00:00:00Z"}}}) + "\n")
        output = io.StringIO()
        serve(search, source, output)
        self.assertTrue(json.loads(output.getvalue())["result"]["isError"])

    def test_standalone_mcp_accepts_three_required_inputs(self):
        output = io.StringIO()
        args = {"keywords": "crude oil", "question": QUESTION, "cutoff_utc": CUTOFF}
        source = io.StringIO("\n".join(json.dumps({"jsonrpc": "2.0", "id": i, "method": method, **params}) for i, method, params in [
            (1, "tools/list", {}), (2, "tools/call", {"params": {"name": "search_news", "arguments": args}})]) + "\n")
        with patch.object(joint, "run_search", return_value={"status": "no_results", "articles": [], "returned_count": 0}) as run:
            serve(joint.StandaloneSearch(None), source, output)
        replies = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(set(replies[0]["result"]["tools"][0]["inputSchema"]["required"]), set(args))
        run.assert_called_once_with(QUESTION, CUTOFF, "crude oil", 5, store=None)

    def test_catalog_and_test_dispatch_use_joint_service(self):
        from strategy.experiments import MCP_IDS
        self.assertIn(joint.SERVICE_ID, MCP_IDS)
        self.assertIn(joint.SERVICE_ID, {row["id"] for row in catalog()["mcp"]})
        with patch.object(joint, "run_search", return_value={"status": "no_results"}) as run:
            run_mcp_test(joint.SERVICE_ID, QUESTION, CUTOFF, "crude oil", store="fixture")
        run.assert_called_once_with(QUESTION, CUTOFF, "crude oil", 5, "all", "fixture")

    def test_aihub_multiround_runtime_uses_joint_tool_and_frozen_receipts(self):
        rows = [article()]
        snapshot = self.root / "snapshot.json"
        snapshot.write_text(json.dumps(rows))
        self.case["current_price"] = 70
        context = {"case": self.case, "environment_id": "env01", "news_service": joint.SERVICE_ID,
                   "news_snapshot_path": str(snapshot), "news_snapshot_sha256": digest(rows)}
        indicators = [{"date": "2026-10-20", "price": 70, "available_at": "2026-10-20T06:00:00Z"}]
        indicator_path = self.root / "indicators.json"
        indicator_path.write_text(json.dumps(indicators))
        context.update(indicator_snapshot_path=str(indicator_path), indicator_snapshot_sha256=digest(indicators))
        predictor = AIHubPricePredictor("gpt-6.1-sol", api_key="fixture")
        final = {"direction": "up", "return_pct": 1, "high": 72, "low": 69,
                 "reason": "fixture", "public_analysis": {"analysis_document": "依据实际召回的库存新闻。"}}
        outputs = [{"id": "resp-1", "output": [{"type": "function_call", "call_id": "search-1",
                    "name": "search_news", "arguments": '{"keywords":"crude oil","limit":5}'},
                    {"type": "function_call", "call_id": "indicators-1", "name": "search_indicators",
                     "arguments": '{"indicator":"price","start_time":"2026-10-20T00:00:00Z"}'}]},
                   {"output": [{"type": "message", "content": [{"type": "output_text", "text": json.dumps(final)}]}]}]
        payloads = []
        def request(payload, protocol="responses"):
            payloads.append(copy.deepcopy(payload))
            return outputs[len(payloads) - 1], "fixture"
        with patch.object(joint.NeoDataClient, "__init__", return_value=None), \
             patch.object(joint.NeoDataClient, "search", return_value=[provider_row()]) as neo, \
             patch("front_end.trading_return._call_aihub_json", side_effect=review), \
             patch.object(predictor, "_request", side_effect=request):
            predictor.predict({"question": self.case}, self.root / "model", search_context=context)
        self.assertEqual(neo.call_count, 1)
        self.assertIn("NeoData", payloads[0]["tools"][0]["description"])
        tool_result = json.loads(next(row["output"] for row in payloads[1]["input"] if row.get("type") == "function_call_output"))
        self.assertEqual({row["retrieval_source"] for row in tool_result["articles"]}, {"local", "neodata"})
        self.assertEqual(json.loads((self.root / "model/conversation.json").read_text())["status"], "completed")

    def test_frozen_mcp_context_loads_selected_service(self):
        snapshot = self.root / "snapshot.json"
        snapshot.write_text("[]")
        context = {"case": self.case, "environment_id": "env01", "news_service": joint.SERVICE_ID,
                   "news_snapshot_path": str(snapshot), "news_snapshot_sha256": digest([])}
        path = self.root / "context.json"
        path.write_text(json.dumps(context))
        self.assertEqual(load_context(path)[0], self.case)
        context["news_service"] = "untrusted-provider"
        path.write_text(json.dumps(context))
        with self.assertRaises(ValueError):
            load_context(path)

    def test_epoch_seconds_milliseconds_invalid_values(self):
        self.assertEqual(publication_time(1792468800), publication_time(1792468800000))
        for value in (True, None, "", "2026-10-20", float("nan"), float("inf"), -1):
            with self.subTest(value=value), self.assertRaises(ValueError):
                publication_time(value)


if __name__ == "__main__":
    unittest.main()
