"""Cutoff-first retrieval, MCP contract and immutable replay without any model calls."""
import array
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from env.runtime.evaluation import _search_receipts
from front_end.tests.test_env01_search import article
from front_end.trading_return import _case_for_cutoff, _parse_cutoff
from mcp.loca_lembedding_search import SERVICE_ID
from mcp.loca_lembedding_search.build import build
from mcp.loca_lembedding_search.index import DIM, passages
from mcp.loca_lembedding_search.service import EmbeddingSearch
from mcp.local_search.service import digest, news_class, serve
from mcp.registry import call_news_tool


def unit(i):
    vector = array.array("f", [0]) * DIM
    vector[i] = 1
    return vector


def encode(texts, _directory):
    for text in texts:
        yield unit(int("stockpiles" not in text)).tobytes()


class ParagraphTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.rows = [article("safe", body="Earlier paragraph.\nUS stockpiles declined.",
                             published_at="2026-10-20T07:00:00Z"),
                     article("late", body="stockpiles future", published_at="2026-10-20T07:00:01Z"),
                     article("unknown", body="stockpiles unknown", published_at="2026-10-20"),
                     article("revised", body="stockpiles revised", source_modified_at="2026-10-20T07:01:00Z"),
                     article("irrelevant", body="stockpiles gold", assets=["AU"])]
        self.case = _case_for_cutoff("oil", _parse_cutoff("2026-10-20T07:00:00Z"), "WTI", "test")
        self.sha = digest(self.rows)
        self.directory = self.root / self.sha
        self.directory.mkdir()
        snapshot = self.directory / "news.json"
        snapshot.write_text(json.dumps(self.rows))
        self.context = dict(news_service=SERVICE_ID, case=self.case, news_snapshot_path=str(snapshot),
                            news_snapshot_sha256=self.sha)
        self.ctx_path = self.root / "search-context.json"
        self.ctx_path.write_text(json.dumps(self.context))
        build(self.directory, self.rows, encode=encode)
        mock_root = patch("mcp.loca_lembedding_search.index.ROOT", self.root)
        mock_root.start()
        self.addCleanup(mock_root.stop)

    def search(self):
        return EmbeddingSearch(self.case, self.rows, self.root / "search")

    def test_long_paragraph_offsets_preserve_source(self):
        body = "  Heading\r\n" + ("Sentence referencing petroleum. " * 210) + "z" * 3400
        chunks = list(passages(body))
        self.assertTrue(all(text == body[start:end] and len(text) <= 960 for start, end, text in chunks))
        self.assertEqual("".join("".join(x[2].split()) for x in chunks), "".join(body.split()))

    def test_semantic_selection_cutoff_equal_allowed_and_offline_replay(self):
        search = self.search()
        def check(question, cutoff, rows, **kwargs):
            self.assertEqual([row["article_id"] for row in rows], ["safe", "safe"])
            self.assertEqual(rows[0]["body"], "US stockpiles declined.")
            return rows[:1], dict(model="test", checked=2, accepted=1, rejected=1, status="ok")
        search.review = check
        with patch("mcp.loca_lembedding_search.service.encode_query", return_value=unit(0)):
            result = call_news_tool(search, {"query": "crude oil inventory", "limit": 8})
        self.assertEqual(result["returned_count"], 1)
        hit = result["articles"][0]
        self.assertEqual(hit["chunk_number"], 2)
        self.assertNotEqual(hit["chunk_id"], hit["article_id"])
        self.assertEqual(hit["published_at"], result["cutoff_utc"])
        self.assertTrue(hit["historical_version_unverified"])
        with patch("mcp.loca_lembedding_search.service.encode_query", side_effect=AssertionError), \
                patch.object(EmbeddingSearch, "review", side_effect=AssertionError):
            receipts = _search_receipts(self.root)
        self.assertEqual(receipts[0]["response"], result)
        self.assertNotIn("replay", receipts[0])
        self.assertNotIn("query_vector", json.dumps(result))
        file = Path(search.summary()["receipts"][0]["files"]["response"]["path"])
        file.write_text("{}")
        with self.assertRaises(ValueError):
            _search_receipts(self.root)

    def test_keyword_control_semantic_review_and_replay(self):
        self.context["news_service"] = "local-search"
        self.ctx_path.write_text(json.dumps(self.context))
        search = news_class("local-search")(self.case, self.rows, self.root / "search")
        search.review = lambda q, cutoff, rows, **kw: (rows, dict(checked=1, accepted=1, rejected=0, status="ok"))
        response = search.search("stockpiles")
        self.assertEqual(response["articles"][0]["body"], self.rows[0]["body"])
        self.assertEqual(_search_receipts(self.root)[0]["response"], response)

    def test_tool_contract_invalid_input_and_review_failure(self):
        search = self.search()
        messages = [{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}]
        for args in ({"keywords": "oil"}, {"query": "oil", "cutoff": "2028-01-01"},
                     {"query": "原油"}, {"query": "oil", "limit": 9}):
            messages.append(dict(jsonrpc="2.0", id=len(messages)+1, method="tools/call",
                                 params={"name": "search_news", "arguments": args}))
        output = io.StringIO()
        with patch("mcp.loca_lembedding_search.service.encode_query", side_effect=AssertionError):
            serve(search, io.StringIO("\n".join(map(json.dumps, messages))), output)
        replies = [json.loads(line)["result"] for line in output.getvalue().splitlines()]
        self.assertEqual(replies[0]["tools"][0]["inputSchema"]["required"], ["query"])
        self.assertTrue(all(r["isError"] for r in replies[1:]))
        self.assertEqual(search.summary()["call_count"], 0)
        with patch("mcp.loca_lembedding_search.service.encode_query", return_value=unit(0)), \
                patch("front_end.trading_return._call_aihub_json", side_effect=RuntimeError), \
                patch("mcp.loca_lembedding_search.review.time.sleep"):
            failed = search.search("oil")
        self.assertTrue(failed["fatal"])
        self.assertEqual(failed["articles"], [])

    def test_missing_or_wrong_snapshot_never_falls_back_to_keywords(self):
        self.rows[0]["body"] = "unindexed body"
        with self.assertRaises(FileNotFoundError):
            self.search().search("oil")

    def test_quarantined_original_is_indexed_but_never_ranked(self):
        from mcp.loca_lembedding_search.index import Candidates
        pending = article("pending", body="stockpiles still awaiting translation")
        new = self.root / "quarantine"
        new.mkdir()
        manifest = build(new, self.rows[:1], encode=encode, pending=[pending])
        self.assertEqual(manifest["indexed_articles"], 2)
        self.assertEqual(manifest["pending_chunks"], 1)
        pool = Candidates(new, manifest["snapshot_sha256"], {"safe": self.rows[0]})
        self.assertEqual([src["id"] for src, _ in pool.top(unit(0), 8)], ["safe", "safe"])

    def test_incremental_rebuild_reuses_exact_text_only(self):
        new = self.root / "copy"
        new.mkdir()
        with patch("mcp.loca_lembedding_search.index.encode_bulk", side_effect=AssertionError) as encoder:
            manifest = build(new, self.rows[:1], self.directory / "index.sqlite3", encoder)
        self.assertEqual(manifest["chunks"], 2)
        self.assertEqual(manifest["vectors"], 2)
        encoder.assert_not_called()
