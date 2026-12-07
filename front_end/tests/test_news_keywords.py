"""All news MCP entry points enforce the same language contract before recall."""

from datetime import datetime, timezone
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from mcp.local_search.service import (LocalNewsSearch, SEARCH_TOOL, TWO_HOUR_SEARCH_TOOL,
                                  LEGACY_SEARCH_TOOL, serve)
from mcp.combined_search_v1.service import JointNewsSearch, StandaloneSearch
from front_end.news_keywords import (ENGLISH_KEYWORDS_INSTRUCTION, KEYWORDS_ERROR,
                                   EnglishKeywordsRequired, require_english_keywords)
from mcp.macro_news_search.service import TOOL as MACRO_NEWS_TOOL
from front_end.trading_return import _case_for_cutoff, _mcp_rows, run_mcp_test


CUTOFF = "2026-10-20T07:00:00Z"
QUESTION = "预测原油次日价格。"


class NewsKeywordTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.case = _case_for_cutoff(QUESTION, datetime(2026, 10, 20, 7, tzinfo=timezone.utc),
                                     "all", "english-keywords")

    def test_english_terms_names_acronyms_numbers_and_punctuation_are_accepted(self):
        for query in ["crude oil inventories", "OPEC+ WTI/Brent 2026", "US 10-year yields",
                      "Côte d’Ivoire cocoa", "Federal Reserve, gold demand"]:
            self.assertEqual(require_english_keywords(query), query)
        for query in ["原油库存", "crude oil 库存", "нефть", "石油", "석유", "2026", " ", None]:
            with self.subTest(query=query), self.assertRaises(EnglishKeywordsRequired):
                require_english_keywords(query)

    def test_all_news_tool_descriptions_and_schemas_publish_the_shared_rule(self):
        joint = JointNewsSearch(self.case, [], self.root / "joint")
        for tool in [SEARCH_TOOL, TWO_HOUR_SEARCH_TOOL, LEGACY_SEARCH_TOOL,
                     joint.tool, StandaloneSearch.tool, MACRO_NEWS_TOOL]:
            self.assertIn(ENGLISH_KEYWORDS_INSTRUCTION, tool["description"])
            self.assertIn(ENGLISH_KEYWORDS_INSTRUCTION, tool["inputSchema"]["properties"]["keywords"]["description"])
        news = [row for row in _mcp_rows() if "keywords" in row.get("input_schema", {})]
        self.assertEqual({row["id"] for row in news},
                         {"local-search", "online-search", "neodata-local-search", "neodata-local-search-v2", "neodata-local-search-v3", "macro-news-search"})
        for row in news:
            self.assertEqual(row["keywords_language"], "en")
            self.assertIn(ENGLISH_KEYWORDS_INSTRUCTION, row["prompt"])
            self.assertIn("English", row["input_schema"]["keywords"])

    def test_local_and_joint_reject_non_english_before_recall_without_spending_quota(self):
        for cls in [LocalNewsSearch, JointNewsSearch]:
            search = cls(self.case, [], self.root / cls.__name__, max_calls=1)
            with patch("mcp.local_search.service.LocalTimeGate.select") as gate, \
                 patch("mcp.combined_search_v1.service.NeoDataClient") as remote:
                for query in ["原油", "gold 库存"]:
                    result = search.search(query)
                    self.assertEqual(result["error"], KEYWORDS_ERROR)
                    self.assertEqual(result["returned_count"], 0)
                gate.assert_not_called()
                remote.assert_not_called()
            self.assertEqual(search.summary()["call_count"], 0)
            self.assertEqual(search.summary()["error_call_count"], 2)

    def test_workbench_rejects_non_english_for_every_news_service_before_dispatch(self):
        with patch("front_end.trading_return._codex_search") as online, \
             patch("front_end.trading_return._run_local_search") as local, \
             patch("mcp.combined_search_v1.service.run_search") as joint:
            for service in ["online-search", "local-search", "neodata-local-search"]:
                with self.subTest(service=service), self.assertRaises(EnglishKeywordsRequired):
                    run_mcp_test(service, QUESTION, CUTOFF, "原油 inventories")
            online.assert_not_called()
            local.assert_not_called()
            joint.assert_not_called()

    def test_standalone_stdio_returns_actionable_retry_error_without_provider_call(self):
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
            "name": "search_news", "arguments": {"keywords": "原油库存", "question": QUESTION,
                                                     "cutoff_utc": CUTOFF}}}
        output = io.StringIO()
        with patch("mcp.combined_search_v1.service.run_search") as run:
            serve(StandaloneSearch(None), io.StringIO(json.dumps(request) + "\n"), output)
            run.assert_not_called()
        result = json.loads(output.getvalue())["result"]
        self.assertTrue(result["isError"])
        self.assertEqual(json.loads(result["content"][0]["text"])["error"], KEYWORDS_ERROR)

    def test_historical_chinese_receipts_and_new_rejections_replay_under_their_frozen_policy(self):
        from mcp.local_search.service import digest
        from env.runtime.evaluation import _search_receipts
        from front_end.tests.test_env01_search import article
        rows = [article(title="原油库存", body="库存下降。")]
        snapshot = self.root / "news.json"
        snapshot.write_text(json.dumps(rows))
        for legacy in [True, False]:
            work = self.root / str(legacy)
            search = LocalNewsSearch(self.case, rows, work / "search")
            search._legacy_keyword_replay = legacy
            result = search.search("原油")
            self.assertEqual(result["status"], "ok" if legacy else "unavailable")
            (work / "search-context.json").write_text(json.dumps({
                "case": self.case, "news_snapshot_path": str(snapshot), "news_snapshot_sha256": digest(rows)}))
            self.assertEqual(_search_receipts(work)[0]["response"], result)
