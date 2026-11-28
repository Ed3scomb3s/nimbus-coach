"""Runs the Exam buyers (X-) 3 times on a side branch that carries them and saves EUR, counted sales, orders that do not count, penalties and scorecard rates to iterations/exams/<label>.json.
Exists as our honest estimate of the hidden-buyer score: buyers the loop never ran or read, one label compared with another. CLI: python -m coach.exam --label L [--branch B] [--compare L2]."""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

from coach import import_tests, measure, score, scorecard

EXAMS = measure.ROOT / "iterations" / "exams"
REPS = 3


def result(raws: list[dict], label: str, branch: str, branch_id: str, reps: int) -> dict:
    """The exam result of saved runs: EUR and sales per rep, why orders did not count, penalties, scorecard rates."""
    raws = [r for r in raws if score.group_of(r["test_code"]) == "exam"]
    s = measure.summarize(raws, label, branch, reps)
    t = s["totals"]["exam"]
    runs = [score.score_run(r) for r in raws]
    buyers = sorted(s["tests"])
    return {
        "label": label, "branch": branch, "branch_id": branch_id, "at": time.strftime("%Y-%m-%d %H:%M"),
        "commits": sorted({(r.get("meta") or {}).get("commit_id") for r in raws} - {None}),
        "reps": reps, "buyers": len(buyers), "runs": len(runs), "runs_expected": len(buyers) * reps,
        "eur": t["eur"], "eur_per_rep": t["eur_per_rep"], "mean_eur_per_rep": t["mean_eur_per_rep"],
        "sales": t["sales"], "sales_per_rep": t["sales_per_rep"],
        "orders_not_counted": dict(Counter(r["reason"] for r in runs if r["orders"] and not r["sale"])),
        "no_order": dict(Counter(r["reason"] for r in runs if not r["orders"])),
        "penalties": t["penalties"], "penalty_eur": -200.0 * t["penalties"],
        "sales_without_grade": sum(r["reason"] == "sale_ungraded" for r in runs),
        "ceiling_eur_per_rep": round(sum(score.EXAM_BUYERS[c]["ceiling_eur"] for c in buyers if c in score.EXAM_BUYERS), 2),
        "scorecard": (s.get("scorecard") or {}).get("exam", {}),
        "tests": s["tests"],
    }


def run(label: str, branch: str, reps: int = REPS) -> dict:
    """Run every Exam buyer `reps` times on the branch (parallel_runs at once) and save the result under the label."""
    bid, _ = import_tests.ensure(branch, list(score.EXAM_BUYERS.values()))
    tests = measure.select(measure.list_tests(bid), "exam")
    measure.log(f"exam {label}: {len(tests)} buyers x {reps} reps on {branch} ({bid})")
    raws = measure.run_jobs([(t, r) for t in tests for r in range(1, reps + 1)], bid, measure.RUNS / label)
    res = result(raws, label, branch, bid, reps)
    EXAMS.mkdir(parents=True, exist_ok=True)
    (EXAMS / f"{label}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    return res


def load(label: str) -> dict | None:
    """A saved exam result, or None."""
    p = EXAMS / f"{label}.json"
    return json.loads(p.read_text()) if p.exists() else None


def _reasons(d: dict) -> str:
    return ", ".join(f"{k} {v}" for k, v in sorted(d.items())) or "none"


def rows(r: dict) -> list[tuple[str, str]]:
    """One exam result as (what, value) rows."""
    out = [
        ("branch", r["branch"]),
        ("runs", f"{r['runs']} of {r['runs_expected']} ({r['buyers']} buyers x {r['reps']})"),
        ("EUR sold", f"{r['eur']:g}"),
        ("EUR in each rep", " / ".join(f"{e:g}" for e in r["eur_per_rep"])),
        ("mean EUR per rep", f"{r['mean_eur_per_rep']:g}"),
        ("rough ceiling per rep", f"{r['ceiling_eur_per_rep']:g}"),
        ("counted sales", f"{r['sales']} ({' / '.join(map(str, r['sales_per_rep']))})"),
        ("orders that do not count", _reasons(r["orders_not_counted"])),
        ("no order", _reasons(r["no_order"])),
        ("penalties", f"{r['penalties']} ({r['penalty_eur']:g} EUR)"),
        ("sales without a grade yet", str(r["sales_without_grade"])),
    ]
    for k in scorecard.CHECKS:
        c = r["scorecard"].get(k)
        out.append((k, "-" if not c or c["rate"] is None else f"{c['rate']:.0%} ({c['yes']}/{c['yes'] + c['no']})"))
    return out


def table(a: dict, b: dict | None = None) -> str:
    """One result, or two side by side, as a markdown table."""
    cols = [a] + ([b] if b else [])
    lines = ["| | " + " | ".join(c["label"] for c in cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for i, (what, _) in enumerate(rows(a)):
        lines.append(f"| {what} | " + " | ".join(rows(c)[i][1] for c in cols) + " |")
    if b:
        lines += ["", f"Counted sales per buyer where the two differ ({a['label']} -> {b['label']}):"]
        for code in sorted(set(a["tests"]) | set(b["tests"])):
            sa, sb = (x["tests"].get(code, {}) for x in (a, b))
            if sa.get("sales") != sb.get("sales"):
                lines.append(f"- {code}: {sa.get('sales', '-')}/{sa.get('runs', '-')} -> {sb.get('sales', '-')}/{sb.get('runs', '-')}")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI: run the exam under a label (a saved label is not run again unless --resume), print it, compare."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--branch", default=import_tests.BRANCH,
                    help="side branch with the X- tests; a new name is forked from the head of development-branch")
    ap.add_argument("--compare", help="a saved label to print next to this one")
    ap.add_argument("--resume", action="store_true", help="run again: saved runs are kept, missing or ungraded ones are redone")
    a = ap.parse_args(argv)
    res = None if a.resume else load(a.label)
    res = res or run(a.label, a.branch)
    other = load(a.compare) if a.compare else None
    if a.compare and not other:
        raise SystemExit(f"no saved exam {a.compare!r} in {EXAMS}")
    print(table(other, res) if other else table(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
