"""Calls HappyRobot MCP tools over HTTP (JSON-RPC, bearer token from HR_MCP_TOKEN or the Claude Code sign-in).
Exists so the loop can drive HappyRobot without an interactive session; retries "upstream connect error". CLI: python -m coach.hr <tool> [json]."""

from __future__ import annotations

import json
import os
import sys
import threading
import time
from pathlib import Path

import httpx

URL = "https://mcp.platform.eu.happyrobot.ai/prisma/mcp"
CREDS = Path(
    os.environ.get("CLAUDE_CONFIG_DIR", "/home/etienne/.codarastudio/claude-cli/live/home")
) / ".credentials.json"

# Fixed ids for Team 02 (see briefs/FACTS.md)
USE_CASE = "01a21e99-f910-7945-ad4a-2c8978f5f49a"
DEV_BRANCH = "01a21e99-f916-7c9e-b476-3a36d89b5c80"
AGENT_NODE = "01a21e99-f93d-72f7-99fb-b711e14adf80"
PROMPT_NODE = "01a21e99-f93d-72f7-99fb-b70d24e4901c"
TOOL_NODES = {
    "get_catalog": "01a21e99-f93d-72f7-99fb-b715ea1ab040",
    "price_quote": "01a21e99-f93d-72f7-99fb-b713155bb18a",
    "create_order": "01a21e99-f93d-72f7-99fb-b712b4074e8b",
}

# development-branch is what is scored: it changes only through a merged pull request.
# These are the only non-read tools allowed to name it (fork from it, PR into it, run tests on it).
DEV_ALLOWED = {"create_branch", "create_pull_request", "review_pull_request", "merge_pull_request",
               "run_adversarial_test", "create_deployment", "start_authoring_session"}
READ_PREFIXES = ("get_", "list_", "view_", "inspect_", "query_", "search_", "describe_", "find_", "read_",
                 "compare_", "preview_", "validate_")

# The action node each tool runs (what the tool really does)
ACTION_NODES = {
    "get_catalog": "01a21e99-f93d-72f7-99fb-b70e36011e93",   # Read catalog
    "price_quote": "01a21e99-f93d-72f7-99fb-b71051a72277",   # Compute quote
    "create_order": "01a21e99-f93d-72f7-99fb-b70fea7219c1",  # Write order
}

RETRYABLE = ("upstream connect error", "fetch failed", "reset", "timeout", "502", "503", "504", "temporarily")


class HRError(RuntimeError):
    pass


def _token() -> str:
    tok = os.environ.get("HR_MCP_TOKEN")
    if tok:
        return tok
    if CREDS.exists():
        data = json.loads(CREDS.read_text())
    else:  # macOS keeps Claude Code's credentials in the keychain, not in a file
        import subprocess
        out = subprocess.run(["security", "find-generic-password", "-s", "Claude Code-credentials", "-w"],
                             capture_output=True, text=True)
        data = json.loads(out.stdout or "{}")
    for entry in data.get("mcpOAuth", {}).values():
        if entry.get("serverName") == "happyrobot":
            return entry["accessToken"]
    raise HRError("no happyrobot token: set HR_MCP_TOKEN or sign in with /mcp")


def _parse_body(resp: httpx.Response) -> dict:
    ctype = resp.headers.get("content-type", "")
    text = resp.text
    if "text/event-stream" in ctype:
        last = None
        for line in text.splitlines():
            if line.startswith("data:"):
                payload = line[5:].strip()
                if payload:
                    try:
                        msg = json.loads(payload)
                    except json.JSONDecodeError:
                        continue
                    if "result" in msg or "error" in msg:
                        last = msg
        if last is None:
            raise HRError(f"no JSON-RPC result in event stream: {text[:300]}")
        return last
    return json.loads(text)


class Client:
    def __init__(self, timeout: float = 120.0):
        self._http = httpx.Client(timeout=timeout)
        self._lock = threading.RLock()
        self._session_id: str | None = None
        self._id = 0
        self._auth_session: str | None = None
        self._tool_schemas: dict[str, dict] = {}

    # -- transport -------------------------------------------------------
    def _headers(self) -> dict:
        h = {
            "Authorization": f"Bearer {_token()}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        if self._session_id:
            h["Mcp-Session-Id"] = self._session_id
        return h

    def _next_id(self) -> int:
        with self._lock:
            self._id += 1
            return self._id

    def _post(self, payload: dict) -> httpx.Response:
        return self._http.post(URL, headers=self._headers(), json=payload)

    def _initialize(self) -> None:
        resp = self._post({
            "jsonrpc": "2.0", "id": self._next_id(), "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "nimbus-coach", "version": "0.1"},
            },
        })
        if resp.status_code >= 400:
            raise HRError(f"initialize failed: HTTP {resp.status_code} {resp.text[:300]}")
        self._session_id = resp.headers.get("mcp-session-id")
        _parse_body(resp)
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _rpc(self, method: str, params: dict, attempts: int = 6) -> dict:
        delay = 2.0
        last_err = ""
        for i in range(attempts):
            try:
                with self._lock:
                    need_init = self._session_id is None
                if need_init:
                    with self._lock:
                        if self._session_id is None:
                            self._initialize()
                resp = self._post({"jsonrpc": "2.0", "id": self._next_id(), "method": method, "params": params})
                if resp.status_code in (401, 404) and i < attempts - 1:
                    # session expired or token rotated: start a new session
                    self._session_id = None
                    last_err = f"HTTP {resp.status_code}"
                elif resp.status_code >= 500 or resp.status_code == 429:
                    last_err = f"HTTP {resp.status_code} {resp.text[:200]}"
                elif resp.status_code >= 400:
                    raise HRError(f"{method}: HTTP {resp.status_code} {resp.text[:500]}")
                else:
                    msg = _parse_body(resp)
                    if "error" in msg:
                        err = json.dumps(msg["error"])[:500]
                        if any(k in err.lower() for k in RETRYABLE):
                            last_err = err
                        else:
                            raise HRError(f"{method}: {err}")
                    else:
                        return msg["result"]
            except (httpx.TransportError, json.JSONDecodeError) as e:
                last_err = repr(e)[:300]
            time.sleep(delay)
            delay = min(delay * 2, 30)
        raise HRError(f"{method}: gave up after {attempts} attempts: {last_err}")

    # -- tools -----------------------------------------------------------
    def list_tools(self) -> list[dict]:
        tools = self._rpc("tools/list", {}).get("tools", [])
        self._tool_schemas = {t["name"]: t.get("inputSchema", {}) for t in tools}
        return tools

    def _accepts_session(self, tool: str) -> bool:
        if not self._tool_schemas:
            self.list_tools()
        props = self._tool_schemas.get(tool, {}).get("properties", {})
        return "authoring_session_id" in props

    def auth_session(self) -> str:
        if self._auth_session is None:
            out = self.call("start_authoring_session", {"mode": "classic"}, _session=False)
            sid = None
            if isinstance(out, dict):
                sid = out.get("authoring_session_id") or out.get("authoringSessionId") or out.get("id")
            if not sid:
                raise HRError(f"start_authoring_session returned no id: {str(out)[:300]}")
            self._auth_session = sid
        return self._auth_session

    def call(self, tool: str, args: dict | None = None, _session: bool = True):
        """Call one MCP tool and return its parsed result (JSON if possible, else text)."""
        args = dict(args or {})
        dev_write_guard(tool, args)
        if _session and "authoring_session_id" not in args and self._accepts_session(tool):
            args["authoring_session_id"] = self.auth_session()
        delay = 3.0
        for i in range(5):
            result = self._rpc("tools/call", {"name": tool, "arguments": args})
            parsed = _content(result)
            if result.get("isError"):
                text = parsed if isinstance(parsed, str) else json.dumps(parsed)
                if any(k in text.lower() for k in RETRYABLE) and i < 4:
                    time.sleep(delay)
                    delay = min(delay * 2, 30)
                    continue
                raise HRError(f"{tool}: {text[:1500]}")
            return parsed
        raise HRError(f"{tool}: retries exhausted")


def dev_write_guard(tool: str, args: dict) -> None:
    """Refuse any write on development-branch other than the pull-request path."""
    if tool in DEV_ALLOWED or tool.startswith(READ_PREFIXES):
        return
    if DEV_BRANCH in json.dumps(args):
        raise HRError(f"{tool} on development-branch refused: changes go through a pull request")


def _content(result: dict):
    if "structuredContent" in result and result["structuredContent"] is not None:
        return result["structuredContent"]
    parts = [c.get("text", "") for c in result.get("content", []) if c.get("type") == "text"]
    text = "\n".join(parts)
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return text


_default: Client | None = None
_default_lock = threading.Lock()


def client() -> Client:
    """The process-wide MCP client (one HTTP session, one classic authoring session)."""
    global _default
    with _default_lock:
        if _default is None:
            _default = Client()
        return _default


def call(tool: str, args: dict | None = None):
    """Call one MCP tool with the shared client."""
    return client().call(tool, args)


def main(argv: list[str]) -> int:
    """CLI: print the result of one tool call."""
    if not argv:
        print(__doc__)
        return 2
    tool = argv[0]
    args = json.loads(argv[1]) if len(argv) > 1 else {}
    if tool == "--list":
        for t in client().list_tools():
            print(t["name"])
        return 0
    if tool == "--schema":
        for t in client().list_tools():
            if t["name"] == args.get("name"):
                print(json.dumps(t, indent=2))
        return 0
    out = call(tool, args)
    print(out if isinstance(out, str) else json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
