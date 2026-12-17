"""This MCP's semantic Time Gate Agent."""

from front_end.paths import OPS_RUNTIME_ROOT
from datetime import timezone
import json
from pathlib import Path
import uuid
from ..support import _write_json
from ..review import SearchReviewFailed, failure_details, review_with_retry
from front_end.paths import APP_ROOT as ROOT
DEFAULT_MODEL = "gpt-6.1-sol"

def _time_gate_prompt(question, cutoff, articles):
    material = [{key: row.get(key, "") for key in ("id", "title", "summary", "body", "source_name", "source_url", "published_at")}
                for row in articles]
    return (
        (Path(__file__).resolve().parents[1] / "prompts" / 'time-gate-role.md').read_text(encoding="utf-8") + cutoff.isoformat().replace("+00:00", "Z") + (Path(__file__).resolve().parents[1] / "prompts" / 'time-gate-rules.md').read_text(encoding="utf-8") + question + "\nArticles:\n" +
        json.dumps(material, ensure_ascii=False, separators=(",", ":"))
    )

def _apply_aihub_time_gate(question, cutoff, articles, *, audit_dir=None):
    from front_end.trading_return import _parse_cutoff, _call_aihub_json
    if not articles:
        return [], {"model": DEFAULT_MODEL, "status": "skipped", "checked": 0, "accepted": 0, "rejected": 0}
    # The model is a second semantic gate, never the first timestamp parser.
    # Date-only and malformed timestamps cannot satisfy a time-of-day cutoff.
    eligible = []
    prefilter_rejected = 0
    for row in articles:
        try:
            published = _parse_cutoff(row.get("published_at"))
            if published <= cutoff:
                eligible.append(row)
            else:
                prefilter_rejected += 1
        except ValueError:
            prefilter_rejected += 1
    if not eligible:
        return [], {"model": DEFAULT_MODEL, "status": "skipped", "checked": len(articles), "accepted": 0,
                    "rejected": len(articles), "prefilter_rejected": prefilter_rejected}
    def review(work):
        work.mkdir(parents=True, exist_ok=True, mode=0o700)
        prompt = _time_gate_prompt(question, cutoff, eligible)
        _write_json(work / "prompt.json", {"model": DEFAULT_MODEL, "prompt": prompt})
        value = _call_aihub_json(DEFAULT_MODEL, prompt, max_output_tokens=1800, work=work, request_attempts=1)
        _write_json(work / "decision.json", value)
        accepted_ids = value.get("accepted_ids") if isinstance(value, dict) else None
        rejected = value.get("rejected") if isinstance(value, dict) else None
        valid_ids = {str(row.get("id")) for row in eligible}
        if not isinstance(accepted_ids, list) or not isinstance(rejected, list):
            raise ValueError("invalid_time_gate_output")
        if (any(not isinstance(item, str) for item in accepted_ids)
                or any(not isinstance(row, dict) or not isinstance(row.get("id"), str)
                       or not isinstance(row.get("reason"), str) or not row["reason"].strip() for row in rejected)):
            raise ValueError("invalid_time_gate_output")
        classified = accepted_ids + [row["id"] for row in rejected]
        if len(classified) != len(set(classified)) or set(classified) != valid_ids:
            raise ValueError("incomplete_or_conflicting_time_gate_output")
        accepted = set(accepted_ids)
        rejected_rows = rejected
        return [row for row in eligible if str(row.get("id")) in accepted], {
            "model": DEFAULT_MODEL, "status": "ok", "checked": len(articles),
            "accepted": len(accepted), "rejected": len(articles) - len(accepted),
            "prefilter_rejected": prefilter_rejected, "rejected_details": rejected_rows[:8],
        }
    try:
        return review_with_retry(review, audit_dir or OPS_RUNTIME_ROOT / 'trading-return' / "reviews" / uuid.uuid4().hex)
    except SearchReviewFailed as error:
        return [], {"model": DEFAULT_MODEL, "status": "failed", "fatal": True, "error": failure_details(), "checked": len(articles),
                    "accepted": 0, "rejected": len(articles), "prefilter_rejected": prefilter_rejected,
                    "error_type": type(error).__name__}
