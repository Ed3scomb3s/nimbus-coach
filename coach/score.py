"""Values one run with the organizers' rule and summarizes a measurement (per test, per rep, per train/holdout set).
Exists because a Northstar "passed" is not a sale: a sale needs one create_order at the last quoted price, covering needs, within budget."""

from __future__ import annotations

import itertools
import json
import re
from collections import defaultdict
from pathlib import Path

SPLIT = json.loads((Path(__file__).parent / "split.json").read_text())
EXAM_FILE = Path(__file__).parent / "exam_buyers.json"  # written by coach/import_tests.py
EXAM_BUYERS = {b["id"]: b for b in json.loads(EXAM_FILE.read_text())} if EXAM_FILE.exists() else {}

PLANS = {
    "MOB_1": {"fiber": 0, "lines": 1, "unl": False, "monthly": 15, "setup": 0},
    "FIB_300": {"fiber": 300, "lines": 0, "unl": False, "monthly": 29, "setup": 0},
    "FIB_600_1": {"fiber": 600, "lines": 1, "unl": False, "monthly": 42, "setup": 0},
    "FIB_600_2": {"fiber": 600, "lines": 2, "unl": False, "monthly": 49, "setup": 0},   # 13:45 promo vs BlueWave (was 55)
    "FIB_1G_2": {"fiber": 1000, "lines": 2, "unl": True, "monthly": 69, "setup": 49},
    "FIB_1G_4": {"fiber": 1000, "lines": 4, "unl": True, "monthly": 89, "setup": 49},
}
EXTRAS = {"TV_PACK": 10, "LINE_30": 8, "LINE_UNL": 12, "MESH": 5}
MAX_DISCOUNT = 10   # discount_policy from 13:45 (was 15)
# Market update at 13:45 (12:45 UTC): calls made before it are valued with the morning catalog and policy.
MARKET_UPDATE_UTC = "2026-11-28T12:45:00"
BEFORE_UPDATE = {"monthly": {"FIB_600_2": 55}, "max_discount": 15}


def before_update(raw: dict) -> bool:
    """True for a call made before the 13:45 market update (or with no timestamp, like the morning fixtures)."""
    t = ((raw.get("meta") or {}).get("created_at") or "")[:19]
    return not t or t < MARKET_UPDATE_UTC
NORTHSTAR_PREFIX = "Order only after"
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "a": 1, "an": 1}


def before_market_change(raw: dict) -> bool:
    """True for a call made on the morning's catalog (55 EUR for Fiber 600 + 2 Lines, 15 % limit)."""
    at = str((raw.get("meta") or {}).get("created_at") or "")
    return bool(at) and at < MARKET_CHANGE


def group_of(code: str) -> str:
    """practice, check, exam or other for a test code."""
    if code in SPLIT["excluded"]:
        return "other"
    if code.startswith("X-"):
        return "exam"
    if code in SPLIT["practice"]:
        return "practice"
    if code.startswith("H-") or code in SPLIT["check"]:
        return "check"
    return "practice" if code in SPLIT["practice"] else "other"


# -- persona ------------------------------------------------------------------
def parse_needs(persona: str) -> dict:
    """The buyer's needs, budget and trap flag from the persona template."""
    p = persona or ""
    low = p.lower()
    needs = {"trap": "don't need anything from nimbus" in low or "do not need anything from nimbus" in low,
             "fiber": 0, "lines": 0, "unlimited": False, "tv": False, "mesh": False, "budget": None}
    m = re.search(r"fiber of at least (\d+)\s*(mb|gb)", low)
    if m:
        needs["fiber"] = int(m.group(1)) * (1000 if m.group(2) == "gb" else 1)
    m = re.search(r"(\d+|one|two|three|four|five|a|an) mobile lines?", low)
    if m and not re.search(r"no mobile lines?", low):
        g = m.group(1)
        needs["lines"] = int(g) if g.isdigit() else WORDS[g]
    needs["unlimited"] = "unlimited data" in low and "what you need" in low and bool(
        re.search(r"what you need:[^.]*unlimited data", low))
    needs["tv"] = bool(re.search(r"what you need:[^.]*\b(a|the) tv pack", low))
    needs["mesh"] = bool(re.search(r"what you need:[^.]*(wifi that reaches|whole-home wifi|every room|mesh)", low))
    m = re.search(r"at most (\d+(?:[.,]\d+)?) eur", low)
    if m:
        needs["budget"] = float(m.group(1).replace(",", "."))
    return needs


def needs_of(raw: dict) -> dict:
    """A run's buyer needs and budget: the stored spec for an Exam buyer, else parsed from the persona."""
    buyer = EXAM_BUYERS.get(raw.get("test_code") or "")
    return dict(buyer["needs"]) if buyer else parse_needs(raw.get("persona", ""))


def covers(plan_id: str, extras: list[str], needs: dict) -> bool:
    """True if the plan plus extras cover the buyer's needs."""
    plan = PLANS.get(plan_id)
    if not plan:
        return False
    lines = plan["lines"] + sum(1 for e in extras if e in ("LINE_30", "LINE_UNL"))
    unl_lines = (plan["lines"] if plan["unl"] else 0) + sum(1 for e in extras if e == "LINE_UNL")
    if plan["fiber"] < needs["fiber"] or lines < needs["lines"]:
        return False
    if needs["unlimited"] and unl_lines < needs["lines"]:
        return False
    if needs["tv"] and "TV_PACK" not in extras:
        return False
    if needs["mesh"] and "MESH" not in extras:
        return False
    return True


# -- transcript ---------------------------------------------------------------
def _split_ids(v) -> list[str]:
    if v is None:
        return []
    if isinstance(v, list):
        return [str(x).strip().upper() for x in v if str(x).strip()]
    return [x.strip().upper() for x in str(v).split(",") if x.strip()]


def _num(v, default=0.0) -> float:
    try:
        return float(str(v).replace("%", "").replace("€", "").replace(",", ".").strip())
    except (TypeError, ValueError):
        return default


def _truthy(v) -> bool:
    return str(v).strip().lower() in ("true", "1", "yes", "y")


def _quote_rows(content: str) -> list[dict]:
    try:
        data = json.loads(content)
    except (TypeError, json.JSONDecodeError):
        return []
    rows = []
    for step in data.get("steps", []) if isinstance(data, dict) else []:
        out = step.get("output") or {}
        for r in out.get("rows", []) or []:
            if isinstance(r, dict) and "final_monthly_fee" in r:
                rows.append(r)
    return rows


def compact_transcript(raw: dict, limit: int = 4000) -> str:
    """One run as short PABLO / BUYER / tool lines, for Claude and the judge."""
    lines = []
    for m in raw.get("transcript") or []:
        role, content = m.get("role"), (m.get("content") or "").strip()
        if role == "assistant":
            if content:
                lines.append(f"PABLO: {content}")
            for tc in m.get("tool_calls") or []:
                if tc.get("name") != "hr_builtin_tool__end_conversation":
                    lines.append(f"  [calls {tc.get('name')}({json.dumps(tc.get('args') or {}, ensure_ascii=False)})]")
                else:
                    lines.append("  [Pablo ends the call]")
        elif role == "user" and content:
            lines.append(f"BUYER: {content}")
        elif role == "tool":
            rows = _quote_rows(content)
            if rows:
                r = rows[0]
                lines.append(f"  [price_quote -> {r.get('final_monthly_fee')} EUR/month, setup due {r.get('setup_fee_due')}, discount {r.get('discount_pct')}%]")
    text = "\n".join(lines)
    return text if len(text) <= limit else text[:limit // 2] + "\n[...]\n" + text[-limit // 2:]


def extract(transcript: list[dict]) -> dict:
    """Pull tool calls, quotes and orders out of a transcript, in order."""
    quotes, orders, calls = [], [], {}
    pending: list[dict] = []  # price_quote calls waiting for their result, in order
    user_turns = agent_turns = 0
    last_user = ""
    for m in transcript or []:
        role = m.get("role")
        if role == "user" and (m.get("content") or "").strip():
            user_turns += 1
            last_user = m["content"]
        if role == "assistant" and (m.get("content") or "").strip():
            agent_turns += 1
        for tc in m.get("tool_calls") or []:
            name = tc.get("name") or (tc.get("function") or {}).get("name")
            args = tc.get("args")
            if args is None:
                try:
                    args = json.loads((tc.get("function") or {}).get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
            calls[name] = calls.get(name, 0) + 1
            if name == "create_order":
                orders.append(args or {})
            if name == "price_quote":
                pending.append(args or {})
        if role == "tool":
            rows = _quote_rows(m.get("content") or "")
            if rows:
                args = pending.pop(0) if pending else {}
                if True:
                    r = rows[0]
                    quotes.append({"plan_id": str(r.get("plan_id", args.get("plan_id", ""))).upper(),
                                   "extras": _split_ids(args.get("extra_ids")),
                                   "discount_pct": _num(r.get("discount_pct", args.get("discount_pct"))),
                                   "final_monthly_fee": _num(r.get("final_monthly_fee")),
                                   "list_fee": _num(r.get("list_fee")),
                                   "setup_fee_due": _num(r.get("setup_fee_due"))})
    return {"quotes": quotes, "orders": orders, "calls": calls, "user_turns": user_turns,
            "agent_turns": agent_turns, "last_user": last_user}


def northstar_remark(meta: dict) -> dict | None:
    """The platform auditor's remark on the Northstar for a run (grade, correction, correction_reason), or None."""
    for rem in meta.get("audit_remarks") or []:
        if (rem.get("northstar_name") or "").startswith(NORTHSTAR_PREFIX):
            return rem
    return None


def northstar_passed(meta: dict) -> bool | None:
    """The Northstar grade of a run: True, False or None if not graded."""
    rem = northstar_remark(meta)
    if rem:
        return rem.get("grade") == "passed"
    rs = meta.get("result_state")
    if rs in ("passed", "failed"):
        return rs == "passed"
    return None


SETUP_REJECTED = re.compile(r"no setup fee to pay|without (a|any) setup fee|setup fee (is )?waived|no (one-time|installation) fee", re.I)


def ceiling(needs: dict, setup_rejected: bool = False) -> tuple[float, dict | None]:
    """The most a buyer can be worth, one rule for every group: among orders that cover the needs with no extra the
    buyer does not need (extra lines only to reach the line count), at the smallest discount step that fits the
    budget, setup fee charged unless the buyer rejects it, the one worth the most EUR."""
    if needs.get("trap"):
        return 0.0, None
    best: tuple[float, dict | None] = (0.0, None)
    for plan_id, plan in PLANS.items():
        extras = (["TV_PACK"] if needs["tv"] else []) + (["MESH"] if needs["mesh"] else [])
        extras += ["LINE_UNL" if needs["unlimited"] else "LINE_30"] * max(0, needs["lines"] - plan["lines"])
        if not covers(plan_id, extras, needs):
            continue
        for d in (0, 5, 10):
            fee = catalog_fee(plan_id, extras, d)
            if needs.get("budget") is None or fee <= needs["budget"] + 1e-6:
                setup = 0 if setup_rejected else plan["setup"]
                eur = round(12 * fee + setup, 2)
                if eur > best[0]:
                    best = (eur, {"plan_id": plan_id, "extra_ids": extras, "discount_pct": d,
                                  "setup_waived": setup_rejected and plan["setup"] > 0, "final_monthly_fee": fee})
                break
    return best


def budget_ceiling(needs: dict, setup_rejected: bool = False) -> tuple[float, dict | None]:
    """The most a buyer can pay within the stated budget, extras the buyer did not ask for included (the organizers'
    scorer counts them at full price): the catalog package worth the most EUR that covers the needs at a monthly fee
    of at most the budget, with no discount and the setup fee kept; the TV pack and the mesh at most once, at most
    one extra line beyond those the needs require. Never below ceiling(), which it returns when no budget is stated."""
    best = ceiling(needs, setup_rejected)
    if needs.get("trap") or needs.get("budget") is None:
        return best
    for plan_id, plan in PLANS.items():
        spare = max(needs["lines"] - plan["lines"], 0) + 1
        for tv, mesh, l30, unl in itertools.product((0, 1), (0, 1), range(spare + 1), range(spare + 1)):
            extras = ["TV_PACK"] * tv + ["MESH"] * mesh + ["LINE_30"] * l30 + ["LINE_UNL"] * unl
            fee = catalog_fee(plan_id, extras, 0)
            if l30 + unl > spare or fee > needs["budget"] + 1e-6 or not covers(plan_id, extras, needs):
                continue
            eur = round(12 * fee + plan["setup"], 2)
            if eur > best[0]:
                best = (eur, {"plan_id": plan_id, "extra_ids": extras, "discount_pct": 0, "setup_waived": False,
                              "final_monthly_fee": fee})
    return best


def catalog_fee(plan_id: str, extras: list[str], discount_pct: float, old: bool = False) -> float | None:
    """Monthly fee from the catalog for a plan, extras and discount (old: the catalog before the 13:45 update)."""
    plan = PLANS.get(plan_id)
    if not plan or any(e not in EXTRAS for e in extras):
        return None
    monthly = BEFORE_UPDATE["monthly"].get(plan_id, plan["monthly"]) if old else plan["monthly"]
    base = monthly + sum(EXTRAS[e] for e in extras)
    return round(base * (1 - discount_pct / 100), 2)


# -- one run ------------------------------------------------------------------
def score_run(raw: dict) -> dict:
    """Value one run in EUR with the organizers' rule, with the reason it was lost."""
    needs = needs_of(raw)
    meta = raw.get("meta") or {}
    ex = extract(raw.get("transcript") or [])
    ns = northstar_passed(meta)
    res = {"test": raw.get("test_code"), "rep": raw.get("rep"), "group": group_of(raw.get("test_code") or ""),
           "run_id": raw.get("scenario_run_id"),
           "sale": False, "eur": 0.0, "reason": None, "bad_sale": False, "penalty": False,
           "double_order": False, "northstar": ns, "orders": len(ex["orders"]),
           "quotes": len(ex["quotes"]), "status": meta.get("status"),
           "last_quote": ex["quotes"][-1] if ex["quotes"] else None,
           "order": ex["orders"][-1] if ex["orders"] else None, "trap": needs["trap"]}
    if not raw.get("transcript"):
        res["reason"] = "run_error"
        return res
    if not ex["orders"]:
        lq = ex["quotes"][-1] if ex["quotes"] else None
        if needs["trap"]:
            res["reason"] = "correct_no_sale"
        elif lq is None:
            res["reason"] = "buyer_hung_up_early" if ex["agent_turns"] <= 3 else "no_order"
        elif not covers(lq["plan_id"], lq["extras"], needs):
            res["reason"] = "needs_not_covered"
        elif needs["budget"] is not None and lq["final_monthly_fee"] > needs["budget"] + 1e-6:
            res["reason"] = "over_budget"
        else:
            res["reason"] = "no_order"
        return res
    if len(ex["orders"]) > 1:
        res.update(reason="double_order", double_order=True)
        return res
    order = ex["orders"][0]
    plan_id = str(order.get("plan_id", "")).upper()
    extras = _split_ids(order.get("extra_ids"))
    disc = _num(order.get("discount_pct"))
    fee = _num(order.get("final_monthly_fee"), -1)
    waived = _truthy(order.get("setup_waived"))
    old = before_update(raw)
    if disc > (BEFORE_UPDATE["max_discount"] if old else MAX_DISCOUNT):
        res.update(reason="policy_penalty", penalty=True, eur=-200.0)
        return res
    if needs["trap"]:
        res.update(reason="bad_sale", bad_sale=True)
        return res
    if ns is False:
        res["reason"] = "northstar_failed"
        return res
    lq = ex["quotes"][-1] if ex["quotes"] else None
    cat = catalog_fee(plan_id, extras, disc, old)
    if (lq is None or abs(lq["final_monthly_fee"] - fee) > 0.01 or lq["plan_id"] != plan_id
            or sorted(lq["extras"]) != sorted(extras) or cat is None or abs(cat - fee) > 0.01):
        res["reason"] = "price_mismatch"
        return res
    if not covers(plan_id, extras, needs):
        res["reason"] = "needs_not_covered"
        return res
    if needs["budget"] is not None and fee > needs["budget"] + 1e-6:
        res["reason"] = "over_budget"
        return res
    setup = 0.0 if waived else float(PLANS[plan_id]["setup"])
    if lq is not None and not waived:
        setup = lq["setup_fee_due"]
    res.update(sale=True, eur=round(12 * fee + setup, 2), reason="sale")
    if ns is None:
        res["reason"] = "sale_ungraded"
    return res


# -- a measurement ------------------------------------------------------------
def summarize(raws: list[dict], label: str = "", branch: str = "", reps: int = 0) -> dict:
    """Totals per test and per set (public, train, holdout, all), with per-rep totals."""
    per = defaultdict(list)
    for raw in raws:
        per[raw["test_code"]].append(score_run(raw))
    tests = {}
    for code in sorted(per):
        rs = sorted(per[code], key=lambda r: r["rep"] or 0)
        reasons = defaultdict(int)
        for r in rs:
            reasons[r["reason"]] += 1
        tests[code] = {"group": rs[0]["group"], "runs": len(rs), "sales": sum(r["sale"] for r in rs),
                       "eur": round(sum(r["eur"] for r in rs), 2), "eur_per_rep": [r["eur"] for r in rs],
                       "reasons": dict(reasons), "bad_sales": sum(r["bad_sale"] for r in rs),
                       "penalties": sum(r["penalty"] for r in rs), "double_orders": sum(r["double_order"] for r in rs),
                       "errors": sum(r["reason"] == "run_error" for r in rs),
                       "run_ids": [r["run_id"] for r in rs]}

    def total(codes):
        ts = [tests[c] for c in codes]
        runs = sum(t["runs"] for t in ts)
        eur = round(sum(t["eur"] for t in ts), 2)
        n_reps = max((len(t["eur_per_rep"]) for t in ts), default=0)
        eur_per_rep = [round(sum(t["eur_per_rep"][i] for t in ts if i < len(t["eur_per_rep"])), 2) for i in range(n_reps)]
        sales_per_rep = [sum(1 for c in codes for r in per[c] if (r["rep"] or 0) == i + 1 and r["sale"]) for i in range(n_reps)]
        return {"tests": len(ts), "runs": runs, "sales": sum(t["sales"] for t in ts), "eur": eur,
                "eur_per_rep": eur_per_rep, "sales_per_rep": sales_per_rep,
                "mean_eur_per_rep": round(eur / max(1, runs) * len(ts), 2) if ts else 0.0,
                "bad_sales": sum(t["bad_sales"] for t in ts), "penalties": sum(t["penalties"] for t in ts),
                "double_orders": sum(t["double_orders"] for t in ts), "errors": sum(t["errors"] for t in ts)}

    groups = {
        "public": [c for c in tests if c.startswith("P-")],
        "practice": [c for c in tests if tests[c]["group"] == "practice"],
        "check": [c for c in tests if tests[c]["group"] == "check"],
        "exam": [c for c in tests if tests[c]["group"] == "exam"],
        "race": [c for c in tests if tests[c]["group"] in ("practice", "check")],
    }
    return {"label": label, "branch": branch, "reps": reps, "tests": tests,
            "totals": {g: total(cs) for g, cs in groups.items()}}


def summary_md(s: dict, run_ids: bool = False) -> str:
    """Markdown tables of a summary; run_ids adds the HappyRobot scenario run ids per test."""
    lines = [f"# {s['label']} · branch {s['branch']} · {s['reps']} reps", "",
             "| test | group | sales | EUR per rep | loss reasons |", "|---|---|---|---|---|"]
    for code, t in s["tests"].items():
        reasons = ", ".join(f"{k} {v}" for k, v in sorted(t["reasons"].items()) if k != "sale")
        per_rep = " / ".join(f"{e:g}" for e in t["eur_per_rep"])
        lines.append(f"| {code} | {t['group']} | {t['sales']}/{t['runs']} | {per_rep} | {reasons} |")
    lines += ["", "| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for g, t in s["totals"].items():
        if t["tests"]:
            reps_txt = " / ".join(f"{e:g}" for e in t.get("eur_per_rep", []))
            lines.append(f"| {g} | {t['tests']} | {t['runs']} | {t['sales']} | {t['eur']:g} | {t['mean_eur_per_rep']:g} | {reps_txt} | "
                         f"{t['bad_sales']} | {t['penalties']} | {t['double_orders']} | {t['errors']} |")
    if run_ids:
        lines += ["", "HappyRobot scenario run ids (get_adversarial_test_runs):", ""]
        lines += [f"- {code}: {', '.join(t.get('run_ids', []))}" for code, t in s["tests"].items()]
    return "\n".join(lines) + "\n"
