"""Reads the organizers' scorer branches (zz-scorer-public-<date>-<time>), values their 20 runs with our scorer and appends each new branch to iterations/leaderboard.json.
Exists to see what the organizers measured on each live commit, in our own EUR, without running anything: read-only. CLI: python -m coach.leaderboard."""

from __future__ import annotations

import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from coach import hr, import_tests, measure, score

PREFIX = "zz-scorer-public-"
BOARD = measure.ROOT / "iterations" / "leaderboard.json"
CACHE = measure.RUNS / "leaderboard"
READERS = 10


def buyer_code(test_name: str) -> str:
    """The public buyer a scorer test copies: 'SCORE P-001 ...' -> 'P-001'."""
    parts = test_name.split()
    return parts[1] if len(parts) > 1 and parts[0] == "SCORE" else measure.code_of(test_name)


def madrid_time(branch_name: str) -> str:
    """The branch's creation time from its name (UTC) as Madrid time, or the raw suffix if it does not parse."""
    stamp = branch_name[len(PREFIX):]
    try:
        utc = datetime.strptime(stamp, "%Y%m%d-%H%M%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return stamp
    return utc.astimezone(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d %H:%M")


def read_run(test: dict, branch: dict) -> dict:
    """The scorer's latest run of one test as a raw run in measure's format (cached once graded)."""
    code = buyer_code(test["name"])
    path = CACHE / branch["name"] / f"{code}.json"
    if path.exists():
        return json.loads(path.read_text())
    out = hr.call("get_adversarial_test_runs", {"testId": test["id"], "useCaseId": hr.USE_CASE, "branchId": branch["id"]})
    runs = out.get("runs", {})
    runs = runs.get("runs", []) if isinstance(runs, dict) else runs
    meta = max(runs, key=lambda r: r.get("created_at") or "", default={})
    transcript = measure.fetch_transcript(meta["target_run_id"]) if meta.get("target_run_id") else []
    raw = {"test_id": test["id"], "test_code": code, "test_name": test["name"], "rep": 1, "branch_id": branch["id"],
           "scenario_run_id": meta.get("id"), "persona": test["persona"], "transcript": transcript,
           "meta": {k: v for k, v in meta.items() if k != "adversarial_input_snapshot"}}
    if transcript and measure._graded(raw["meta"]):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(raw, indent=1, ensure_ascii=False))
    return raw


def entry(branch: dict, raws: list[dict]) -> dict:
    """One leaderboard line: when, which commit was scored (the branch head: the development-branch commit it was
    forked from), EUR and counted sales by our scorer."""
    runs = [score.score_run(r) for r in raws]
    graded = sum(1 for r in raws if r["transcript"] and measure._graded(r["meta"]))
    return {"branch": branch["name"], "branch_id": branch["id"], "time": madrid_time(branch["name"]),
            "commit": branch.get("head_commit_id"), "commit_message": branch.get("head_message", ""),
            "eur": round(sum(r["eur"] for r in runs), 2), "sales": sum(r["sale"] for r in runs),
            "runs": len(runs), "graded": graded, "penalties": sum(r["penalty"] for r in runs),
            "reasons": dict(Counter(r["reason"] for r in runs if not r["sale"])),
            "tests": {r["test"]: {"eur": r["eur"], "reason": r["reason"], "run_id": r["run_id"]} for r in runs}}


def read_branch(branch: dict) -> dict:
    """Read and value every scorer run on one branch."""
    tests = [t for t in measure.list_tests(branch["id"]) if t["name"].startswith("SCORE ")]
    with ThreadPoolExecutor(max_workers=READERS) as pool:
        raws = list(pool.map(lambda t: read_run(t, branch), tests))
    head = hr.call("get_commit_history", {"use_case_id": hr.USE_CASE, "branch_id": branch["id"]}).get("commits") or [{}]
    return entry({**branch, "head_message": head[0].get("message", "")}, raws)


def line(e: dict) -> str:
    """One printed line per scorer branch."""
    state = "" if e["graded"] == e["runs"] and e["runs"] else f" · only {e['graded']} of {e['runs']} runs graded, not stored"
    return (f"{e['time']} · commit {e['commit']} ({e['commit_message'][:50]}) · {e['eur']:g} EUR · {e['sales']} counted sales of {e['runs']} runs"
            f"{state} · {e['branch']}")


def merge(board: list[dict], new: list[dict]) -> list[dict]:
    """The stored board plus the new complete branches (a branch is stored once), oldest first."""
    seen = {e["branch_id"] for e in board}
    added = [e for e in new if e["branch_id"] not in seen and e["runs"] and e["graded"] == e["runs"]]
    return sorted(board + added, key=lambda e: e["branch"])


def main(argv: list[str]) -> int:
    """CLI: read every scorer branch not stored yet, print one line per branch, append the complete new ones."""
    board = json.loads(BOARD.read_text()) if BOARD.exists() else []
    stored = {e["branch_id"] for e in board}
    scorer = [b for name, b in sorted(import_tests.branches().items()) if name.startswith(PREFIX)]
    new = [read_branch(b) for b in scorer if b["id"] not in stored]
    merged = merge(board, new)
    if merged != board:
        BOARD.write_text(json.dumps(merged, indent=1, ensure_ascii=False) + "\n")
    for e in sorted(board + new, key=lambda e: e["branch"]):
        print(line(e))
    print(f"{len(merged) - len(board)} new of {len(scorer)} scorer branches stored in {BOARD.relative_to(measure.ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
