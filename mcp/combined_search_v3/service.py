"""Independent Combined Search v3: one data-preserving summary per approved article."""

from front_end.paths import LOCAL_NEWS_ROOT

from front_end.paths import APP_ROOT, PROJECT_ROOT

import argparse
from copy import deepcopy
from pathlib import Path

from . import base_search as v1
from .orchestration import original_public_articles, run_variant_search
from .runtime import serve
from .agents.summary import summarize_articles, verify_summaries
from .review import SearchReviewFailed, failure_details

SERVICE_ID = "neodata-local-search-v3"
PROTOCOL = "joint-news-per-article-summary-v3"
NAME = "Combined Search MCP v3"
INSTRUCTION = ("Each returned article is an independent model-authored summary, not the original body. "
               "Summaries retain key information, qualifications and a verbatim ledger of the source's "
               "numerical data with dates, units and context. Cite the original source and evidence id. "
               "The original publication and answer-leak gates run before summarization.")


def recall_and_filter(question, cutoff, keywords, limit, family, articles, work, case=None):
    response, raw, base_gate = v1.recall_and_filter(question, cutoff, keywords, limit, family, articles, work, case=case)
    gate = {key: deepcopy(value) for key, value in base_gate.items() if key not in ("reviews", "checks")}
    gate.update(protocol=PROTOCOL, base_gate=base_gate)
    try:
        summarized, audit = summarize_articles(response["articles"], work)
        response["articles"] = summarized
        response["content_mode"] = "per_article_summary"
        gate["summary_agent"] = audit
        response["summary_agent"] = {key: audit[key] for key in ("protocol", "model", "status")}
    except SearchReviewFailed:
        error = dict(failure_details(), stage="per_article_summary")
        response.update(status="failed", fatal=True, error=error, articles=[], returned_count=0)
        gate.update(status="failed", fatal=True, error=error, summary_agent={"status": "failed", "executed": True})
    response["time_gate"] = {key: value for key, value in gate.items() if key not in ("accepted_ids", "base_gate", "summary_agent")}
    return response, raw, gate


def verify_release(case, raw, gate, response):
    if not gate.get("executed"):
        if response.get("articles"):
            raise ValueError("ungated_combined_v3_news")
        return
    if gate.get("protocol") != PROTOCOL or not isinstance(gate.get("base_gate"), dict):
        raise ValueError("combined_v3_gate_protocol_mismatch")
    audit = gate.get("summary_agent", {})
    if audit.get("status") == "failed":
        v1.verify_release(case, raw, gate["base_gate"], {"articles": []})
        if response.get("articles") or response.get("status") != "failed" or not response.get("fatal"):
            raise ValueError("failed_summary_released_news")
        return
    originals = original_public_articles(raw, response.get("articles", []))
    v1.verify_release(case, raw, gate["base_gate"], {"articles": originals})
    verify_summaries(originals, response.get("articles", []), audit)


class JointNewsSearchV3(v1.JointNewsSearch):
    server_name = NAME

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.protocol = PROTOCOL
        self.tool["description"] += " " + INSTRUCTION

    def _recall(self, *args, **kwargs):
        return recall_and_filter(*args, **kwargs)


def run_search(question, cutoff, keywords, limit=5, family="all", store=None, audit_dir=None):
    return run_variant_search(SERVICE_ID, recall_and_filter, question, cutoff, keywords, limit, family, store, audit_dir)


class StandaloneSearch(v1.StandaloneSearch):
    server_name = NAME
    tool = deepcopy(v1.StandaloneSearch.tool)
    tool["description"] += " " + INSTRUCTION

    def _run_search(self, *args, **kwargs):
        return run_search(*args, **kwargs)


def main():
    from front_end.news_archive import NewsArchive
    parser = argparse.ArgumentParser(description=NAME)
    parser.add_argument("--database", type=Path, default=LOCAL_NEWS_ROOT / 'news.sqlite3')
    args = parser.parse_args()
    serve(StandaloneSearch(NewsArchive(args.database)))


if __name__ == "__main__":
    main()
