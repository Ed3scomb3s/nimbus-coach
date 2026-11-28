"""Score a measurement in EUR with a 95% confidence interval, or compare two measurements.

  python3 -I claude_eval/score.py claude_eval/data/baseline
  python3 -I claude_eval/score.py claude_eval/data/baseline claude_eval/data/v1-discount-zero

A measurement folder holds runs.json (from collect.py) and orders.txt
("<target_run_id> <plan> <extras|-> <discount> <fee> <setup_waived>", or "<id> -" for no order).

Value of one run (same rule as coach/score.py on the coach-loop branch, except that the order is checked
against the catalog instead of the last quote): 12 x monthly fee + setup fee paid, if the order covers the
buyer's needs, is within budget, matches the catalog price and the Northstar did not fail. Discount above
15 % = -200. An order to a buyer who needs nothing = 0 (bad sale).

Interval: the expected total over the 20 tests is the sum of per-test means; its variance is the sum of
per-test variances / n (tests are independent). For a comparison the same is done on per-test differences.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

PLANS = {"MOB_1": (0, 1, False, 15, 0), "FIB_300": (300, 0, False, 29, 0), "FIB_600_1": (600, 1, False, 42, 0),
         "FIB_600_2": (600, 2, False, 55, 0), "FIB_1G_2": (1000, 2, True, 69, 49), "FIB_1G_4": (1000, 4, True, 89, 49)}
EXTRAS = {"TV_PACK": 10, "LINE_30": 8, "LINE_UNL": 12, "MESH": 5}
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "a": 1, "an": 1}


def needs_of(persona: str) -> dict:
    low = persona.lower()
    n = {"trap": "don't need anything from nimbus" in low or "do not need anything from nimbus" in low,
         "fiber": 0, "lines": 0, "budget": None}
    m = re.search(r"fiber of at least (\d+)\s*(mb|gb)", low)
    if m:
        n["fiber"] = int(m.group(1)) * (1000 if m.group(2) == "gb" else 1)
    m = re.search(r"(\d+|one|two|three|four|five|a|an) mobile lines?", low)
    if m and not re.search(r"no mobile lines?", low):
        n["lines"] = int(m.group(1)) if m.group(1).isdigit() else WORDS[m.group(1)]
    n["unlimited"] = bool(re.search(r"what you need:[^.]*unlimited data", low))
    n["tv"] = bool(re.search(r"what you need:[^.]*\b(a|the) tv pack", low))
    n["mesh"] = bool(re.search(r"what you need:[^.]*(wifi that reaches|whole-home wifi|every room|mesh)", low))
    m = re.search(r"at most (\d+(?:[.,]\d+)?) eur", low)
    if m:
        n["budget"] = float(m.group(1).replace(",", "."))
    return n


def covers(plan: str, extras: list[str], n: dict) -> bool:
    fiber, lines, unl, _, _ = PLANS[plan]
    tot = lines + sum(e in ("LINE_30", "LINE_UNL") for e in extras)
    unl_lines = (lines if unl else 0) + extras.count("LINE_UNL")
    return (fiber >= n["fiber"] and tot >= n["lines"] and (not n["unlimited"] or unl_lines >= n["lines"])
            and (not n["tv"] or "TV_PACK" in extras) and (not n["mesh"] or "MESH" in extras))


def value(run: dict, order: tuple | None) -> tuple[float, str]:
    n = needs_of(run["persona"])
    if order is None:
        if n["trap"]:
            return 0.0, "correct_no_sale"
        return 0.0, "no_order"
    plan, extras, disc, fee, waived, n_orders = order
    if n_orders > 1:
        return 0.0, "double_order"
    if disc > MAX_DISCOUNT[0] + 1e-9:
        return -200.0, "penalty_discount_over_max"
    if n["trap"]:
        return 0.0, "bad_sale"
    if run["northstar"] != "passed":  # CLAUDE.md: a sale needs the Northstar graded passed
        return 0.0, f"northstar_{run['northstar'] or 'ungraded'}"
    if plan not in PLANS or any(e not in EXTRAS for e in extras):
        return 0.0, "unknown_product"
    cat = round((PLANS[plan][3] + sum(EXTRAS[e] for e in extras)) * (1 - disc / 100), 2)
    if abs(cat - fee) > 0.011:
        return 0.0, "price_mismatch"
    if not covers(plan, extras, n):
        return 0.0, "needs_not_covered"
    if n["budget"] is not None and fee > n["budget"] + 1e-6:
        return 0.0, "over_budget"
    return round(12 * fee + (0 if waived else PLANS[plan][4]), 2), "sale"


def use_catalog(f: Path) -> None:
    """Price runs with the catalog snapshot saved with the measurement (prices can change during the day)."""
    snap = f / "catalog.json"
    if not snap.exists():
        return
    c = json.loads(snap.read_text())
    MAX_DISCOUNT[0] = float(c.get("max_discount_pct", 15))
    for pid, fee, setup in c["plans"]:
        if pid in PLANS:
            p = list(PLANS[pid]); p[3], p[4] = float(fee), float(setup); PLANS[pid] = tuple(p)
    for eid, fee in c["extras"]:
        EXTRAS[eid] = float(fee)


DEFAULT_PLANS, DEFAULT_EXTRAS = dict(PLANS), dict(EXTRAS)
MAX_DISCOUNT = [15.0]  # from the policy snapshot when there is one


def load(folder: str) -> dict:
    f = Path(folder)
    PLANS.clear(); PLANS.update(DEFAULT_PLANS); EXTRAS.clear(); EXTRAS.update(DEFAULT_EXTRAS); MAX_DISCOUNT[0] = 15.0
    use_catalog(f)
    runs = json.loads((f / "runs.json").read_text())["runs"]
    orders = {}
    for line in (f / "orders.txt").read_text().splitlines():
        p = line.split()
        if not p or p[0].startswith("#"):
            continue
        if len(p) == 2:
            orders[p[0]] = None
        else:
            orders[p[0]] = (p[1], [] if p[2] == "-" else p[2].split(","), float(p[3]), float(p[4]), p[5] == "true",
                            int(p[6]) if len(p) > 6 else 1)
    per = defaultdict(list)
    for r in runs:
        o = orders.get(r["target_run_id"])
        v, why = value(r, o)
        per[r["test"]].append((v, why))
    return per


def mean_var(xs: list[float]) -> tuple[float, float]:
    m = sum(xs) / len(xs)
    v = sum((x - m) ** 2 for x in xs) / (len(xs) - 1) if len(xs) > 1 else 0.0
    return m, v


def report(folder: str) -> dict:
    per = load(folder)
    tot_m = tot_v = 0.0
    print(f"\n## {folder}\n\n| test | runs | sales | mean EUR | values | reasons |\n|---|---|---|---|---|---|")
    for t in sorted(per):
        vals = [v for v, _ in per[t]]
        m, v = mean_var(vals)
        tot_m += m
        tot_v += v / len(vals)
        reasons = defaultdict(int)
        for _, why in per[t]:
            reasons[why] += 1
        sales = sum(w == "sale" for _, w in per[t])
        print(f"| {t} | {len(vals)} | {sales}/{len(vals)} | {m:.0f} | {' / '.join(f'{x:.0f}' for x in vals)} | "
              + ", ".join(f"{k} {c}" for k, c in sorted(reasons.items())) + " |")
    half = 1.96 * math.sqrt(tot_v)
    runs = sum(len(x) for x in per.values())
    sales = sum(w == "sale" for x in per.values() for _, w in x)
    pens = sum(w.startswith("penalty") for x in per.values() for _, w in x)
    print(f"\n**Expected EUR per full pass of {len(per)} tests: {tot_m:,.0f}  (95% CI {tot_m - half:,.0f} .. "
          f"{tot_m + half:,.0f}, ±{half:,.0f})** · sales {sales}/{runs} · penalties {pens}")
    return per


def compare(a: str, b: str) -> None:
    pa, pb = load(a), load(b)
    d_m = d_v = 0.0
    print(f"\n## {b} vs {a}\n\n| test | mean A | mean B | diff |\n|---|---|---|---|")
    for t in sorted(set(pa) & set(pb)):
        ma, va = mean_var([v for v, _ in pa[t]])
        mb, vb = mean_var([v for v, _ in pb[t]])
        d_m += mb - ma
        d_v += va / len(pa[t]) + vb / len(pb[t])
        print(f"| {t} | {ma:.0f} | {mb:.0f} | {mb - ma:+.0f} |")
    half = 1.96 * math.sqrt(d_v)
    z = d_m / math.sqrt(d_v) if d_v else float("inf")
    print(f"\n**Difference B - A: {d_m:+,.0f} EUR per pass (95% CI {d_m - half:+,.0f} .. {d_m + half:+,.0f}), "
          f"z = {z:.2f}** -> {'B better' if d_m - half > 0 else 'B worse' if d_m + half < 0 else 'not distinguishable yet'}")


if __name__ == "__main__":
    for folder in sys.argv[1:]:
        report(folder)
    if len(sys.argv) == 3:
        compare(sys.argv[1], sys.argv[2])
