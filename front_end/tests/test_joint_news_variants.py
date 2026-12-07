"""Summary and question-driven variants keep original release gates and receipts."""

from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import mcp.combined_search_v1.service as v1
import mcp.combined_search_v3.service as v3
import mcp.combined_search_v4.service as v4
from mcp.registry import call_news_tool
from mcp.local_search.service import serve
from env.runtime.evaluation import _search_receipts, _capture_trace, _save_cli_events, AIHubPricePredictor
from mcp.combined_search_v3.agents.summary import summarize_article, numbers
from mcp.local_search.review import SearchReviewFailed
from front_end.tests.test_joint_news_search import QUESTION, CUTOFF, provider_row
from front_end.tests.test_joint_news_search_v2 import source_article
from front_end.trading_return import _case_for_cutoff, _parse_cutoff, catalog, run_mcp_test


QUOTE = "crude oil stocks fell 2.5 million barrels."


def summary_decision(identifier):
    return {"id": identifier, "summary": "Crude oil inventories declined.",
            "key_information": [{"text": QUOTE, "evidence": QUOTE}], "uncertainties": []}


def agents(model, prompt, **kwargs):
    data = json.loads(prompt.rsplit("\n", 1)[1])
    if prompt.startswith("You are the isolated Gate Agent"):
        return {"accepted_ids": [row["id"] for row in data["articles"] if "TARGET ANSWER" not in row["body"]],
                "rejected": [{"id": row["id"], "reason": "Direct target answer"} for row in data["articles"] if "TARGET ANSWER" in row["body"]]}
    if prompt.startswith("You are the isolated per-article News Summary Agent"):
        return {"articles": [summary_decision(row["id"]) for row in data["articles"]]}
    if prompt.startswith("You are the Search Agent's planning stage"):
        return {"queries": ["crude oil inventories EIA", "weekly refinery runs crude oil"][:data["max_queries"]]}
    if prompt.startswith("You are the Search Agent's answering stage"):
        identifier = data["articles"][0]["id"]
        return {"answer": "Crude oil stocks fell 2.5 million barrels. [" + identifier + "]",
                "citations": [{"id": identifier, "quote": QUOTE}], "limitations": ["Other conditions are not established by this evidence."]}
    raise AssertionError("Unexpected Agent")


class CombinedVariantsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.case = _case_for_cutoff(QUESTION, _parse_cutoff(CUTOFF), "all", "variants-fixture")
        self.rows = [source_article()]
        self.sleep = patch("mcp.local_search.review.time.sleep").start()
        self.addCleanup(patch.stopall)
        patch.object(v1.NeoDataClient, "__init__", return_value=None).start()
        self.remote = patch.object(v1.NeoDataClient, "search", return_value=[]).start()
        self.llm = patch("front_end.trading_return._call_aihub_json", side_effect=agents).start()

    def context(self, search, service):
        (self.root / "search-context.json").write_text(json.dumps({"case": self.case, "news_service": service,
            "news_snapshot_sha256": search.snapshot_sha256}))

    def test_v3_returns_separate_summaries_and_preserves_all_source_data(self):
        self.rows[0]["body"] = "Background narrative without any numerical information.\n" + self.rows[0]["body"]
        search = v3.JointNewsSearchV3(self.case, self.rows, self.root / "search")
        response = search.search("crude oil")
        self.assertEqual(response["status"], "ok")
        self.assertEqual(response["content_mode"], "per_article_summary")
        row = response["articles"][0]
        self.assertEqual(row["provided_content_scope"], "article_summary_with_source_data")
        self.assertIn("stocks fell 2.5 million barrels", row["body"])
        self.assertNotIn("Background narrative", row["body"])
        self.assertTrue(numbers(self.rows[0]["body"]).issubset(numbers(row["body"])))
        self.context(search, v3.SERVICE_ID)
        self.llm.side_effect = AssertionError("offline")
        self.remote.side_effect = AssertionError("offline")
        self.assertEqual(_search_receipts(self.root)[0]["response"], response)

    def test_v3_summary_rejects_invented_numbers_or_ungrounded_claims(self):
        original = v1._article(self.rows[0], "local")
        bad = summary_decision(original["id"])
        bad["summary"] = "Stocks fell 999 million barrels."
        with self.assertRaisesRegex(ValueError, "invented_summary_number"):
            summarize_article(original, bad)
        bad = summary_decision(original["id"])
        bad["key_information"][0]["evidence"] = "not present"
        with self.assertRaisesRegex(ValueError, "ungrounded_summary_claim"):
            summarize_article(original, bad)

    def test_v3_failed_summary_does_not_release_original_body(self):
        def failure(model, prompt, **kwargs):
            if prompt.startswith("You are the isolated Gate Agent"):
                return agents(model, prompt, **kwargs)
            raise TimeoutError()
        self.llm.side_effect = failure
        search = v3.JointNewsSearchV3(self.case, self.rows, self.root / "search")
        result = search.search("crude oil")
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["articles"], [])
        self.assertEqual(result["error"]["stage"], "per_article_summary")
        self.context(search, v3.SERVICE_ID)
        with self.assertRaises(SearchReviewFailed):
            _search_receipts(self.root)

    def test_v4_accepts_question_designs_queries_and_only_answers_from_gated_news(self):
        self.remote.return_value = [provider_row(content="crude oil TARGET ANSWER closed 99")]
        search = v4.JointNewsSearchV4(self.case, self.rows, self.root / "search")
        self.assertNotIn("keywords", search.tool["inputSchema"]["properties"])
        result = call_news_tool(search, {"question": "美国商业原油库存发生了什么变化？"})
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["search_count"], 2)
        self.assertIn("2.5 million barrels", result["answer"])
        self.assertEqual(result["articles"][0]["body"], QUOTE)
        for call in self.llm.call_args_list:
            prompt = call.args[1]
            if prompt.startswith("You are the isolated Gate Agent"):
                self.assertEqual(json.loads(prompt.rsplit("\n", 1)[1])["question"], self.case["question"])
            if prompt.startswith("You are the Search Agent's answering stage"):
                self.assertNotIn("TARGET ANSWER", prompt)
        self.context(search, v4.SERVICE_ID)
        self.llm.side_effect = AssertionError("offline")
        self.remote.side_effect = AssertionError("offline")
        self.assertEqual(_search_receipts(self.root)[0]["response"], result)

    def test_v4_budget_counts_internal_queries_across_restart(self):
        search = v4.JointNewsSearchV4(self.case, self.rows, self.root / "search", max_calls=3)
        self.assertEqual(search.search("What changed?")["search_count"], 2)
        restarted = v4.JointNewsSearchV4(self.case, self.rows, self.root / "search", max_calls=3)
        self.assertEqual(restarted.search("What is the latest evidence?")["search_count"], 1)
        calls = self.remote.call_count
        result = restarted.search("Another question")
        self.assertEqual(result["error"]["code"], "search_call_limit_reached")
        self.assertEqual(self.remote.call_count, calls)

    def test_v4_empty_recall_returns_unknown_without_making_up_an_answer(self):
        search = v4.JointNewsSearchV4(self.case, [], self.root / "search")
        result = search.search("What happened to inventories?")
        self.assertEqual(result["status"], "no_results")
        self.assertEqual(result["articles"], [])
        self.assertIn("cannot be answered", result["answer"])
        self.assertFalse(any(c.args[1].startswith("You are the Search Agent's answering stage") for c in self.llm.call_args_list))

    def test_v4_planning_failure_latches_without_releasing_answer(self):
        self.llm.return_value = {"queries": ["原油库存"]}
        self.llm.side_effect = None
        search = v4.JointNewsSearchV4(self.case, self.rows, self.root / "search")
        result = search.search("原油库存如何变化？")
        self.assertTrue(result["fatal"])
        self.assertEqual(result["error"]["stage"], "search_planning")
        self.assertNotIn("answer", result)
        self.assertEqual(self.remote.call_count, 0)
        self.context(search, v4.SERVICE_ID)
        with self.assertRaises(SearchReviewFailed):
            _search_receipts(self.root)

    def test_v4_cli_question_call_matches_frozen_receipt(self):
        search = v4.JointNewsSearchV4(self.case, self.rows, self.root / "search")
        question = "What changed in crude oil stocks?"
        output = io.StringIO()
        serve(search, io.StringIO(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
              "params": {"name": "search_news", "arguments": {"question": question}}}) + "\n"), output)
        result = json.loads(output.getvalue())["result"]
        self.assertFalse(result["isError"])
        self.context(search, v4.SERVICE_ID)
        _save_cli_events(self.root, [{"type": "item.completed", "item": {"id": "question-search", "type": "mcp_tool_call",
            "server": "env01", "tool": "search_news", "arguments": {"question": question}, "status": "completed", "result": result}}, {"type": "turn.completed"}])
        trace = _capture_trace(self.root, None, strict=False)
        self.assertNotIn("模型搜索调用与环境回执不匹配", trace["validation_errors"])
        self.assertEqual(trace["search_call_count"], 1)

    def test_v4_replay_rejects_answer_and_research_question_tampering(self):
        search = v4.JointNewsSearchV4(self.case, self.rows, self.root / "search")
        result = search.search("What changed?")
        entry = search.summary()["receipts"][0]
        raw = json.loads(Path(entry["files"]["raw_recall"]["path"]).read_text())
        gate = json.loads(Path(entry["files"]["time_gate"]["path"]).read_text())
        request = json.loads(Path(entry["files"]["request"]["path"]).read_text())
        forged = deepcopy(result)
        forged["answer"] = "The opposite happened."
        with self.assertRaises(ValueError):
            v4.verify_release(self.case, raw, gate, forged, request=request)
        request["arguments"]["question"] = "different research"
        with self.assertRaises(ValueError):
            v4.verify_release(self.case, raw, gate, result, request=request)

    def test_web_dispatch_and_all_versions_remain_independent(self):
        from strategy.experiments import MCP_IDS
        ids = {row["id"] for row in catalog()["mcp"]}
        for module in (v1, v3, v4):
            self.assertIn(module.SERVICE_ID, ids)
            self.assertIn(module.SERVICE_ID, MCP_IDS)
        with patch.object(v4, "run_search", return_value={"status": "no_results"}) as run:
            run_mcp_test(v4.SERVICE_ID, "研究原油库存", CUTOFF)
        run.assert_called_once_with("研究原油库存", CUTOFF, None, 5, "all", None)
        with self.assertRaisesRegex(ValueError, "不接收关键词"):
            run_mcp_test(v4.SERVICE_ID, "Research", CUTOFF, "keywords")
        for module, cls in ((v3, v3.JointNewsSearchV3), (v4, v4.JointNewsSearchV4)):
            self.assertIs(cls.__bases__[0], module.v1.JointNewsSearch)
            self.assertIsNot(cls.__bases__[0], v1.JointNewsSearch)
            self.assertNotEqual(module.v1.LocalNewsSearch.__module__, v1.LocalNewsSearch.__module__)

    def test_v4_aihub_runtime_uses_question_schema_and_answer(self):
        from mcp.local_search.service import digest
        snapshot = self.root / "snapshot.json"
        snapshot.write_text(json.dumps(self.rows))
        indicator_rows = [{"date": "2026-10-20", "price": 70, "available_at": "2026-10-20T06:00:00Z"}]
        indicators = self.root / "indicators.json"
        indicators.write_text(json.dumps(indicator_rows))
        self.case["current_price"] = 70
        context = {"case": self.case, "environment_id": "env01", "news_service": v4.SERVICE_ID,
                   "news_snapshot_path": str(snapshot), "news_snapshot_sha256": digest(self.rows),
                   "indicator_snapshot_path": str(indicators), "indicator_snapshot_sha256": digest(indicator_rows)}
        outputs = [{"id": "r1", "output": [{"type": "function_call", "call_id": "s1", "name": "search_news", "arguments": '{"question":"What changed?"}'},
                    {"type": "function_call", "call_id": "i1", "name": "search_indicators", "arguments": '{"indicator":"price","start_time":"2026-10-20T00:00:00Z"}'}]},
                   {"output": [{"type": "message", "content": [{"type": "output_text", "text": json.dumps({"direction":"up","return_pct":1,"high":72,"low":69,"reason":"fixture","public_analysis":{"analysis_document":"Based on the approved search answer."}})}]}]}]
        payloads = []
        def request(payload, protocol="responses"):
            payloads.append(deepcopy(payload))
            return outputs[len(payloads) - 1], "fixture"
        predictor = AIHubPricePredictor("gpt-6.1-sol", api_key="fixture")
        with patch.object(predictor, "_request", side_effect=request):
            predictor.predict({"question": self.case}, self.root / "model", search_context=context)
        schema = payloads[0]["tools"][0]["parameters"]
        self.assertEqual(schema["required"], ["question"])
        result = json.loads(next(row["output"] for row in payloads[1]["input"] if row.get("type") == "function_call_output"))
        self.assertIn("2.5 million barrels", result["answer"])


if __name__ == "__main__":
    unittest.main()
