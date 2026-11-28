"""Changes HappyRobot: candidate branch, push agent/ files, commit, PR, approve, merge, verify the deploy.
Exists to keep every live change on one checked path; tool names and parameters are never changed. CLI: python -m coach.hrctl verify."""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

from coach import hr
from coach.measure import log, remember_branch

ROOT = Path(__file__).resolve().parent.parent
AGENT = ROOT / "agent"
KNOWN = Path(__file__).parent / "known_commits.json"  # development-branch commits the coach accepts as its base
ALERT = ROOT / "ALERT"
DEV_ENV = "development"
# Set to False (loop --dry-run) to make every call that changes the live agent raise.
LIVE_CHANGES_ALLOWED = True


def _live_guard(what: str) -> None:
    if not LIVE_CHANGES_ALLOWED:
        raise hr.HRError(f"{what} refused: live changes are disabled (dry run)")


def target(branch_id: str) -> dict:
    """The update_* target for a workflow branch."""
    return {"type": "branch", "use_case_id": hr.USE_CASE, "branch_id": branch_id}


def _find_id(obj, *keys):
    """Find the first value for one of keys anywhere in a nested result."""
    if isinstance(obj, dict):
        for k in keys:
            if isinstance(obj.get(k), str):
                return obj[k]
        for v in obj.values():
            found = _find_id(v, *keys)
            if found:
                return found
    elif isinstance(obj, list):
        for v in obj:
            found = _find_id(v, *keys)
            if found:
                return found
    return None


# -- agent files --------------------------------------------------------------
def read_agent(folder: Path = AGENT) -> dict:
    """Read prompt, tool descriptions and initial message from agent/."""
    return {"prompt": (folder / "prompt.md").read_text().rstrip() + "\n",
            "tools": json.loads((folder / "tools.json").read_text()),
            "initial_message": (folder / "initial_message.txt").read_text().strip()}


def write_agent(agent: dict, folder: Path = AGENT) -> None:
    """Write prompt, tool descriptions and initial message to a folder."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "prompt.md").write_text(agent["prompt"].rstrip() + "\n")
    (folder / "tools.json").write_text(json.dumps(agent["tools"], indent=2, ensure_ascii=False) + "\n")
    (folder / "initial_message.txt").write_text(agent["initial_message"].strip() + "\n")


def node_values(branch_id: str, node_id: str) -> dict:
    """A node's current configuration on a branch."""
    out = hr.call("get_node_schema", {"target": target(branch_id), "node_id": node_id})
    return out.get("current_values", {})


def _vars(value) -> str:
    """A rich-text column value as text, variables as {{name}}."""
    if isinstance(value, list):
        return "".join(_vars(v) for v in value)
    if isinstance(value, dict):
        if value.get("type") == "variable":
            return "{{" + str(value.get("variable_id")) + "}}"
        return value.get("text", "") + _vars(value.get("children", []))
    return ""


def tool_reality(branch_id: str = hr.DEV_BRANCH) -> str:
    """Each tool's parameters (with required flags) and the code of the action it runs, read from the workflow."""
    out = []
    for tool, node in hr.TOOL_NODES.items():
        cur = node_values(branch_id, node)
        params = ", ".join(f"{p['name']} ({'required' if p.get('required') else 'optional'}: {p.get('description') or ''})"
                           for p in cur.get("parameters") or [])
        conf = hr.call("get_node_schema", {"target": target(branch_id), "node_id": hr.ACTION_NODES[tool]}).get("current_configuration") or {}
        if conf.get("sql"):
            action = "SQL:\n```sql\n" + re.sub(r"\{\{\$var:[0-9a-f-]+\.(\w+)\}\}", r"{{\1}}", conf["sql"]) + "\n```"
        else:
            cols = ", ".join(f"{c['columnName']} = {_vars(c.get('value')) or 'default'}" for c in conf.get("columnValues") or [])
            action = f"inserts into table {conf.get('tableName')}: {cols}"
        out.append(f"### {tool}\nparameters: {params or 'none'}\naction: {action}")
    return "\n\n".join(out)


def branch_agent(branch_id: str) -> dict:
    """Prompt, tool descriptions and model as they are on a branch (the initial message cannot be read back)."""
    pv = node_values(branch_id, hr.PROMPT_NODE)
    return {"prompt": (pv.get("prompt") or "").rstrip() + "\n", "model": pv.get("model"),
            "tools": {t: (node_values(branch_id, n).get("description") or "").strip() for t, n in hr.TOOL_NODES.items()}}


def seed_problems(branch_id: str) -> str | None:
    """Why a branch someone else made cannot race as a seeded lane: it must start at the head of development-branch,
    have no uncommitted edits, and change only the Prompt node (prompt and opening line) and tool descriptions."""
    dev = hr.call("get_commit_history", {"use_case_id": hr.USE_CASE, "branch_id": hr.DEV_BRANCH, "limit": 1})["commits"][0]["id"]
    hist = hr.call("get_commit_history", {"use_case_id": hr.USE_CASE, "branch_id": branch_id, "limit": 50})
    if hist.get("uncommitted_changes"):
        return f"{hist['uncommitted_changes']} uncommitted changes"
    if dev not in {c["id"] for c in hist.get("commits") or []}:
        return "does not start at the head of development-branch"
    changes = hr.call("compare_commits", {"use_case_id": hr.USE_CASE, "branch_id": branch_id, "from_commit_id": dev}).get("changes") or []
    allowed = {hr.PROMPT_NODE, *hr.TOOL_NODES.values()}
    other = [f"{c.get('object_type')} {c.get('name')} {c.get('change')}" for c in changes if c.get("id") not in allowed]
    if other:
        return "changes more than prompt, opening line and tool descriptions: " + ", ".join(other)
    tools = {t: node_values(branch_id, n) for t, n in hr.TOOL_NODES.items()}
    base = {t: node_values(hr.DEV_BRANCH, n) for t, n in hr.TOOL_NODES.items()}
    for t in tools:
        if tools[t].get("name") != t or tools[t].get("parameters") != base[t].get("parameters"):
            return f"tool {t}: name or parameters changed"
    if node_values(branch_id, hr.PROMPT_NODE).get("model") != node_values(hr.DEV_BRANCH, hr.PROMPT_NODE).get("model"):
        return "model changed"
    return None


# -- branch and push ----------------------------------------------------------
def fresh_branch(name: str, from_branch: str = hr.DEV_BRANCH) -> tuple[str, str]:
    """Fork a new branch and remember it: (name, id). If the name is taken (a round that died left its branches),
    take a fresh name with the time appended; an old branch is never reused or reset."""
    tried = name
    for suffix in ("", time.strftime("-%H%M"), time.strftime("-%H%M%S"), f"-{time.time_ns() % 10**9}"):
        tried = name + suffix
        try:
            out = hr.call("create_branch", {"use_case_id": hr.USE_CASE, "branch_id": from_branch, "name": tried})
        except hr.HRError as e:
            if "already exists" in str(e):
                log(f"branch name {tried} is taken, trying a fresh one")
                continue
            raise
        if isinstance(out, dict) and out.get("success") is False and "already exists" in str(out.get("error", "")):
            log(f"branch name {tried} is taken, trying a fresh one")
            continue
        bid = _find_id(out, "branch_id", "id")
        if not bid:
            raise hr.HRError(f"create_branch returned no id: {str(out)[:300]}")
        remember_branch(tried, bid)
        log(f"branch {tried} = {bid}")
        return tried, bid
    raise hr.HRError(f"no free branch name for {name} (last tried {tried})")


def new_branch(name: str, from_branch: str = hr.DEV_BRANCH) -> str:
    """Fork a branch from development-branch and remember its id (a fresh name if `name` is taken)."""
    return fresh_branch(name, from_branch)[1]


def push_agent(branch_id: str, agent: dict, base: dict | None = None) -> list[str]:
    """Push prompt, tool descriptions and initial message where they differ. Returns what changed."""
    if branch_id == hr.DEV_BRANCH:
        raise hr.HRError("never edit development-branch directly")
    changed = []
    cur_prompt = node_values(branch_id, hr.PROMPT_NODE).get("prompt", "")
    if cur_prompt.strip() != agent["prompt"].strip():
        hr.call("update_prompt", {"target": target(branch_id), "prompt_node_id": hr.PROMPT_NODE,
                                  "newMarkdown": agent["prompt"], "summary": "coach: new prompt"})
        changed.append("prompt")
    for tool, desc in agent["tools"].items():
        node = hr.TOOL_NODES[tool]
        cur = node_values(branch_id, node)
        if cur.get("name") != tool:
            raise hr.HRError(f"tool node {node} is {cur.get('name')!r}, expected {tool!r}")
        if (cur.get("description") or "").strip() == desc.strip():
            continue
        msg = cur.get("message") or {}
        params = [{"name": p["name"], "description": p.get("description") or "", "required": bool(p.get("required"))}
                  for p in cur.get("parameters") or []]
        hr.call("update_tool", {"target": target(branch_id), "tool_node_id": node, "description": desc,
                                "messageType": msg.get("type") or "none",
                                "messageDescription": (msg.get("description") or "") if msg.get("type") == "ai" else "",
                                "messageExample": msg.get("example") or "", "parameters": params,
                                "summary": f"coach: new description for {tool}"})
        after = node_values(branch_id, node)
        if after.get("name") != tool or [p["name"] for p in after.get("parameters") or []] != [p["name"] for p in params]:
            raise hr.HRError(f"update_tool changed {tool}'s name or parameters: refusing")
        changed.append(f"tool:{tool}")
    if agent.get("model") and agent["model"] != node_values(branch_id, hr.PROMPT_NODE).get("model"):
        hr.call("suggest_model", {"target": target(branch_id), "prompt_node_id": hr.PROMPT_NODE, "modelId": agent["model"],
                                  "reasoning": "coach experiment: same prompt, another model"})
        if node_values(branch_id, hr.PROMPT_NODE).get("model") != agent["model"]:
            raise hr.HRError(f"model is not {agent['model']} after suggest_model")
        changed.append("model")
    base_initial = (base or read_agent())["initial_message"]
    if agent["initial_message"].strip() != base_initial.strip():
        hr.call("set_initial_message", {"target": target(branch_id), "prompt_node_id": hr.PROMPT_NODE,
                                        "initialMessage": agent["initial_message"],
                                        "summary": "coach: new initial message"})
        changed.append("initial_message")
    log(f"pushed to {branch_id}: {changed or 'nothing'}")
    return changed


def commit(branch_id: str, message: str) -> str | None:
    """Commit the uncommitted changes of a candidate branch."""
    if branch_id == hr.DEV_BRANCH:
        raise hr.HRError("never commit on development-branch: candidates go on their own branch")
    out = hr.call("commit_branch", {"use_case_id": hr.USE_CASE, "branch_id": branch_id, "message": message})
    cid = (out.get("commit") or {}).get("id") if isinstance(out, dict) else None
    log(f"committed {branch_id}: {cid}")
    return cid


# -- PR, merge, deploy --------------------------------------------------------
def open_pr(source_branch_id: str, title: str, description: str) -> str:
    """Open a pull request from a candidate branch into development-branch."""
    _live_guard("open_pr")
    out = hr.call("create_pull_request", {"use_case_id": hr.USE_CASE, "source_branch_id": source_branch_id,
                                          "target_branch_id": hr.DEV_BRANCH, "title": title[:200],
                                          "description": description[:4000]})
    pr = _find_id(out, "pull_request_id", "id")
    if not pr:
        raise hr.HRError(f"create_pull_request returned no id: {str(out)[:300]}")
    log(f"PR {pr}")
    return pr


def approve(pr: str) -> None:
    """Approve a pull request (self-approval is allowed on this org)."""
    hr.call("review_pull_request", {"use_case_id": hr.USE_CASE, "pull_request_id": pr, "type": "approve"})


def get_pr(pr: str) -> dict:
    """Read a pull request with its merge blockers and checks."""
    return hr.call("get_pull_request", {"use_case_id": hr.USE_CASE, "pull_request_id": pr})


def _blockers(pr_info: dict) -> list:
    b = _deep_get(pr_info, "merge_blockers")
    return b if isinstance(b, list) else ([] if not b else [b])


def _deep_get(obj, key):
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            r = _deep_get(v, key)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = _deep_get(v, key)
            if r is not None:
                return r
    return None


def merge(pr: str, wait_s: int = 300) -> None:
    """Merge a pull request once it has no merge blockers."""
    _live_guard("merge")
    t0 = time.time()
    while True:
        blockers = _blockers(get_pr(pr))
        if not blockers:
            break
        if time.time() - t0 > wait_s:
            raise hr.HRError(f"PR {pr} still blocked: {json.dumps(blockers)[:500]}")
        log(f"PR {pr} blocked: {json.dumps(blockers)[:200]}")
        time.sleep(15)
    hr.call("merge_pull_request", {"use_case_id": hr.USE_CASE, "pull_request_id": pr})
    log(f"merged PR {pr}")


def dev_target() -> dict:
    """The development deployment target."""
    out = hr.call("get_deployment_targets", {"use_case_id": hr.USE_CASE})
    for t in out.get("targets", []):
        if t.get("environment") == DEV_ENV:
            return t
    raise hr.HRError("no development deployment target")


def deploy(wait_s: int = 480, nudge_after_s: int = 120) -> dict:
    """A merge into development-branch auto-deploys (onPullRequestMerge). Wait for it; only call
    create_deployment if the live commit still is not the branch head after nudge_after_s."""
    _live_guard("deploy")
    t0 = time.time()
    nudged = False
    while time.time() - t0 < wait_s:
        time.sleep(15)
        ok, info = verify_deployed()
        if ok:
            return info
        status = (dev_target().get("latest_deployment") or {}).get("status")
        log(f"deploy status {status}: {info}")
        if status in ("failed", "checks_failed", "error"):
            raise hr.HRError(f"deployment failed: {status}")
        if not nudged and time.time() - t0 > nudge_after_s and info.get("latest_commit") != info.get("head_commit"):
            t = dev_target()
            out = hr.call("create_deployment", {"use_case_id": hr.USE_CASE, "target_id": t["id"]})
            log(f"no auto-deploy seen: deployment requested: {str(out)[:200]}")
            nudged = True
    raise hr.HRError("deployment did not publish in time")


def verify_deployed() -> tuple[bool, dict]:
    """True when development runs the head of development-branch and nothing is uncommitted."""
    t = dev_target()
    head = t.get("head_commit_id")
    main = next((d for d in t.get("live", []) if d.get("is_main")), {})
    latest = t.get("latest_deployment") or {}
    hist = hr.call("get_commit_history", {"use_case_id": hr.USE_CASE, "branch_id": hr.DEV_BRANCH, "limit": 1})
    hist_head = (hist.get("commits") or [{}])[0].get("id")
    info = {"head_commit": head, "history_head": hist_head, "live_commit": main.get("commit_id"),
            "latest_status": latest.get("status"), "latest_commit": latest.get("commit_id"),
            "uncommitted": hist.get("uncommitted_changes")}
    ok = (head == hist_head == main.get("commit_id") and latest.get("status") == "published"
          and latest.get("commit_id") == head and not hist.get("uncommitted_changes"))
    return ok, info


def known_commits() -> list[str]:
    """Commit ids of development-branch the coach knows: those there at takeover plus its own merges."""
    return json.loads(KNOWN.read_text())["commits"]


def remember_commit(commit_id: str) -> None:
    """Add a merge commit made by the coach to coach/known_commits.json."""
    data = json.loads(KNOWN.read_text())
    if commit_id and commit_id not in data["commits"]:
        data["commits"].append(commit_id)
        KNOWN.write_text(json.dumps(data, indent=1) + "\n")


def dev_head() -> str | None:
    """The commit id at the head of development-branch (what the live agent is built from)."""
    hist = hr.call("get_commit_history", {"use_case_id": hr.USE_CASE, "branch_id": hr.DEV_BRANCH, "limit": 1})
    return ((hist.get("commits") or [{}])[0]).get("id")


def watchdog() -> str | None:
    """None if development-branch is safe to build on; else what was found (also written to ALERT)."""
    hist = hr.call("get_commit_history", {"use_case_id": hr.USE_CASE, "branch_id": hr.DEV_BRANCH, "limit": 1})
    head = (hist.get("commits") or [{}])[0]
    problems = []
    if head.get("id") not in known_commits():
        problems.append(f"head of development-branch is {head.get('id')} ({head.get('message', '')[:80]!r}), "
                        f"not a commit the coach made or started from")
    if hist.get("uncommitted_changes"):
        problems.append(f"development-branch has {hist['uncommitted_changes']} uncommitted change(s): someone edits it by hand")
    if not problems:
        return None
    text = time.strftime("%H:%M ") + "coach stopped: " + "; ".join(problems) + "\n"
    ALERT.write_text(text)
    return text.strip()


def ship(branch_id: str, title: str, description: str) -> dict:
    """PR -> approve -> merge -> deploy -> verify. Returns the verify info."""
    pr = open_pr(branch_id, title, description)
    try:
        approve(pr)
    except hr.HRError as e:
        log(f"approve: {e}")  # may already be approved or not required
    merge(pr)
    info = deploy()
    remember_commit(info.get("head_commit"))
    info["pull_request_id"] = pr
    return info


def main(argv: list[str]) -> int:
    """CLI: verify the deploy."""
    cmd = argv[0] if argv else "verify"
    if cmd == "verify":
        ok, info = verify_deployed()
        print(json.dumps({"ok": ok, **info}, indent=2))
        return 0 if ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
