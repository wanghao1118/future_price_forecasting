"""This MCP's isolated timestamp and answer-leak Gate Agent."""
import json
from pathlib import Path
from urllib.parse import urlsplit
from ..support import _utc_timestamp, _write_json, digest
from ..review import FULL_BODY_POLICY, SearchReviewFailed, failure_details, review_with_retry
MODEL = "gpt-6.1-sol"
PROTOCOL = "joint-news-strict-cutoff-answer-gate-v1"

def timestamp_gate(articles, cutoff, *, legacy_review_budget=False):
    approved, checks = [], []
    for row in articles:
        reason = "allowed"
        try:
            if _utc_timestamp(row["published_at"]) >= cutoff:
                raise ValueError("publication_at_or_after_cutoff")
            for field in ("source_modified_at", "article_modified_at", "modified_at"):
                if row.get(field) and _utc_timestamp(row[field]) >= cutoff:
                    raise ValueError("source_revision_at_or_after_cutoff")
            url = urlsplit(row["source_url"])
            if url.scheme not in ("http", "https") or not url.hostname:
                raise ValueError("invalid_source_url")
            if not row["title"].strip() or not row["body"].strip():
                raise ValueError("missing_article_content")
            # Only historical receipt verification uses the former size rule.
            if legacy_review_budget and len(json.dumps(row, ensure_ascii=False)) > 24000:
                raise ValueError("article_exceeds_review_budget")
        except (ValueError, TypeError, KeyError):
            reason = "invalid_or_late_article"
        checks.append({"id": row["id"], "accepted": reason == "allowed", "reason": reason})
        if reason == "allowed":
            approved.append(row)
    return approved, checks

def _review(question, cutoff, rows, work):
    from front_end.trading_return import _call_aihub_json
    prompt = (
        (Path(__file__).resolve().parents[1] / "prompts" / 'time-gate.md').read_text(encoding="utf-8")
        + json.dumps({"question": question, "cutoff_utc": cutoff.isoformat().replace("+00:00", "Z"),
                      "articles": rows}, ensure_ascii=False)
    )
    _write_json(work / "prompt.json", {"model": MODEL, "prompt": prompt})
    value = _call_aihub_json(MODEL, prompt, max_output_tokens=1800, work=work, request_attempts=1)
    _write_json(work / "decision.json", value)
    if not isinstance(value, dict) or not isinstance(value.get("accepted_ids"), list) or not isinstance(value.get("rejected"), list):
        raise ValueError("invalid_gate_decision")
    accepted, rejected = value["accepted_ids"], value["rejected"]
    if (any(not isinstance(identifier, str) for identifier in accepted)
            or any(not isinstance(row, dict) or not isinstance(row.get("id"), str)
                   or not isinstance(row.get("reason"), str) or not row["reason"].strip() for row in rejected)):
        raise ValueError("invalid_gate_decision")
    identifiers = accepted + [row["id"] for row in rejected]
    if len(identifiers) != len(set(identifiers)) or set(identifiers) != {row["id"] for row in rows}:
        raise ValueError("incomplete_or_conflicting_gate_decision")
    return [row for row in rows if row["id"] in accepted], {
        "question_sha256": digest(question), "articles_sha256": digest(rows), "decision": value}

def release(question, cutoff, candidates, audit_dir):
    eligible, checks = timestamp_gate(candidates, cutoff)
    report = {"agent": "gate agent", "protocol": PROTOCOL, "model": MODEL, "executed": True,
              "timestamp_check": "code: published_at and source revisions < cutoff_utc",
              "answer_leak_check": "AIHub " + MODEL, "checked": len(candidates),
              "prefilter_rejected": len(candidates) - len(eligible), "checks": checks,
              "status": "ok", "content_policy": FULL_BODY_POLICY,
              "accepted": 0, "rejected": len(candidates), "reviews": [], "network_used": True}
    approved = []
    try:
        for start in range(0, len(eligible), 4):
            batch, review = review_with_retry(
                lambda work: _review(question, cutoff, eligible[start:start + 4], work),
                Path(audit_dir) / ("review-" + str(start // 4 + 1)))
            approved.extend(batch)
            report["reviews"].append(review)
    except SearchReviewFailed as error:
        approved = []  # A failed/incomplete review never releases unreviewed material.
        report.update(status="failed", fatal=True, error=failure_details(), error_type=type(error).__name__)
    report.update(accepted=len(approved), rejected=len(candidates) - len(approved),
                  accepted_ids=[row["id"] for row in approved])
    return approved, report
