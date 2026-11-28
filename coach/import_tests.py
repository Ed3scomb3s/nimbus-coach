"""Creates the Exam buyers (X- specs, JSON lists) as adversarial tests on side branch tests/exam and commits there.
Exists to estimate the hidden-buyer score with buyers the loop never sees; a merge deploys, so merging is left to a human. CLI: python -m coach.import_tests <dir>."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from coach import hr, hrctl, measure, score
from coach.measure import log

BRANCH = "tests/exam"
TRIGGER_SEED = "01a21e99-f93d-72f7-99fb-b71472fa6d4a"  # the workflow's trigger node, as in every existing test


def load_specs(folder: Path) -> list[dict]:
    """Every X- spec in the folder's JSON files, sorted by id."""
    specs = [s for f in sorted(folder.glob("*.json")) for s in json.loads(f.read_text())]
    bad = [s.get("id") for s in specs if not str(s.get("id", "")).startswith("X-") or not s.get("adversarial_prompt")]
    if bad:
        raise SystemExit(f"specs without an X- id or a persona: {bad}")
    return sorted(specs, key=lambda s: s["id"])


def spec_needs(s: dict) -> dict:
    """The spec's needs in the scorer's format."""
    n = s["needs"]
    return {"fiber": n.get("fiber_mb_min") or 0, "lines": n.get("lines") or 0, "unlimited": bool(n.get("unlimited_data")),
            "tv": bool(n.get("tv")), "mesh": bool(n.get("whole_home_wifi")), "trap": bool(n.get("needs_nothing")),
            "budget": s.get("budget_eur")}


def ceilings(specs: list[dict]) -> list[dict]:
    """Our ceiling (score.ceiling) next to the writer's, for the cross-check."""
    out = []
    for s in specs:
        eur, order = score.ceiling(spec_needs(s), bool(score.SETUP_REJECTED.search(s["adversarial_prompt"])))
        out.append({"id": s["id"], "ceiling_eur": eur, "order": order, "writer_ceiling_eur": s.get("ceiling_eur")})
    return out


def main(argv: list[str]) -> int:
    """CLI: create missing X- tests on tests/exam, commit, print the ceilings and where they differ from the writers'."""
    folder = Path(argv[0]) if argv else Path("/home/etienne/Documents/HappyRobot Hackathon/exam")
    specs = load_specs(folder)
    try:
        bid = measure.resolve_branch(BRANCH)
    except SystemExit:
        bid = hrctl.new_branch(BRANCH)
    have = {t["code"] for t in measure.list_tests(bid)}
    made = 0
    for s in specs:
        if s["id"] in have:
            continue
        cap = next(c for c in ceilings([s]))
        hr.call("create_adversarial_test", {"branchId": bid, "test": {
            "targetUseCaseId": hr.USE_CASE, "targetAgentNodePersistentId": hr.AGENT_NODE, "mode": "whole_run",
            "seeds": [{"persistent_id": TRIGGER_SEED, "kind": "trigger", "data": {}}], "targetEnvironment": "development",
            "name": s.get("name") or s["id"], "adversarialPrompt": s["adversarial_prompt"],
            "openingMessage": s.get("opening_message") or "Hello?",
            "description": f"Team 02 exam buyer {s['id']}, never used by the coach loop. Ceiling {cap['ceiling_eur']:g} EUR."}})
        made += 1
        log(f"created {s['id']}")
    if made:
        hrctl.commit(bid, f"Team 02 exam: add {made} X- buyers (tests only, no agent change)")
    rows = ceilings(specs)
    (Path(__file__).resolve().parent.parent / "iterations" / "exam_ceilings.json").write_text(json.dumps(rows, indent=1) + "\n")
    diff = [r for r in rows if r["writer_ceiling_eur"] is not None and abs(r["ceiling_eur"] - r["writer_ceiling_eur"]) > 0.01]
    print(f"{made} created, {len(specs)} specs on {BRANCH} ({bid}); total ceiling {sum(r['ceiling_eur'] for r in rows):g} EUR")
    for r in diff:
        print(f"  {r['id']}: ours {r['ceiling_eur']:g} vs writer {r['writer_ceiling_eur']:g} ({r['order']})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
