"""Combined v2 delivery, experiment routing, and offline integrity receipts."""

from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import mcp.local_search.service as env01_search
import mcp.combined_search_v1.service as v1
import mcp.combined_search_v2.service as v2
from env.runtime.evaluation import AIHubPricePredictor, _search_receipts
from mcp.local_search.service import digest
from mcp.combined_search_v2.agents.source_time import PROTOCOL as TIME_PROTOCOL
from mcp.local_search.review import SearchReviewFailed
from front_end.tests.test_env01_search import article
from front_end.tests.test_joint_news_search import QUESTION, CUTOFF, review
from front_end.tests.test_news_time_normalization import mention
from front_end.trading_return import _case_for_cutoff, _parse_cutoff, catalog, run_mcp_test


def source_article():
    return article(title="crude oil inventories release", body="2026-07-01 at 16:30: crude oil stocks fell 2.5 million barrels.",
                   summary="", source_name="EIA", source_url="https://www.eia.gov/petroleum/weekly/",
                   published_at="2026-07-02T02:00:00Z", ingestion={"published_date": "2026-07-02"})


def agents(model, prompt, **kwargs):
    if prompt.startswith("You are the isolated Gate Agent"):
        return review(model, prompt, **kwargs)
    data = json.loads(prompt.rsplit("\n", 1)[1])
    return {"articles": [{"id": row["id"], "mentions": [mention()]} for row in data["articles"]]}


class CombinedSearchV2Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.case = _case_for_cutoff(QUESTION, _parse_cutoff(CUTOFF), "all", "joint-v2-fixture")
        self.sleep = patch("mcp.local_search.review.time.sleep").start()
        self.addCleanup(patch.stopall)

    def search(self, side_effect=agents):
        with patch.object(v1.NeoDataClient, "__init__", return_value=None), \
             patch.object(v1.NeoDataClient, "search", return_value=[]), \
             patch("front_end.trading_return._call_aihub_json", side_effect=side_effect) as llm:
            search = v2.JointNewsSearchV2(self.case, [source_article()], self.root / "search")
            result = search.search("crude oil", 5)
        return search, result, llm

    def context(self, search):
        value = {"case": self.case, "news_service": v2.SERVICE_ID, "news_snapshot_sha256": search.snapshot_sha256}
        (self.root / "search-context.json").write_text(json.dumps(value))

    def test_v2_converts_before_delivery_and_keeps_original_cutoff_gate(self):
        search, result, llm = self.search()
        self.assertEqual(result["status"], "ok")
        self.assertEqual(llm.call_count, 2)
        row = result["articles"][0]
        self.assertIn("2026-07-02T04:30:00+08:00", row["body"])
        self.assertIn("2.5 million barrels", row["body"])
        self.assertEqual(row["source_published_at"], "2026-07-02T02:00:00Z")
        self.assertEqual(row["published_at"], "2026-07-02T10:00:00+08:00")
        self.assertEqual(result["cutoff_utc"], CUTOFF)
        self.assertEqual(result["time_normalization"]["protocol"], TIME_PROTOCOL)
        self.assertIn("UTC+8", search.tool["description"])
        self.context(search)
        with patch("front_end.trading_return._call_aihub_json", side_effect=AssertionError("offline replay")), \
             patch.object(v1.NeoDataClient, "search", side_effect=AssertionError("offline replay")):
            calls = _search_receipts(self.root)
        self.assertEqual(calls[0]["response"], result)

    def test_v1_body_remains_unchanged(self):
        with patch.object(v1.NeoDataClient, "__init__", return_value=None), patch.object(v1.NeoDataClient, "search", return_value=[]), \
             patch("front_end.trading_return._call_aihub_json", side_effect=review) as llm:
            result = v1.JointNewsSearch(self.case, [source_article()], self.root / "v1").search("crude oil")
        self.assertEqual(result["articles"][0]["body"], source_article()["body"])
        self.assertNotIn("time_normalization", result)
        self.assertEqual(llm.call_count, 1)

    def test_replay_rejects_forged_converted_clock_and_source(self):
        search, result, _ = self.search()
        receipt = search.summary()["receipts"][0]
        raw = json.loads(Path(receipt["files"]["raw_recall"]["path"]).read_text())
        gate = json.loads(Path(receipt["files"]["time_gate"]["path"]).read_text())
        forged = deepcopy(result)
        forged["articles"][0]["body"] = forged["articles"][0]["body"].replace("04:30:00+08:00", "05:30:00+08:00")
        with self.assertRaises(ValueError):
            v2.verify_release(self.case, raw, gate, forged)
        forged = deepcopy(result)
        forged["articles"][0]["source_name"] = "Another publisher"
        with self.assertRaises(ValueError):
            v2.verify_release(self.case, raw, gate, forged)

    def test_agent_failure_retries_then_releases_nothing_and_latches_failure(self):
        def fail_normalizer(model, prompt, **kwargs):
            if prompt.startswith("You are the isolated Gate Agent"):
                return review(model, prompt, **kwargs)
            raise TimeoutError()
        search, result, llm = self.search(fail_normalizer)
        self.assertEqual(llm.call_count, 6)
        self.assertEqual(self.sleep.call_count, 4)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["articles"], [])
        self.assertTrue(result["fatal"])
        self.assertEqual(result["error"]["stage"], "source_time_normalization")
        self.context(search)
        with self.assertRaises(SearchReviewFailed):
            _search_receipts(self.root)
        restarted = v2.JointNewsSearchV2(self.case, [source_article()], self.root / "search")
        self.assertTrue(restarted.search("new keywords")["fatal"])

    def test_service_catalog_experiment_whitelist_and_web_test_dispatch(self):
        from strategy.experiments import MCP_IDS
        self.assertIn(v2.SERVICE_ID, MCP_IDS)
        services = {row["id"]: row for row in catalog()["mcp"]}
        self.assertIn(v1.SERVICE_ID, services)
        self.assertEqual(services[v2.SERVICE_ID]["content_timezone"], "UTC+08:00")
        with patch.object(v2, "run_search", return_value={"status": "no_results"}) as run:
            run_mcp_test(v2.SERVICE_ID, QUESTION, CUTOFF, "crude oil", store="fixture")
        run.assert_called_once_with(QUESTION, CUTOFF, "crude oil", 5, "all", "fixture")

    def test_cli_runtime_selects_v2_from_frozen_context(self):
        rows = [source_article()]
        snapshot = self.root / "snapshot.json"
        snapshot.write_text(json.dumps(rows))
        context = self.root / "context.json"
        context.write_text(json.dumps({"case": self.case, "news_service": v2.SERVICE_ID,
                                      "news_snapshot_path": str(snapshot), "news_snapshot_sha256": digest(rows)}))
        source = io.StringIO(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n")
        output = io.StringIO()
        with patch("sys.stdin", source), patch("sys.stdout", output):
            status = env01_search.main(["--context", str(context), "--audit-dir", str(self.root / "cli-search")])
        self.assertEqual(status, 0)
        news_tool = json.loads(output.getvalue())["result"]["tools"][0]
        self.assertIn("source-time Agent", news_tool["description"])

    def test_aihub_answering_model_receives_normalized_body(self):
        rows = [source_article()]
        snapshot = self.root / "snapshot.json"
        snapshot.write_text(json.dumps(rows))
        self.case["current_price"] = 70
        context = {"case": self.case, "environment_id": "env01", "news_service": v2.SERVICE_ID,
                   "news_snapshot_path": str(snapshot), "news_snapshot_sha256": digest(rows)}
        indicators = self.root / "indicators.json"
        indicator_rows = [{"date": "2026-10-20", "price": 70, "available_at": "2026-10-20T06:00:00Z"}]
        indicators.write_text(json.dumps(indicator_rows))
        context.update(indicator_snapshot_path=str(indicators), indicator_snapshot_sha256=digest(indicator_rows))
        predictor = AIHubPricePredictor("gpt-6.1-sol", api_key="fixture")
        final = {"direction": "up", "return_pct": 1, "high": 72, "low": 69,
                 "reason": "fixture", "public_analysis": {"analysis_document": "Based on the returned news."}}
        outputs = [{"id": "resp-1", "output": [{"type": "function_call", "call_id": "search-1", "name": "search_news",
                   "arguments": '{"keywords":"crude oil","limit":5}'},
                   {"type": "function_call", "call_id": "indicators-1", "name": "search_indicators",
                    "arguments": '{"indicator":"price","start_time":"2026-10-20T00:00:00Z"}'}]},
                   {"output": [{"type": "message", "content": [{"type": "output_text", "text": json.dumps(final)}]}]}]
        payloads = []
        def request(payload, protocol="responses"):
            payloads.append(deepcopy(payload))
            return outputs[len(payloads) - 1], "fixture"
        with patch.object(v1.NeoDataClient, "__init__", return_value=None), patch.object(v1.NeoDataClient, "search", return_value=[]), \
             patch("front_end.trading_return._call_aihub_json", side_effect=agents), patch.object(predictor, "_request", side_effect=request):
            predictor.predict({"question": self.case}, self.root / "model", search_context=context)
        tool_output = json.loads(next(row["output"] for row in payloads[1]["input"] if row.get("type") == "function_call_output"))
        self.assertIn("2026-07-02T04:30:00+08:00", tool_output["articles"][0]["body"])


if __name__ == "__main__":
    unittest.main()
