#!/bin/sh
# Same token handling as run.sh: Keychain -> HR_MCP_TOKEN for this process only, never printed.
set -e
HR_MCP_TOKEN="${HR_MCP_TOKEN:-$(security find-generic-password -s "Claude Code-credentials" -w 2>/dev/null | python3 -I -c '
import json, sys
d = json.load(sys.stdin)
print(next(v["accessToken"] for v in d.get("mcpOAuth", {}).values() if v.get("serverName") == "happyrobot"))
')}"
export HR_MCP_TOKEN
exec python3 -I "$(dirname "$0")/peek.py" "$@"
