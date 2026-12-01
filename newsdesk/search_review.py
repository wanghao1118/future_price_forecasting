"""Retry policy for semantic news review, distinct from an empty search result."""

from pathlib import Path
import time

from newsdesk.env01_search import _now, _write_json

REVIEW_ATTEMPTS = 5
REVIEW_RETRY_SECONDS = 10
REVIEW_FAILURE_CODE = "news_review_failed"
FULL_BODY_POLICY = "full_stored_body"


class SearchReviewFailed(RuntimeError):
    def __init__(self):
        super().__init__("news_review_failed: 新闻内容审核连续 5 次失败，本题测试失败。")


def failure_details():
    return {"code": REVIEW_FAILURE_CODE, "message": str(SearchReviewFailed()),
            "attempts": REVIEW_ATTEMPTS, "retry_delay_seconds": REVIEW_RETRY_SECONDS}


def is_review_failure(response):
    return (isinstance(response, dict) and response.get("status") == "failed" and response.get("fatal") is True
            and isinstance(response.get("error"), dict) and response["error"].get("code") == REVIEW_FAILURE_CODE)


def raise_for_failed_review(response):
    if is_review_failure(response):
        raise SearchReviewFailed()


def review_with_retry(review, audit_dir):
    """Retry the entire call AND decision validation, with one API attempt per call."""
    root = Path(audit_dir)
    attempts = []
    for number in range(1, REVIEW_ATTEMPTS + 1):
        attempt = {"attempt": number, "started_at": _now()}
        try:
            result = review(root / ("attempt-" + str(number)))
        except Exception as error:
            # Never put provider text, credentials, or rejected content in public errors.
            attempt.update(status="failed", error_type=type(error).__name__, finished_at=_now())
            attempts.append(attempt)
            _write_json(root / "retry.json", {"attempts": attempts, "status": "retrying" if number < REVIEW_ATTEMPTS else "failed",
                                              "retry_delay_seconds": REVIEW_RETRY_SECONDS})
            if number == REVIEW_ATTEMPTS:
                raise SearchReviewFailed() from error
            time.sleep(REVIEW_RETRY_SECONDS)
        else:
            attempt.update(status="ok", finished_at=_now())
            attempts.append(attempt)
            _write_json(root / "retry.json", {"attempts": attempts, "status": "ok",
                                              "retry_delay_seconds": REVIEW_RETRY_SECONDS})
            return result
