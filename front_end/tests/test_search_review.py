import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import call, patch

import mcp.combined_search_v1.service as joint
from mcp.local_search.service import LocalNewsSearch, _utc_timestamp, digest
from env.runtime.evaluation import (AIHubPricePredictor, EvaluationManager, _legacy_news_response,
                                _replay_retrieval_calls, write_json)
from front_end.neodata import NeoDataClient
from mcp.local_search.review import SearchReviewFailed
from front_end.tests.test_env01_search import article
from front_end.trading_return import _apply_aihub_time_gate, _call_aihub_json, _case_for_cutoff, run_mcp_test
from mcp.time_gate_agent.local import LocalTimeGate


class SearchReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        sleeper = patch("mcp.local_search.review.time.sleep")
        self.sleep = sleeper.start()
        self.addCleanup(sleeper.stop)
        self.cutoff = _utc_timestamp("2026-10-20T07:00:00Z")
        self.case = _case_for_cutoff("预测明日crude oil价格", self.cutoff, "WTI", "failure-fixture")
        self.case["current_price"] = 70

    def test_review_api_call_has_no_nested_retries(self):
        with patch.object(AIHubPricePredictor, "_request_impl", side_effect=RuntimeError("AIHub HTTP 429")) as request:
            with self.assertRaises(RuntimeError):
                _call_aihub_json("gpt-6.1-sol", "fixture", work=self.root, request_attempts=1)
        self.assertEqual(request.call_count, 1)
        self.sleep.assert_not_called()

    def test_local_semantic_review_retries_invalid_decision_then_recovers(self):
        rows = [article()]
        with patch("front_end.trading_return._call_aihub_json", side_effect=[
                {"accepted_ids": ["invented"], "rejected": []},
                {"accepted_ids": [rows[0]["id"]], "rejected": []}]) as llm:
            approved, gate = _apply_aihub_time_gate("预测", self.cutoff, rows, audit_dir=self.root)
        self.assertEqual(approved, rows)
        self.assertEqual(gate["status"], "ok")
        self.assertEqual(llm.call_count, 2)
        self.sleep.assert_called_once_with(10)

    def test_local_and_online_test_pages_report_review_exhaustion_as_failed(self):
        for service in ("local-search", "online-search"):
            with self.subTest(service=service), \
                 patch("front_end.trading_return.ROOT", self.root), \
                 patch("front_end.trading_return._codex_search", return_value=[article()]), \
                 patch("front_end.trading_return._call_aihub_json", side_effect=TimeoutError()) as llm:
                class Store:
                    def all(self):
                        return [article()]
                result = run_mcp_test(service, "预测明日crude oil", self.cutoff.isoformat(), "crude oil", store=Store())
            self.assertEqual(result["status"], "failed")
            self.assertTrue(result["fatal"])
            self.assertEqual(result["results"], [])
            self.assertEqual(llm.call_count, 5)
            self.assertEqual(self.sleep.call_args_list[-4:], [call(10)] * 4)

    def test_neodata_transport_preserves_response_larger_than_four_megabytes(self):
        body = "long report " * 400000 + "END"
        payload = json.dumps({"id": 1, "result": {"content": body}}).encode()
        stream = io.BytesIO(payload)
        stream.headers = {}
        with patch("front_end.neodata.token", return_value="fixture"), \
             patch("front_end.neodata.urlopen", return_value=stream):
            result = NeoDataClient()._rpc("tools/call", {})
        self.assertGreater(len(payload), 4000000)
        self.assertEqual(result["content"], body)

    def test_frozen_old_and_new_local_receipts_replay_without_changing_evidence(self):
        rows = [article(str(i), body="crude oil报告" * 4000) for i in range(3)]
        snapshot = self.root / "snapshot.json"
        write_json(snapshot, rows)
        search = LocalNewsSearch(self.case, rows, self.root / "search")
        response = search.search("crude oil", 3)
        context = {"case": self.case, "news_snapshot_path": str(snapshot), "news_snapshot_sha256": digest(rows)}
        call_data = {"request": {"arguments": {"keywords": "crude oil", "limit": 3},
                                 "news_content_policy": "full_stored_body"}, "response_sha256": digest(response)}
        _replay_retrieval_calls(context, [call_data])
        old = _legacy_news_response(response)
        self.assertEqual([len(row["body"]) for row in old["articles"]], [4000, 2000])
        call_data["request"].pop("news_content_policy")
        call_data["response_sha256"] = digest(old)
        _replay_retrieval_calls(context, [call_data])

    def test_aihub_chat_and_responses_fail_question_without_second_model_round_or_prediction(self):
        for environment, protocol in ((env, protocol) for env in ("env-v1", "env-v3", "env-v4")
                                      for protocol in ("responses", "chat")):
            with self.subTest(environment=environment, protocol=protocol):
                root = self.root / (environment + protocol)
                root.mkdir()
                rows = [article()]
                dataset = {"questions": [self.case]}
                write_json(root / "dataset.json", dataset)
                write_json(root / "run.json", {"run_id": "fixture", "environment_id": "env01",
                                               "trading_environment_id": environment,
                                               "dataset_snapshot_sha256": digest(dataset)})
                write_json(root / "news-snapshot.json", rows)
                write_json(root / "technical-snapshot.json", [])
                predictor = AIHubPricePredictor("gpt-6.1-sol", api_key="fixture")
                predictor.api_protocol = protocol
                function = {"name": "search_news", "arguments": '{"keywords":"crude oil"}'}
                output = ({"id": "resp-1", "output": [dict(function, type="function_call", call_id="search-1")]}
                          if protocol == "responses" else {"choices": [{"message": {"content": None, "tool_calls": [
                              {"id": "search-1", "type": "function", "function": function}]}}]})
                manager = EvaluationManager(root, None, None, predictor=predictor)
                with patch.object(manager, "_experiment_material", return_value={"mcp": [joint.SERVICE_ID]}), \
                     patch.object(manager, "_check_memory_leakage"), \
                     patch.object(joint.NeoDataClient, "__init__", return_value=None), \
                     patch.object(joint.NeoDataClient, "search", return_value=[]), \
                     patch("front_end.trading_return._call_aihub_json", side_effect=TimeoutError()) as reviewer, \
                     patch.object(predictor, "_request", return_value=(output, "fixture")) as model:
                    result = manager._case(root, self.case, {"direction": "up"}, LocalTimeGate(rows), predictor)
                self.assertEqual(result["status"], "failed", result)
                self.assertEqual(result["error_type"], "SearchReviewFailed", result.get("error"))
                self.assertEqual(model.call_count, 1)
                self.assertEqual(reviewer.call_count, 5)
                self.assertNotIn("predicted", result)
                self.assertFalse(list(root.glob("cases/**/prediction-lock.json")))
                self.assertNotIn("v3_daily", result)
                self.assertNotIn("account_state_after", result)
                trace_path = root / result["trace_file"]
                trace = json.loads(trace_path.read_text())
                self.assertEqual(trace["status"], "failed")
                self.assertTrue(any(row.get("result", {}).get("fatal") for row in trace["conversation"]
                                    if row["type"] == "tool_result"))


if __name__ == "__main__":
    unittest.main()
