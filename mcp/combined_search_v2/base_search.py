"""Local archive + NeoData recall with a deterministic and semantic release gate."""

from front_end.paths import LOCAL_NEWS_ROOT, OPS_RUNTIME_ROOT

from front_end.paths import APP_ROOT, PROJECT_ROOT

import argparse
from copy import deepcopy
import json
from pathlib import Path
import uuid
from urllib.parse import urlsplit

from .runtime import (LocalNewsSearch, _utc_timestamp, _write_json, _now,
                                  _private_dir, digest, news_search_tool, serve)
from front_end.neodata import NeoDataClient, publication_time
from front_end.translate_news import english_search_view
from front_end.news_keywords import (ENGLISH_KEYWORDS_INSTRUCTION, KEYWORDS_SCHEMA,
                                   KEYWORDS_ERROR, EnglishKeywordsRequired, require_english_keywords)
from .review import (FULL_BODY_POLICY, SearchReviewFailed, failure_details, review_with_retry)

from .agents.time_gate import timestamp_gate, _review, release
from mcp.publication_time_gate import POLICY as PUBLICATION_POLICY, PROTOCOL as PUBLICATION_PROTOCOL, release as publication_release

SERVICE_ID = "neodata-local-search"
PROTOCOL = "joint-news-strict-cutoff-answer-gate-v1"
MODEL = "gpt-6.1-sol"
MAX_RECALL = 8  # per source, before semantic filtering and final result limit
PUBLIC_FIELDS = ("id", "title", "summary", "body", "source_name", "source_url", "published_at", "retrieval_source")
TRANSLATION_FIELDS = ("content_language", "content_translation")


def _article(row, source):
    if not isinstance(row, dict):
        raise ValueError("invalid_article")
    if source == "local":
        row = english_search_view(row)
        if row is None:
            raise ValueError("english_translation_pending")
    if source == "neodata":
        row = {"title": row.get("title"), "body": row.get("content"), "summary": "",
               "source_url": row.get("url") or row.get("h5Url"), "source_name": row.get("source"),
               "published_at": publication_time(row.get("publishTime")),
               **{key: row[key] for key in ("source_modified_at", "article_modified_at", "modified_at") if row.get(key)}}
    item = {key: str(row.get(key) or "") for key in PUBLIC_FIELDS if key != "id"}
    item["retrieval_source"] = source
    if source == "local":
        item.update({key: row[key] for key in TRANSLATION_FIELDS if key in row})
    item["id"] = source + "-" + digest({key: item[key] for key in item if key != "retrieval_source"})[:24]
    item.update({key: row[key] for key in ("source_modified_at", "article_modified_at", "modified_at") if row.get(key)})
    return item








def recall_and_filter(question, cutoff, keywords, limit, family, articles, work, case=None):
    from front_end.trading_return import _case_for_cutoff
    require_english_keywords(keywords)
    case = case or _case_for_cutoff(question, cutoff, family, "joint-" + uuid.uuid4().hex[:12])
    candidates, sources = [], {}
    try:
        local = LocalNewsSearch(case, articles, Path(work) / "local", max_calls=1).search(keywords, MAX_RECALL)
        sources["local"] = {"status": local["status"], "recalled": len(local["articles"])}
        originals = {str(row.get("id")): row for row in articles}
        # Review the complete archived body and summary.
        candidates.extend(_article(originals[str(row["id"])], "local") for row in local["articles"])
    except Exception as error:
        sources["local"] = {"status": "unavailable", "recalled": 0, "error_type": type(error).__name__}
    try:
        raw = NeoDataClient().search(keywords, cutoff)
        _write_json(Path(work) / "neodata-recall.json", {"articles": raw})
        normalized = []
        for row in raw:
            try:
                normalized.append(_article(row, "neodata"))
            except (ValueError, TypeError, OverflowError, OSError):
                continue
        # Invalid/future hits must not crowd out earlier eligible provider hits.
        eligible, _ = (publication_release(question,cutoff,normalized)
                       if case.get('news_review_policy')==PUBLICATION_POLICY else timestamp_gate(normalized, cutoff))
        candidates.extend(eligible[:MAX_RECALL])
        sources["neodata"] = {"status": "ok" if raw else "no_results", "recalled": len(raw),
                              "time_eligible": len(eligible)}
    except Exception as error:
        sources["neodata"] = {"status": "unavailable", "recalled": 0, "error_type": type(error).__name__}
    unique = {}
    for row in candidates:
        key = digest({key: row.get(key) for key in ("source_url", "title", "summary", "body", "published_at")})
        unique.setdefault(key, row)
    candidates = list(unique.values())
    approved, gate = (publication_release(question,cutoff,candidates,work)
                      if case.get('news_review_policy')==PUBLICATION_POLICY else release(question, cutoff, candidates, work))
    # Keep a mix of both sources when a small limit is requested.
    local = [row for row in approved if row["retrieval_source"] == "local"]
    neo = [row for row in approved if row["retrieval_source"] == "neodata"]
    mixed = [row for pair in zip(local, neo) for row in pair] + local[min(len(local), len(neo)):] + neo[min(len(local), len(neo)):]
    public, seen_urls = [], set()
    for row in mixed:
        if len(public) >= limit:
            break
        if row["source_url"] in seen_urls:
            continue
        item = {key: row[key] for key in PUBLIC_FIELDS}
        item.update({key: row[key] for key in TRANSLATION_FIELDS if key in row})
        item["provided_content_scope"] = "stored_body"
        item["stored_body_characters"] = len(item["body"])
        public.append(item)
        seen_urls.add(row["source_url"])
    unavailable = any(row["status"] == "unavailable" for row in sources.values())
    status = ("failed" if gate["status"] == "failed" else
              "unavailable" if gate["status"] == "unavailable" or not public and unavailable else
              "ok" if public else "no_results")
    response = {"status": status, "query": keywords, "articles": public, "returned_count": len(public),
                "sources": sources, "retrieval_status": "partial" if unavailable else "complete",
                "time_gate": {key: value for key, value in gate.items() if key not in ("checks", "accepted_ids", "reviews")}}
    if gate.get("fatal"):
        response.update(fatal=True, error=gate["error"])
    return response, {"articles": candidates, "sources": sources}, gate


def verify_release(case, raw, gate, response):
    """Verify frozen remote evidence and semantic receipts without any new inference."""
    if gate.get('protocol')==PUBLICATION_PROTOCOL:
        if case.get('news_review_policy')!=PUBLICATION_POLICY:raise ValueError('publication_policy_not_host_bound')
        from .agents.local_time_gate import LocalTimeGate
        boundary=LocalTimeGate.retrieval_boundary(case)
        cutoff=boundary['cutoff_utc']
        approved,expected=publication_release(case['question'],cutoff,raw['articles'])
        if 'retrieval_boundary' in gate and gate['retrieval_boundary']!=boundary:raise ValueError('publication_gate_boundary_changed')
        if expected!={k:v for k,v in gate.items() if k!='retrieval_boundary'}:raise ValueError('publication_gate_replay_changed')
        originals={r['id']:r for r in approved}
        for row in response.get('articles',[]):
            original=originals.get(row.get('id'))
            if original is None or any(row.get(k)!=original.get(k) for k in (*PUBLIC_FIELDS,*TRANSLATION_FIELDS)):
                raise ValueError('publication_article_not_approved')
        return
    if not gate.get("executed"):
        if response.get("articles"):
            raise ValueError("ungated_joint_news")
        return
    if gate.get("protocol") != PROTOCOL or gate.get("model") != MODEL:
        raise ValueError("joint_gate_protocol_mismatch")
    from .agents.local_time_gate import LocalTimeGate
    cutoff = _utc_timestamp(LocalTimeGate.retrieval_boundary(case)["cutoff_utc"])
    eligible, _ = timestamp_gate(raw["articles"], cutoff, legacy_review_budget=gate.get("content_policy") != FULL_BODY_POLICY)
    accepted = []
    if gate.get("status") == "ok":
        batches = [eligible[start:start + 4] for start in range(0, len(eligible), 4)]
        reviews = gate.get("reviews", [])
        if len(reviews) != len(batches):
            raise ValueError("missing_joint_review")
        for batch, review in zip(batches, reviews):
            if review.get("question_sha256") != digest(case["question"]) or review.get("articles_sha256") != digest(batch):
                raise ValueError("joint_review_context_mismatch")
            decision = review["decision"]
            identifiers = decision["accepted_ids"] + [row["id"] for row in decision["rejected"]]
            if len(identifiers) != len(set(identifiers)) or set(identifiers) != {row["id"] for row in batch}:
                raise ValueError("invalid_joint_review")
            accepted.extend(decision["accepted_ids"])
    if set(accepted) != set(gate.get("accepted_ids", [])):
        raise ValueError("joint_accepted_ids_mismatch")
    candidates = {row["id"]: row for row in eligible if row["id"] in accepted}
    for row in response.get("articles", []):
        original = candidates.get(row.get("id"))
        if not original or any(row.get(key) != original[key] for key in PUBLIC_FIELDS if key != "body"):
            raise ValueError("joint_article_not_approved")
        if any(row.get(key) != original.get(key) for key in TRANSLATION_FIELDS):
            raise ValueError("joint_translation_not_approved")
        if not isinstance(row.get("body"), str) or not row["body"] or not original["body"].startswith(row["body"]):
            raise ValueError("joint_body_not_approved")


class JointNewsSearch(LocalNewsSearch):
    """Use the existing frozen-case, call-budget and integrity receipt contract."""

    server_name = "2 Source Combined Search"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.boundary or not self.boundary["allowed"]:
            raise ValueError("joint_search_requires_frozen_cutoff")
        self.protocol = PROTOCOL
        self.tool = deepcopy(news_search_tool(self.case))
        self.tool["description"] = (
            "Search the frozen local news archive AND NeoData financial news. "
            + ENGLISH_KEYWORDS_INSTRUCTION + " "
            "The host supplies the full question and frozen cutoff_utc; you cannot change them. "
            "Code requires publication/revision strictly before cutoff. An isolated AIHub gpt-6.1-sol "
            "Gate Agent removes articles directly revealing the target answer. Return only filtered news. "
            "At most 8 calls, 8 articles per call. Partial source failures are explicitly reported.")
        self.tool["annotations"]["openWorldHint"] = True
        if self.case.get('news_review_policy')==PUBLICATION_POLICY:
            self.protocol=PUBLICATION_PROTOCOL
            self.tool['description']=(ENGLISH_KEYWORDS_INSTRUCTION+' Search local news and NeoData. The host compares original publication and revision timestamps with the frozen cutoff. Unknown or later timestamps are excluded. Bodies are preserved without event-clock conversion. At most 8 calls, 8 articles per call.')

    def _recall(self, *args, **kwargs):
        return recall_and_filter(*args, **kwargs)

    def search(self, keywords, limit=5):
        args = {"keywords": keywords, "limit": limit}
        # A failed question cannot start another five attempts by changing keywords
        # or restarting its stdio server; the failure is bound to its receipt log.
        if any(row.get("status") == "failed" for row in self._receipts):
            return {"status": "failed", "query": keywords, "articles": [], "returned_count": 0,
                    "fatal": True, "error": failure_details()}
        if not isinstance(keywords, str) or not keywords.strip() or len(keywords) > 256 or type(limit) is not int or not 1 <= limit <= 8:
            return self._failed(args, "invalid_tool_arguments")
        try:
            require_english_keywords(keywords)
        except EnglishKeywordsRequired:
            return self._failed(args, KEYWORDS_ERROR["code"])
        if self._call_count >= self.max_calls:
            return self._failed(args, "search_call_limit_reached")
        started = _now()
        work = _private_dir(self.audit_dir / ("{:04d}-{}".format(len(self._receipts) + 1, uuid.uuid4().hex[:12])))
        response, raw, gate = self._recall(self.case["question"], _utc_timestamp(self.boundary["cutoff_utc"]),
            keywords, limit, self.case.get("news_asset_filter") or "all", self.articles, work, case=self.case)
        return self._finish(work, {"arguments": args}, raw, gate, response, started,
                            response["status"] in ("ok", "no_results"))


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


class StandaloneSearch:
    server_name = "2 Source Combined Search"
    tool = {"name": "search_news", "description": ENGLISH_KEYWORDS_INSTRUCTION + " Search local news + NeoData; return only news strictly before cutoff and without the question's answer.",
            "inputSchema": {"type": "object", "additionalProperties": False,
                "properties": {"keywords": dict(KEYWORDS_SCHEMA),
                               "question": {"type": "string", "minLength": 1, "maxLength": 8000},
                               "cutoff_utc": {"type": "string", "format": "date-time"},
                               "limit": {"type": "integer", "minimum": 1, "maximum": 8}},
                "required": ["keywords", "question", "cutoff_utc"]},
            "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True}}

    def __init__(self, store):
        self.store = store

    def invalid_call(self, arguments):
        return {"status": "unavailable", "articles": [], "returned_count": 0, "error": {"code": "invalid_tool_arguments"}}

    def _run_search(self, *args, **kwargs):
        return run_search(*args, **kwargs)

    def search(self, keywords, question, cutoff_utc, limit=5):
        try:
            require_english_keywords(keywords)
            result = self._run_search(question, cutoff_utc, keywords, limit, store=self.store)
            result.pop("results", None)
            return result
        except EnglishKeywordsRequired:
            return {"status": "unavailable", "articles": [], "returned_count": 0, "error": dict(KEYWORDS_ERROR)}
        except ValueError:
            return self.invalid_call(None)


def main():
    from front_end.news_archive import NewsArchive
    parser = argparse.ArgumentParser(description="Local + NeoData gated news MCP")
    parser.add_argument("--database", type=Path, default=LOCAL_NEWS_ROOT / 'news.sqlite3')
    args = parser.parse_args()
    serve(StandaloneSearch(NewsArchive(args.database)))


if __name__ == "__main__":
    main()
