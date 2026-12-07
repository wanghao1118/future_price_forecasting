"""Question-driven Combined Search: plan queries, gate evidence, answer with citations."""

from front_end.paths import LOCAL_NEWS_ROOT

from front_end.paths import APP_ROOT, PROJECT_ROOT

import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import uuid

from . import base_search as v1
from .orchestration import run_variant_search
from .runtime import _now, _private_dir, _utc_timestamp, _write_json, digest, serve
from front_end.news_keywords import require_english_keywords
from .agents.evidence import numbers
from .review import SearchReviewFailed, failure_details, review_with_retry

SERVICE_ID = "neodata-local-search-v4"
PROTOCOL = "joint-news-question-search-answer-v4"
NAME = "Combined Search MCP v4"
from .agents.search_agent import _plan, _render_answer, _answer

MODEL = "gpt-6.1-sol"
MAX_QUERIES_PER_QUESTION = 3
INSTRUCTION = ("Ask search_news a research question, not keywords. An isolated Search Agent designs English "
               "queries and searches the frozen local archive plus NeoData. Each result passes the original "
               "timestamp and answer-leak Gate Agent using the host's frozen target question and cutoff. "
               "Only then does the Search Agent answer your research question from approved evidence. "
               "The result is an evidence-backed answer, source citations and explicit limitations, not raw news. "
               "Missing facts stay unknown. At most 3 internal queries per question and 8 per frozen case.")


def question_tool(frozen=True):
    properties = {"question": {"type": "string", "minLength": 1, "maxLength": 8000,
                               "description": "The research question for the Search Agent; keywords are designed internally."},
                  "limit": {"type": "integer", "minimum": 1, "maximum": 8, "default": 5}}
    required = ["question"]
    if not frozen:
        properties["cutoff_utc"] = {"type": "string", "format": "date-time"}
        required.append("cutoff_utc")
    return {"name": "search_news", "description": INSTRUCTION,
            "inputSchema": {"type": "object", "additionalProperties": False, "properties": properties, "required": required},
            "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True}}








def research(question, cutoff, limit, family, articles, work, case=None, max_queries=MAX_QUERIES_PER_QUESTION):
    """The research question never replaces the frozen target question used by the gate."""
    from front_end.trading_return import _case_for_cutoff
    if case is None:
        # A standalone research question is meant to be answered by historical
        # news. It is not a benchmark target whose answer must be suppressed.
        target = "What is the realized future market outcome after " + cutoff.isoformat() + "? No specific evaluation target is supplied for this research-only search."
        case = _case_for_cutoff(target, cutoff, family, "joint-v4-" + uuid.uuid4().hex[:12])
    raw = {"research_question": question, "searches": []}
    gate = {"protocol": PROTOCOL, "model": MODEL, "executed": True, "status": "ok", "network_used": True,
            "target_question_sha256": digest(case["question"]), "research_question_sha256": digest(question),
            "timestamp_check": "code: original publication and revisions strictly before frozen cutoff",
            "answer_leak_check": "AIHub " + MODEL + "; frozen target question",
            "searches": [], "checked": 0, "accepted": 0, "rejected": 0}
    response = {"status": "no_results", "query": question, "research_question": question, "articles": [], "returned_count": 0,
                "search_count": 0, "retrieval_status": "complete", "content_mode": "search_agent_answer"}
    stage = "search_planning"
    try:
        queries = _plan(question, cutoff, max_queries, work)
        gate["query_plan"] = {"queries": queries, "model": MODEL}
        approved, seen = [], set()
        for index, query in enumerate(queries):
            stage = "news_gate"
            result, recalled, checked = v1.recall_and_filter(case["question"], cutoff, query, limit, family, articles,
                                                           Path(work) / ("query-" + str(index + 1)), case=case)
            raw["searches"].append({"query": query, "raw": recalled, "response": result})
            gate["searches"].append(checked)
            response["search_count"] += 1
            for key in ("checked", "accepted", "rejected"):
                gate[key] += checked.get(key, 0)
            if result.get("retrieval_status") == "partial" or result.get("status") == "unavailable":
                response["retrieval_status"] = "partial"
            if result.get("fatal"):
                raise SearchReviewFailed()
            for row in result["articles"]:
                if row["source_url"] not in seen:
                    seen.add(row["source_url"])
                    approved.append(row)
        stage = "search_answer"
        decision = _answer(question, approved, work)
        references = _render_answer(decision, approved, question)
        gate["search_agent_answer"] = {"model": MODEL, "evidence_sha256": digest(approved), "decision": decision}
        response.update(status="ok" if references else "no_results", answer=decision["answer"], limitations=decision["limitations"],
                        citations=[{key: row[key] for key in ("id", "title", "source_name", "source_url", "published_at")} for row in references],
                        articles=references, returned_count=len(references), queries=queries)
    except SearchReviewFailed:
        error = dict(failure_details(), stage=stage)
        gate.update(status="failed", fatal=True, error=error)
        response.update(status="failed", fatal=True, error=error, articles=[], returned_count=0)
    response["time_gate"] = {key: value for key, value in gate.items() if key not in ("searches", "query_plan", "search_agent_answer")}
    return response, raw, gate


def verify_release(case, raw, gate, response, request=None):
    if not gate.get("executed"):
        if response.get("articles") or response.get("answer"):
            raise ValueError("ungated_combined_v4_answer")
        return
    question = raw.get("research_question")
    if (gate.get("protocol") != PROTOCOL or gate.get("model") != MODEL or not isinstance(question, str)
            or gate.get("target_question_sha256") != digest(case["question"])
            or gate.get("research_question_sha256") != digest(question)
            or response.get("research_question") != question
            or request is not None and request.get("arguments", {}).get("question") != question):
        raise ValueError("search_agent_question_binding_mismatch")
    searches, checks = raw.get("searches", []), gate.get("searches", [])
    queries = gate.get("query_plan", {}).get("queries", [])
    if len(searches) != len(checks) or len(searches) != response.get("search_count") or len(queries) > MAX_QUERIES_PER_QUESTION:
        raise ValueError("search_agent_query_audit_mismatch")
    approved, seen = [], set()
    for index, (search, check) in enumerate(zip(searches, checks)):
        if index >= len(queries) or search["query"] != queries[index]:
            raise ValueError("search_agent_query_plan_mismatch")
        require_english_keywords(search["query"])
        v1.verify_release(case, search["raw"], check, search["response"])
        for row in search["response"]["articles"]:
            if row["source_url"] not in seen:
                seen.add(row["source_url"])
                approved.append(row)
    if gate.get("status") == "failed":
        if response.get("articles") or response.get("answer") or response.get("status") != "failed" or not response.get("fatal"):
            raise ValueError("failed_search_agent_released_answer")
        return
    if len(searches) != len(queries) or not queries:
        raise ValueError("incomplete_search_agent_queries")
    audit = gate.get("search_agent_answer", {})
    if audit.get("model") != MODEL or audit.get("evidence_sha256") != digest(approved):
        raise ValueError("search_agent_evidence_mismatch")
    decision = audit["decision"]
    references = _render_answer(decision, approved, question)
    citations = [{key: row[key] for key in ("id", "title", "source_name", "source_url", "published_at")} for row in references]
    if (response.get("articles") != references or response.get("answer") != decision["answer"]
            or response.get("limitations") != decision["limitations"] or response.get("citations") != citations):
        raise ValueError("search_agent_answer_replay_mismatch")


class JointNewsSearchV4(v1.JointNewsSearch):
    server_name = NAME

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.protocol = PROTOCOL
        self.tool = question_tool()
        self._query_count = sum(json.loads(Path(row["files"]["response"]["path"]).read_text()).get("search_count", 0) for row in self._receipts)

    def search(self, question, limit=5):
        arguments = {"question": question, "limit": limit}
        if any(row.get("status") == "failed" for row in self._receipts):
            return {"status": "failed", "query": "", "articles": [], "returned_count": 0, "fatal": True, "error": failure_details()}
        if not isinstance(question, str) or not question.strip() or len(question) > 8000 or type(limit) is not int or not 1 <= limit <= 8:
            return self._failed(arguments, "invalid_tool_arguments")
        if self._query_count >= self.max_calls:
            return self._failed(arguments, "search_call_limit_reached")
        started = _now()
        work = _private_dir(self.audit_dir / ("{:04d}-{}".format(len(self._receipts) + 1, uuid.uuid4().hex[:12])))
        response, raw, gate = research(question, _utc_timestamp(self.boundary["cutoff_utc"]), limit,
            self.case.get("news_asset_filter") or "all", self.articles, work, case=self.case,
            max_queries=min(MAX_QUERIES_PER_QUESTION, self.max_calls - self._query_count))
        self._query_count += response["search_count"]
        return self._finish(work, {"arguments": arguments}, raw, gate, response, started, response["status"] in ("ok", "no_results"))


def run_search(question, cutoff, keywords=None, limit=5, family="all", store=None, audit_dir=None):
    return run_variant_search(SERVICE_ID, research, question, cutoff, keywords, limit, family, store, audit_dir)


class StandaloneSearch(v1.StandaloneSearch):
    server_name = NAME
    tool = question_tool(frozen=False)

    def search(self, question, cutoff_utc, limit=5):
        try:
            result = run_search(question, cutoff_utc, limit=limit, store=self.store)
            result.pop("results", None)
            return result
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
