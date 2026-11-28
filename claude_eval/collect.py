"""Turn saved `get_adversarial_test_runs` dumps into one runs file for a measurement.

Usage:
  python3 -I claude_eval/collect.py --label baseline --branch development-branch \
      --since 2026-11-28T10:28:00Z --user 01a22170-bdf2-706a-bec9-65abe62d2ed0 \
      --tests tests.json --out claude_eval/data/baseline/runs.json DUMP [DUMP ...]

tests.json is a saved `get_adversarial_tests` result (gives test code -> persona).
Only runs on --branch, created by --user, at or after --since are kept.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_json(path: str):
    data = json.loads(Path(path).read_text())
    # tool-result wrappers: [{"type":"text","text":"{...}"}]
    if isinstance(data, list) and data and isinstance(data[0], dict) and "text" in data[0]:
        data = json.loads(data[0]["text"])
    return data


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--branch", required=True)
    ap.add_argument("--since", required=True)
    ap.add_argument("--user", required=True)
    ap.add_argument("--tests", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("dumps", nargs="+")
    a = ap.parse_args()

    tests = {s["id"]: s for s in load_json(a.tests)["scenarios"]}
    runs = []
    for d in a.dumps:
        for r in load_json(d)["runs"]["runs"]:
            if r.get("branch_name") != a.branch or r.get("created_by") != a.user:
                continue
            if (r.get("created_at") or "") < a.since:
                continue
            t = tests.get(r["scenario_persistent_id"], {})
            grade = None
            for rem in r.get("audit_remarks") or []:
                if (rem.get("northstar_name") or "").startswith("Order only after"):
                    grade = rem.get("grade")
            runs.append({
                "test": (t.get("name") or "?").split(" ")[0],
                "persona": t.get("adversarial_prompt", ""),
                "scenario_run_id": r["id"],
                "target_run_id": r.get("target_run_id"),
                "commit_id": r.get("commit_id"),
                "status": r.get("status"),
                "target_run_status": r.get("target_run_status"),
                "result_state": r.get("result_state"),
                "northstar": grade,
                "created_at": r.get("created_at"),
            })
    runs.sort(key=lambda x: (x["test"], x["created_at"]))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({"label": a.label, "branch": a.branch, "runs": runs}, indent=1))
    done = sum(r["status"] == "completed" for r in runs)
    print(f"{len(runs)} runs ({done} completed) -> {a.out}")
    by = {}
    for r in runs:
        by.setdefault(r["test"], []).append(r["northstar"])
    for k in sorted(by):
        print(k, len(by[k]), by[k])


if __name__ == "__main__":
    main()
