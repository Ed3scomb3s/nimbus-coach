"""Print compact transcripts of runs: one short line per message / tool call.
  HR_MCP_TOKEN=... python3 -I claude_eval/peek.py <target_run_id> [...]   (or via: claude_eval/run.sh is for runs; use peek.sh)"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import hrmcp  # noqa: E402

USE_CASE = "01a21e99-f910-7945-ad4a-2c8978f5f49a"
AGENT_NODE = "01a21e99-f93d-72f7-99fb-b711e14adf80"


def compact(c: hrmcp.Client, run_id: str, width: int = 160) -> str:
    out = c.call("view_run", {"run_id": run_id, "use_case_id": USE_CASE, "action": "node", "node_id": AGENT_NODE})
    lines = [f"== {run_id}"]
    for m in (out.get("transcript") or {}).get("messages", []):
        role, text = m.get("role"), (m.get("content") or "").replace("\n", " ").strip()
        if role == "assistant":
            if text:
                lines.append(f"PABLO: {text[:width]}")
            for tc in m.get("tool_calls") or []:
                lines.append(f"  [{tc.get('name')}({json.dumps(tc.get('args') or {})[:width]})]")
        elif role == "user" and text:
            lines.append(f"BUYER: {text[:width]}")
        elif role == "tool":
            lines.append(f"  -> {text[:width]}")
        elif role == "event":
            lines.append(f"  ({text})")
    return "\n".join(lines)


if __name__ == "__main__":
    c = hrmcp.Client("264b77cf-ff97-47a3-93ae-9b554a69c2f5")
    for rid in sys.argv[1:]:
        try:
            print(compact(c, rid))
        except Exception as e:  # noqa: BLE001
            print(f"== {rid}: {str(e)[:120]}")
