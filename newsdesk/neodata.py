"""Streamable HTTP client for NeoData's financial news MCP."""

from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ENDPOINT = "https://neodata.tencent.com/proxy/mcp"
TOOL = "get_news_financial"
TOKEN_PATH = Path.home() / ".config" / "futures-newsdesk" / "neodata_token"


def token():
    value = os.environ.get("NEODATA_TOKEN", "")
    if not value:
        path = Path(os.environ.get("NEODATA_TOKEN_FILE", str(TOKEN_PATH))).expanduser()
        metadata = path.lstat()
        if path.is_symlink() or not path.is_file() or metadata.st_uid != os.geteuid() or metadata.st_mode & 0o077:
            raise RuntimeError("neodata_private_credential_required")
        value = path.read_text(encoding="utf-8").strip()
    if not value or any(char.isspace() for char in value) or len(value) > 16384:
        raise RuntimeError("neodata_credential_unavailable")
    return value


def publication_time(value):
    """NeoData supplies epoch seconds (occasionally milliseconds), never local time."""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError("invalid_publish_time")
    number = float(value)
    if number >= 10**12:
        number /= 1000
    if not math.isfinite(number) or not 0 < number < 4102444800:
        raise ValueError("invalid_publish_time")
    return datetime.fromtimestamp(number, timezone.utc).isoformat().replace("+00:00", "Z")


class NeoDataClient:
    def __init__(self, timeout=25):
        self._token = token()
        self.timeout = timeout
        self.serial = 0
        self.session = None

    def _rpc(self, method, params, notification=False):
        self.serial += 1
        payload = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notification:
            payload["id"] = self.serial
        headers = {"Authorization": "Bearer " + self._token, "Content-Type": "application/json",
                   "Accept": "application/json, text/event-stream"}
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        request = Request(ENDPOINT, data=json.dumps(payload, ensure_ascii=False).encode(), headers=headers, method="POST")
        try:
            with urlopen(request, timeout=self.timeout) as response:
                self.session = response.headers.get("Mcp-Session-Id", self.session)
                raw = response.read()
            if notification:
                return {}
            text = raw.decode("utf-8")
            try:
                value = json.loads(text)
            except ValueError:
                value = next(json.loads(line[5:].strip()) for line in text.splitlines()
                             if line.startswith("data:") and line[5:].strip().startswith("{"))
            if not isinstance(value, dict) or value.get("id") != self.serial or "error" in value or not isinstance(value.get("result"), dict):
                raise ValueError("invalid_rpc_response")
            return value["result"]
        except (HTTPError, URLError, OSError, ValueError, StopIteration):
            # Never expose bearer tokens, request headers or provider response bodies.
            raise RuntimeError("neodata_transport_or_protocol_error") from None

    def search(self, keywords, cutoff):
        self._rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                 "clientInfo": {"name": "future-signal-joint-news", "version": "1.0"}})
        self._rpc("notifications/initialized", {}, notification=True)
        tools = self._rpc("tools/list", {}).get("tools", [])
        if not any(isinstance(row, dict) and row.get("name") == TOOL for row in tools):
            raise RuntimeError("neodata_news_tool_unavailable")
        # A calendar filter is only a recall hint; the host checks exact timestamps.
        result = self._rpc("tools/call", {"name": TOOL, "arguments": {
            "query": keywords, "end_date": cutoff.astimezone(timezone.utc).strftime("%Y%m%d")}})
        if result.get("isError"):
            raise RuntimeError("neodata_news_query_failed")
        for part in result.get("content", []):
            if not isinstance(part, dict) or part.get("type") != "text":
                continue
            try:
                data = json.loads(part.get("text", ""))
            except (TypeError, ValueError):
                continue
            if isinstance(data, dict) and data.get("status") == "success" and isinstance(data.get("result"), list):
                return data["result"][:100]
        raise RuntimeError("neodata_invalid_news_response")
