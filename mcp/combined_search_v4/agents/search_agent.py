"""This MCP's question planning and evidence-only answering Agent."""
import json
import re
from pathlib import Path
from ..support import _write_json, digest
from ..review import review_with_retry
from .evidence import numbers
from front_end.news_keywords import require_english_keywords
MODEL = "gpt-6.1-sol"
PLAN_SYSTEM = (Path(__file__).resolve().parents[1] / "prompts" / 'search-plan.md').read_text(encoding="utf-8")
ANSWER_SYSTEM = (Path(__file__).resolve().parents[1] / "prompts" / 'search-answer.md').read_text(encoding="utf-8")

def _plan(question, cutoff, max_queries, work):
    from front_end.trading_return import _call_aihub_json
    def attempt(directory):
        prompt = PLAN_SYSTEM + "\n" + json.dumps({"question": question, "cutoff_utc": cutoff.isoformat(), "max_queries": max_queries}, ensure_ascii=False)
        _write_json(directory / "prompt.json", {"model": MODEL, "prompt": prompt})
        value = _call_aihub_json(MODEL, prompt, max_output_tokens=1500, work=directory, request_attempts=1)
        _write_json(directory / "decision.json", value)
        queries = value.get("queries") if isinstance(value, dict) else None
        if (not isinstance(value, dict) or set(value) != {"queries"} or not isinstance(queries, list)
                or not 1 <= len(queries) <= max_queries or any(not isinstance(q, str) or len(q) > 256 for q in queries)):
            raise ValueError("invalid_search_agent_plan")
        queries = [require_english_keywords(q) for q in queries]
        if len(set(q.casefold() for q in queries)) != len(queries):
            raise ValueError("duplicate_search_agent_queries")
        return queries
    return review_with_retry(attempt, Path(work) / "search-agent-plan")

def _render_answer(decision, articles, question):
    if (not isinstance(decision, dict) or set(decision) != {"answer", "citations", "limitations"}
            or not isinstance(decision["answer"], str) or not decision["answer"].strip()
            or not isinstance(decision["citations"], list) or not isinstance(decision["limitations"], list)
            or any(not isinstance(value, str) or not value.strip() for value in decision["limitations"])):
        raise ValueError("invalid_search_agent_answer")
    by_id = {row["id"]: row for row in articles}
    references, seen = [], set()
    for citation in decision["citations"]:
        if not isinstance(citation, dict) or set(citation) != {"id", "quote"}:
            raise ValueError("invalid_search_agent_citation")
        row = by_id.get(citation["id"])
        quote = citation["quote"]
        if (row is None or citation["id"] in seen or not isinstance(quote, str) or not quote.strip() or len(quote) > 600
                or not any(quote in row[field] for field in ("title", "summary", "body"))):
            raise ValueError("ungrounded_search_agent_citation")
        if "[" + citation["id"] + "]" not in decision["answer"]:
            raise ValueError("missing_inline_search_agent_citation")
        seen.add(citation["id"])
        reference = {key: row[key] for key in ("id", "title", "source_name", "source_url", "published_at", "retrieval_source")}
        reference.update(summary=quote, body=quote, provided_content_scope="search_agent_supporting_excerpt")
        references.append(reference)
    for identifier in re.findall(r"\[((?:local|neodata)-[a-f0-9]{24})\]", decision["answer"]):
        if identifier not in seen:
            raise ValueError("invented_inline_search_agent_citation")
    source = question + "\n" + "\n".join(row[field] for row in articles for field in ("title", "summary", "body", "published_at"))
    prose = re.sub(r"\[(?:local|neodata)-[a-f0-9]{24}\]", "", decision["answer"])
    if not numbers(prose + "\n" + "\n".join(decision["limitations"])).issubset(numbers(source)):
        raise ValueError("invented_search_agent_number")
    return references

def _answer(question, articles, work):
    from front_end.trading_return import _call_aihub_json
    if not articles:
        return {"answer": "No eligible news was found before the frozen cutoff; the question cannot be answered from the available evidence.",
                "citations": [], "limitations": ["No approved news evidence is available."]}
    def attempt(directory):
        prompt = ANSWER_SYSTEM + "\n" + json.dumps({"question": question, "articles": articles}, ensure_ascii=False)
        _write_json(directory / "prompt.json", {"model": MODEL, "prompt": prompt})
        value = _call_aihub_json(MODEL, prompt, max_output_tokens=7000, work=directory, request_attempts=1)
        _write_json(directory / "decision.json", value)
        _render_answer(value, articles, question)
        return value
    return review_with_retry(attempt, Path(work) / "search-agent-answer")
