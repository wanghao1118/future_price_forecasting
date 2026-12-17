"""Local Flash 1017 Chat Completions transport. No proxy, redirects or fallback."""
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import time
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from front_end.paths import OPS_RUNTIME_ROOT
from env.runtime import flash1017_budget as budget

MODEL = "deepseek-ai/DeepSeek-V4.1-Flash-1017"
STRATEGY = "direct-deepseek-v4.1-flash-1017"
URL = "http://127.0.0.1:18917/v1/chat/completions"
PROVIDER = "buyerbench-local"
RUNNER = "Direct Chat Completions"
WORKER = False


def configure_worker(run):
    """Called only in an isolated evaluation subprocess, before importing agents."""
    global WORKER
    if run.get("model") == MODEL or run.get("strategy_id") == STRATEGY:
        if (run.get("strategy_id"), run.get("model"), run.get("trading_environment_id"),
                run.get("mode"), run.get("provider")) != (STRATEGY, MODEL, "env-v9", "backtest", PROVIDER):
            raise ValueError("invalid_flash1017_run")
        WORKER = True
        for key in ("AIHUB_API_KEY", "AIHUB_BASE_URL"):
            os.environ.pop(key, None)


def review_model():
    return MODEL if WORKER else "gpt-6.1-sol"


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


@contextmanager
def _slot():
    root = OPS_RUNTIME_ROOT / "flash1017-slots"
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    while True:
        for n in range(3 if WORKER else 2):
            with (root / str(n)).open("a") as lock:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                yield
                return
        time.sleep(0.25)


def _record(work, filename, event):
    if work is None:
        return
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (work / filename).open("a", encoding="utf-8") as out:
        os.fchmod(out.fileno(), 0o600)
        out.write(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(), **event)) + "\n")


def request(payload, work, timeout=1500):
    if payload.get("model") != MODEL or payload.get("stream") is not False or not payload.get("messages"):
        raise ValueError("invalid_flash1017_payload")
    if not WORKER:
        return _send(payload, work, timeout, {})
    # Partial tool calls and truncated grades never reach the caller. Transport
    # failures are not retried. An expanded generation has a distinct audit row.
    group = uuid.uuid4().hex
    initial = payload["max_tokens"]
    stage = "prediction" if payload.get("tools") else "audit" if initial == budget.AUDIT else "grade"
    desired = max(initial, _expanded.get(stage, 0))
    previous = 0
    for step in range(4):
        candidate, sizing = budget.fit(dict(payload, max_tokens=desired), flexible=True)
        actual = candidate["max_tokens"]
        if actual <= previous:
            break
        candidate["thinking_token_budget"] = max(1, actual - 8192)
        sizing.update(generation_group=group, expansion_step=step, stage=stage,
                      initial_max_tokens=initial, requested_max_tokens=desired)
        result = _send(candidate, work, timeout, sizing)
        if result["choices"][0].get("finish_reason") != "length":
            if step:
                _expanded[stage] = max(_expanded.get(stage, 0), actual)
                _record(work, "window-events.jsonl", dict(sizing, status="recovered", output=actual))
            return result
        previous = actual
        desired = min(2 * actual, budget.CONTEXT - budget.MARGIN)
        _record(work, "window-events.jsonl", dict(sizing, status="truncated", output=actual, next_target=desired))
    _record(work, "window-events.jsonl", dict(sizing, status="exhausted", output=previous))
    raise RuntimeError("flash1017_output_window_exhausted")


_expanded = {}


def _send(payload, work, timeout, sizing):
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    if len(raw) > 2 * 1024 * 1024:
        raise ValueError("flash1017_payload_exceeds_2_MiB")
    token = (Path.home() / ".config/buyerbench/flash1017-api-key").read_text().strip()
    if not token or not token.isascii() or any(not (33 <= ord(c) <= 126) for c in token):
        raise RuntimeError("invalid_flash1017_credential")
    req = Request(URL, raw, {"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    meta = dict(model=MODEL, provider=PROVIDER, protocol="chat", endpoint=URL, stream=False,
                thinking_token_budget=payload.get("thinking_token_budget"), **sizing,
                request_bytes=len(raw), max_tokens=payload.get("max_tokens"), has_tools=bool(payload.get("tools")))
    with _slot():
        start = time.monotonic()
        _record(work, "direct-requests.jsonl", meta)
        try:
            with build_opener(ProxyHandler({}), _NoRedirect()).open(req, timeout=timeout) as response:
                data = json.load(response)
        except (HTTPError, URLError, OSError, ValueError) as exc:
            msg = "Flash1017 " + ("HTTP " + str(exc.code) if isinstance(exc, HTTPError) else type(exc).__name__)
            _record(work, "api-errors.jsonl", dict(meta, error=msg))
            raise RuntimeError(msg) from None
    if data.get("model") != MODEL or not data.get("choices"):
        raise RuntimeError("flash1017_unexpected_response")
    usage = {k:v for k,v in (data.get("usage") or {}).items()
             if k in ("prompt_tokens", "completion_tokens", "total_tokens") and type(v) is int}
    thinking = ((data.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens")
    if type(thinking) is int:
        usage["reasoning_tokens"] = thinking
    choices = []
    for row in data["choices"]:
        msg = row["message"]
        choices.append(dict(finish_reason=row.get("finish_reason"), text_chars=len(msg.get("content") or ""),
                            tool_calls=len(msg.get("tool_calls") or [])))
    _record(work, "api-response-metadata.jsonl", dict(meta, usage=usage, choices=choices,
                                                    seconds=round(time.monotonic()-start, 3)))
    return data


def call_json(prompt, *, work, max_output_tokens):
    payload = dict(model=MODEL, messages=[dict(role="user", content=prompt)], stream=False,
                   temperature=0, max_tokens=max(budget.GRADE if max_output_tokens >= 6000 else budget.AUDIT, max_output_tokens))
    data = request(payload, work)
    text = (data["choices"][0]["message"].get("content") or "").strip()
    if text.startswith("```") and text.endswith("```"):
        text = text.split("\n", 1)[-1][:-3].strip()
    return json.loads(text)
