"""Minimal HappyRobot MCP client over HTTP JSON-RPC, standard library only (Python 3.9+).
Protocol handling follows coach/hr.py on the coach-loop branch. Token: HR_MCP_TOKEN (see run.sh)."""
from __future__ import annotations

import json
import os
import threading
import time
import urllib.error
import urllib.request

URL = "https://mcp.platform.eu.happyrobot.ai/prisma/mcp"
RETRYABLE = ("upstream connect error", "fetch failed", "reset", "timeout", "502", "503", "504", "temporarily")


class HRError(RuntimeError):
    pass


def _parse(body: str, ctype: str) -> dict:
    if "text/event-stream" in ctype:
        last = None
        for line in body.splitlines():
            if line.startswith("data:") and line[5:].strip():
                try:
                    msg = json.loads(line[5:].strip())
                except json.JSONDecodeError:
                    continue
                if "result" in msg or "error" in msg:
                    last = msg
        if last is None:
            raise HRError("no JSON-RPC result in event stream")
        return last
    return json.loads(body)


class Client:
    def __init__(self, session_id: str | None = None):
        self.token = os.environ.get("HR_MCP_TOKEN") or ""
        if not self.token:
            raise HRError("HR_MCP_TOKEN is not set: run through claude_eval/run.sh")
        self.auth_session = session_id
        self._mcp_session = None
        self._id = 0
        self._lock = threading.RLock()

    def _post(self, payload: dict, timeout: float = 120) -> tuple[int, str, str, dict]:
        h = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json",
             "Accept": "application/json, text/event-stream"}
        if self._mcp_session:
            h["Mcp-Session-Id"] = self._mcp_session
        req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers=h, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                ctype = r.headers.get("content-type", "")
                if "text/event-stream" not in ctype:
                    return r.status, r.read().decode(), ctype, dict(r.headers)
                # the stream can stay open: stop at the first JSON-RPC result or error
                lines = []
                for raw in r:
                    line = raw.decode(errors="replace").rstrip("\r\n")
                    lines.append(line)
                    if line.startswith("data:") and ('"result"' in line or '"error"' in line):
                        break
                return r.status, "\n".join(lines), ctype, dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode(errors="replace"), e.headers.get("content-type", ""), dict(e.headers)

    def _next(self) -> int:
        with self._lock:
            self._id += 1
            return self._id

    def _init(self) -> None:
        code, body, ctype, hdrs = self._post({"jsonrpc": "2.0", "id": self._next(), "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "nimbus-claude-eval", "version": "0.1"}}})
        if code >= 400:
            raise HRError(f"initialize failed: HTTP {code} {body[:200]}")
        self._mcp_session = {k.lower(): v for k, v in hdrs.items()}.get("mcp-session-id")
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _rpc(self, method: str, params: dict, attempts: int = 6) -> dict:
        delay, last = 2.0, ""
        for i in range(attempts):
            try:
                try:
                    with self._lock:
                        if self._mcp_session is None:
                            self._init()
                except HRError as e:  # 5xx during initialize: retry like any other call
                    last = str(e)[:200]
                    time.sleep(delay)
                    delay = min(delay * 2, 30)
                    continue
                code, body, ctype, _ = self._post({"jsonrpc": "2.0", "id": self._next(), "method": method, "params": params})
                if code in (401, 404) and i < attempts - 1:
                    with self._lock:
                        self._mcp_session = None
                    last = f"HTTP {code}"
                elif code >= 500 or code == 429:
                    last = f"HTTP {code}"
                elif code >= 400:
                    raise HRError(f"{method}: HTTP {code} {body[:300]}")
                else:
                    msg = _parse(body, ctype)
                    if "error" in msg:
                        err = json.dumps(msg["error"])[:300]
                        if not any(k in err.lower() for k in RETRYABLE):
                            raise HRError(f"{method}: {err}")
                        last = err
                    else:
                        return msg["result"]
            except (urllib.error.URLError, OSError, json.JSONDecodeError) as e:  # socket.timeout is OSError on 3.9
                last = repr(e)[:200]
            time.sleep(delay)
            delay = min(delay * 2, 30)
        raise HRError(f"{method}: gave up: {last}")

    def call(self, tool: str, args: dict):
        args = dict(args)
        if self.auth_session and "authoring_session_id" not in args:
            args["authoring_session_id"] = self.auth_session
        for i in range(4):
            res = self._rpc("tools/call", {"name": tool, "arguments": args})
            text = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
            try:
                out = json.loads(text)
            except json.JSONDecodeError:
                out = text
            if res.get("isError"):
                if any(k in text.lower() for k in RETRYABLE) and i < 3:
                    time.sleep(3 * (i + 1))
                    continue
                raise HRError(f"{tool}: {text[:300]}")
            return out
        raise HRError(f"{tool}: retries exhausted")
