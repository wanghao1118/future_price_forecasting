"""Combined Search v2: approved news with source-aware, audited UTC+8 content."""

from front_end.paths import LOCAL_NEWS_ROOT, OPS_RUNTIME_ROOT

from front_end.paths import APP_ROOT, PROJECT_ROOT

import argparse
from copy import deepcopy
from pathlib import Path
import uuid

from . import base_search as v1
from .runtime import _write_json, serve
from front_end.news_keywords import EnglishKeywordsRequired, KEYWORDS_ERROR, require_english_keywords
from .agents.source_time import normalize_articles, verify_normalization
from .review import SearchReviewFailed, failure_details
from mcp.publication_time_gate import POLICY as PUBLICATION_POLICY, PROTOCOL as PUBLICATION_PROTOCOL

SERVICE_ID = "neodata-local-search-v2"
PROTOCOL = "joint-news-source-time-utc8-v2"
NAME = "Combined Search MCP v2"
INSTRUCTION = ("Before news reaches you, a separate source-time Agent resolves the article's event clocks "
               "from explicit timezone wording and verified source profiles. The host converts them to UTC+8 "
               "using historical DST. All converted instants carry +08:00; original phrases are labelled. "
               "Date-only references are intervals, not fabricated instants. Unresolved times are explicitly "
               "marked and must not be treated as UTC+8 or filled from memory. Publication/cutoff gating "
               "still uses the original absolute timestamps.")


def recall_and_filter(question, cutoff, keywords, limit, family, articles, work, case=None):
    response, raw, base_gate = v1.recall_and_filter(question, cutoff, keywords, limit, family, articles, work, case=case)
    if (case or {}).get('news_review_policy')==PUBLICATION_POLICY:
        response['content_timezone']='original_source_text'
        return response,raw,base_gate
    gate = {key: deepcopy(value) for key, value in base_gate.items() if key not in ("reviews", "checks")}
    gate.update(protocol=PROTOCOL, base_gate=base_gate, source_time_check="source-time Agent + host ZoneInfo UTC+8 conversion")
    try:
        normalized, audit = normalize_articles(response["articles"], work)
        response["articles"] = normalized
        gate["time_normalization"] = audit
        response["time_normalization"] = {key: audit[key] for key in
            ("protocol", "model", "status", "converted_count", "unresolved_count")}
    except SearchReviewFailed:
        error = dict(failure_details(), stage="source_time_normalization")
        response.update(status="failed", fatal=True, error=error, articles=[], returned_count=0)
        gate.update(status="failed", fatal=True, error=error,
                    time_normalization={"status": "failed", "executed": True})
    response["content_timezone"] = "UTC+08:00"
    response["time_gate"] = {key: value for key, value in gate.items()
        if key not in ("accepted_ids", "base_gate", "time_normalization")}
    return response, raw, gate


def verify_release(case, raw, gate, response):
    """Replay extraction plans and UTC+8 arithmetic offline against original evidence."""
    if gate.get('protocol')==PUBLICATION_PROTOCOL:
        return v1.verify_release(case,raw,gate,response)
    if not gate.get("executed"):
        if response.get("articles"):
            raise ValueError("ungated_combined_v2_news")
        return
    if gate.get("protocol") != PROTOCOL or not isinstance(gate.get("base_gate"), dict):
        raise ValueError("combined_v2_gate_protocol_mismatch")
    base_gate = gate["base_gate"]
    audit = gate.get("time_normalization", {})
    if audit.get("status") == "failed":
        v1.verify_release(case, raw, base_gate, {"articles": []})
        if response.get("articles") or response.get("status") != "failed" or not response.get("fatal"):
            raise ValueError("failed_time_normalization_released_news")
        return
    originals = []
    by_id = {row["id"]: row for row in raw.get("articles", [])}
    for row in response.get("articles", []):
        original = by_id.get(row.get("id"))
        if original is None:
            raise ValueError("normalized_article_not_in_recall")
        item = {key: original[key] for key in v1.PUBLIC_FIELDS}
        item.update({key: original[key] for key in v1.TRANSLATION_FIELDS if key in original})
        item.update(provided_content_scope="stored_body", stored_body_characters=len(item["body"]))
        originals.append(item)
    v1.verify_release(case, raw, base_gate, {"articles": originals})
    verify_normalization(originals, response.get("articles", []), audit)


class JointNewsSearchV2(v1.JointNewsSearch):
    server_name = NAME

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.case.get('news_review_policy')==PUBLICATION_POLICY:
            return
        self.protocol = PROTOCOL
        self.tool["description"] += " " + INSTRUCTION

    def _recall(self, *args, **kwargs):
        return recall_and_filter(*args, **kwargs)


def run_search(question, cutoff, keywords, limit=5, family="all", store=None, audit_dir=None):
    from front_end.trading_return import ROOT, _clean_text, _parse_cutoff
    question = _clean_text(question, "题目", 8000)
    keywords = _clean_text(keywords, "搜索关键字", 256)
    require_english_keywords(keywords)
    cutoff = _parse_cutoff(cutoff)
    if type(limit) is not int or not 1 <= limit <= 8:
        raise ValueError("limit 必须是 1–8 的整数")
    work = Path(audit_dir or OPS_RUNTIME_ROOT / 'trading-return' / SERVICE_ID / uuid.uuid4().hex)
    try:
        articles = store.all() if store is not None else []
    except Exception:
        articles = None
    response, raw, gate = recall_and_filter(question, cutoff, keywords, limit, family, articles, work)
    response.update(server=SERVICE_ID, cutoff_utc=cutoff.isoformat().replace("+00:00", "Z"))
    _write_json(work / "request.json", {"question": question, "cutoff_utc": response["cutoff_utc"], "keywords": keywords})
    _write_json(work / "raw-recall.json", raw)
    _write_json(work / "time-gate.json", gate)
    _write_json(work / "response.json", response)
    return {**response, "results": response["articles"]}


class StandaloneSearch(v1.StandaloneSearch):
    server_name = NAME
    tool = deepcopy(v1.StandaloneSearch.tool)
    tool["description"] += " " + INSTRUCTION

    def search(self, keywords, question, cutoff_utc, limit=5):
        try:
            result = run_search(question, cutoff_utc, keywords, limit, store=self.store)
            result.pop("results", None)
            return result
        except EnglishKeywordsRequired:
            return {"status": "unavailable", "articles": [], "returned_count": 0, "error": dict(KEYWORDS_ERROR)}
        except ValueError:
            return self.invalid_call(None)


def main():
    from front_end.news_archive import NewsArchive
    parser = argparse.ArgumentParser(description=NAME)
    parser.add_argument("--database", type=Path, default=LOCAL_NEWS_ROOT / 'news.sqlite3')
    args = parser.parse_args()
    serve(StandaloneSearch(NewsArchive(args.database)))


if __name__ == "__main__":
    main()
