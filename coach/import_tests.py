"""Creates the Exam buyers (X-) as adversarial tests on a side branch (default tests/exam) and commits there; keeps their specs in coach/exam_buyers.json.
Exists to estimate the hidden-buyer score with buyers the loop never sees; never touches development-branch. CLI: python -m coach.import_tests [<dir>] [--branch NAME]."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from coach import hr, hrctl, measure, score
from coach.measure import log

BRANCH = "tests/exam"
TRIGGER_SEED = "01a21e99-f93d-72f7-99fb-b71472fa6d4a"  # the workflow's trigger node, as in every existing test


def load_specs(folder: Path) -> list[dict]:
    """Every X- spec in the folder's JSON files, sorted by id, each with its family (the file it came from)."""
    specs = [{**s, "family": re.sub(r"^x\d+-\d+-", "", f.stem)} for f in sorted(folder.glob("*.json")) for s in json.loads(f.read_text())]
    bad = [s.get("id") for s in specs if not str(s.get("id", "")).startswith("X-") or not s.get("adversarial_prompt")]
    if bad:
        raise SystemExit(f"specs without an X- id or a persona: {bad}")
    return sorted(specs, key=lambda s: s["id"])


def spec_needs(s: dict) -> dict:
    """The spec's needs and budget in the scorer's format (a buyer who needs nothing has no budget)."""
    n = s["needs"]
    trap = bool(n.get("needs_nothing"))
    return {"trap": trap, "fiber": n.get("fiber_mb_min") or 0, "lines": n.get("lines") or 0,
            "unlimited": bool(n.get("unlimited_data")), "tv": bool(n.get("tv")), "mesh": bool(n.get("whole_home_wifi")),
            "budget": None if trap else s.get("budget_eur")}


def buyers_from(specs: list[dict]) -> list[dict]:
    """What the repo keeps per Exam buyer: the test's texts, the scorer's needs and our rough ceiling (score.ceiling)."""
    out = []
    for s in specs:
        needs = spec_needs(s)
        eur, _ = score.ceiling(needs, bool(score.SETUP_REJECTED.search(s["adversarial_prompt"])))
        out.append({"id": s["id"], "name": s.get("name") or s["id"], "family": s.get("family", ""), "needs": needs, "ceiling_eur": eur,
                    "opening_message": s.get("opening_message") or "Hello?", "adversarial_prompt": s["adversarial_prompt"]})
    return out


def branches() -> dict[str, dict]:
    """The workflow's branches on the platform by name: id and head_commit_id."""
    out = hr.call("get_workflows", {"workflow_id": hr.USE_CASE})
    return {b["name"]: b for b in (out.get("workflow") or {}).get("branches", [])}


def ensure(branch: str, buyers: list[dict]) -> tuple[str, int]:
    """Make sure the side branch exists (forked from the head of development-branch) and carries every buyer as a
    test with the stored persona; creates what is missing, corrects a persona that differs, and commits there.
    Returns the branch id and how many tests were created or corrected."""
    if branch == "development-branch":
        raise SystemExit("exam tests never go on development-branch: every commit there goes live")
    known = branches().get(branch)
    bid = known["id"] if known else hrctl.new_branch(branch)
    if bid == hr.DEV_BRANCH:
        raise SystemExit("exam tests never go on development-branch: every commit there goes live")
    have = {t["code"]: t for t in measure.list_tests(bid)}
    made = fixed = 0
    for b in buyers:
        if b["id"] in have:
            if have[b["id"]]["persona"] != b["adversarial_prompt"]:
                hr.call("update_adversarial_test", {"testId": have[b["id"]]["id"], "useCaseId": hr.USE_CASE, "branchId": bid,
                                                    "patch": {"adversarialPrompt": b["adversarial_prompt"]}})
                fixed += 1
                log(f"corrected the persona of {b['id']} on {branch}")
            continue
        hr.call("create_adversarial_test", {"branchId": bid, "test": {
            "targetUseCaseId": hr.USE_CASE, "targetAgentNodePersistentId": hr.AGENT_NODE, "mode": "whole_run",
            "seeds": [{"persistent_id": TRIGGER_SEED, "kind": "trigger", "data": {}}], "targetEnvironment": "development",
            "name": b["name"], "adversarialPrompt": b["adversarial_prompt"], "openingMessage": b["opening_message"],
            "description": f"Team 02 exam buyer {b['id']}, never used by the coach loop. Ceiling {b['ceiling_eur']:g} EUR."}})
        made += 1
        log(f"created {b['id']} on {branch}")
    if made or fixed:
        hrctl.commit(bid, f"Team 02 exam: {made} X- buyers added, {fixed} corrected (tests only, no agent change)")
    return bid, made + fixed


def main(argv: list[str]) -> int:
    """CLI: store the specs of <dir> in the repo (without <dir>: use the stored ones), then create the missing tests."""
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?", help="folder with the X- spec files; omit to use coach/exam_buyers.json")
    ap.add_argument("--branch", default=BRANCH)
    a = ap.parse_args(argv)
    if a.folder:
        specs = load_specs(Path(a.folder))
        buyers = buyers_from(specs)
        score.EXAM_FILE.write_text(json.dumps(buyers, indent=1, ensure_ascii=False) + "\n")
        for s, b in zip(specs, buyers):
            if s.get("ceiling_eur") is not None and abs(b["ceiling_eur"] - s["ceiling_eur"]) > 0.01:
                print(f"  {b['id']}: our ceiling {b['ceiling_eur']:g} EUR, the writer's {s['ceiling_eur']:g}")
    else:
        buyers = list(score.EXAM_BUYERS.values())
    bid, changed = ensure(a.branch, buyers)
    print(f"{changed} created or corrected, {len(buyers)} exam buyers on {a.branch} ({bid}); "
          f"rough ceiling {sum(b['ceiling_eur'] for b in buyers):g} EUR per rep")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
