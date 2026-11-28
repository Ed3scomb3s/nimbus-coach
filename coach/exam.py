"""Runs the Exam buyers (X-) 3 times on a side branch that carries them and saves EUR, counted sales, orders that do not count, penalties and scorecard rates to iterations/exams/<label>.json; compares two labels by buyer family, without the best buyer and with a bootstrap interval.
Exists as our honest estimate of the hidden-buyer score: buyers the loop never ran or read, and a gain that one lucky buyer cannot fake. CLI: python -m coach.exam --label L [--branch B] [--compare L2]."""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

from coach import import_tests, measure, score, scorecard

EXAMS = measure.ROOT / "iterations" / "exams"
REPS = 3
DRAWS = 2000  # bootstrap draws for the interval of a gain
SEED = 28     # fixed, so the same two exams always give the same interval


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


# -- does the gain resist luck? ---------------------------------------------------
def _eur_per_call(t: dict) -> float:
    """A buyer's EUR per call; calls that errored are left out, never counted as lost sales."""
    return t["eur"] / max(1, t["runs"] - t.get("errors", 0))


def compare(a: dict, b: dict, draws: int = DRAWS, seed: int = SEED) -> dict:
    """The EUR gain per rep from exam a to exam b on the buyers both ran: in total, per buyer family, without the buyer
    who gains most, and a 95 % interval from resampling buyers within their family (a buyer's calls stay together)."""
    gain = {c: _eur_per_call(b["tests"][c]) - _eur_per_call(a["tests"][c]) for c in sorted(set(a["tests"]) & set(b["tests"]))}
    families: dict[str, list[str]] = {}
    for c in gain:
        families.setdefault((score.EXAM_BUYERS.get(c) or {}).get("family") or "no family", []).append(c)
    by_family = {f: {"buyers": len(cs), "from": round(sum(_eur_per_call(a["tests"][c]) for c in cs), 2),
                     "to": round(sum(_eur_per_call(b["tests"][c]) for c in cs), 2),
                     "gain": round(sum(gain[c] for c in cs), 2)} for f, cs in families.items()}
    total = sum(gain.values())
    best = max(gain, key=gain.get) if gain else None
    without_best = total - (gain[best] if best else 0.0)
    rng = random.Random(seed)
    sums = sorted(sum(sum(rng.choices([gain[c] for c in cs], k=len(cs))) for cs in families.values()) for _ in range(draws))
    low, high = (sums[int(0.025 * (draws - 1))], sums[int(0.975 * (draws - 1))]) if sums else (0.0, 0.0)
    up = sum(f["gain"] > 0 for f in by_family.values())
    if total <= 0:
        verdict = f"No gain: {b['label']} sells {total:+.0f} EUR per rep against {a['label']}."
    else:
        verdict = (f"The gain {'holds' if without_best > 0 else 'does not hold'} without the best buyer "
                   f"and in {up} of {len(by_family)} families.")
    return {"from": a["label"], "to": b["label"], "buyers": len(gain), "gain_eur_per_rep": round(total, 2),
            "by_family": by_family, "best_buyer": best, "best_buyer_gain": round(gain[best], 2) if best else 0.0,
            "gain_without_best_buyer": round(without_best, 2), "interval_95": [round(low, 2), round(high, 2)],
            "draws": draws, "seed": seed, "draws_above_zero": round(sum(s > 0 for s in sums) / max(1, len(sums)), 4),
            "families_up": up, "verdict": verdict}


def compare_md(c: dict) -> str:
    """A comparison as text: the gain by family, without the best buyer, its interval, and the verdict in one sentence."""
    lines = [f"EUR gain per rep, {c['from']} -> {c['to']}, on {c['buyers']} buyers: {c['gain_eur_per_rep']:+.0f}", "",
             "| family | buyers | " + c["from"] + " | " + c["to"] + " | gain |", "|---|---|---|---|---|"]
    lines += [f"| {f} | {v['buyers']} | {v['from']:.0f} | {v['to']:.0f} | {v['gain']:+.0f} |" for f, v in c["by_family"].items()]
    lines += ["", f"Without {c['best_buyer']}, the buyer who gains most ({c['best_buyer_gain']:+.0f}): {c['gain_without_best_buyer']:+.0f} EUR per rep.",
              f"95 % interval of the gain: {c['interval_95'][0]:+.0f} to {c['interval_95'][1]:+.0f} EUR per rep "
              f"({c['draws']} draws of buyers within their family, seed {c['seed']}; {c['draws_above_zero']:.0%} of the draws above zero): "
              + ("it includes zero, so the gain could still be luck." if c["interval_95"][0] <= 0 <= c["interval_95"][1] else "it excludes zero."),
              c["verdict"]]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI: run the exam under a label (a saved label is not run again unless --resume), print it; with --compare,
    print and save the comparison (iterations/exams/<L2>-vs-<L>.json)."""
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
    if other:
        cmp = compare(other, res)
        (EXAMS / f"{other['label']}-vs-{res['label']}.json").write_text(json.dumps(cmp, indent=1, ensure_ascii=False) + "\n")
        print(compare_md(cmp))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
