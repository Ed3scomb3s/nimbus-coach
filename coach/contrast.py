"""Extra inputs for the diagnosis, built from the live agent's saved Practice calls: the EUR left on the table per buyer, the platform auditor's words on orders that did not count, and pairs "counted sale next to lost call" of one buyer at the same package and price, cut to where Pablo's replies part.
Exists so the diagnosis goes after the EUR, not the commonest fault, reads why an order earned nothing, and sees which reply made the same buyer buy the same offer."""

from __future__ import annotations

import json
import re
from collections import Counter
from difflib import SequenceMatcher

from coach import measure, rule, score
from coach.measure import log

MAX_PAIRS = 4
SHOWN_EXCHANGES = 3   # the exchange where the replies part, and the two after it
SAME = 0.5            # word similarity at or above this: two replies of Pablo say the same thing
BUYER_SAME = 0.6      # stricter for the buyer: an extra question in one call makes the two turns differ
CALL_CHARS = 2400     # at most this much text per call of a pair
TABLE_ROWS = 15       # the money table stays under 20 lines
MAX_AUDITED = 6       # orders that did not count, shown with the auditor's words
AUDIT_CHARS = 300     # at most this much of the auditor's correction, and of its reason


def practice_calls(labels: list[str]) -> list[dict]:
    """Saved calls of the given measurements, Practice buyers only, without the calls that broke."""
    raws = [json.loads(p.read_text()) | {"label": label}
            for label in labels for p in sorted((measure.RUNS / label).glob("*_r*.json"))]
    return only_practice(raws)


def only_practice(raws: list[dict]) -> list[dict]:
    """The overfitting guard: nothing of a Check or Exam buyer passes, and a call that broke is not a lost sale."""
    return [r for r in raws if score.group_of(r.get("test_code") or "") == "practice" and not measure.failed(r)]


# -- one call as exchanges ------------------------------------------------------
def exchanges(raw: dict) -> list[list[dict]]:
    """A call as exchanges: the buyer's turn(s), then all Pablo does before the buyer speaks again. The first is Pablo's opening."""
    out: list[list[dict]] = [[]]
    for m in raw.get("transcript") or []:
        pablo_acted = any(x.get("role") != "user" for x in out[-1])
        if m.get("role") == "user" and (pablo_acted or len(out) == 1):
            out.append([])
        out[-1].append(m)
    return out


def _words(msgs: list[dict], role: str) -> list[str]:
    return re.findall(r"\w+", " ".join((m.get("content") or "") for m in msgs if m.get("role") == role).lower())


def _tools(msgs: list[dict]) -> list[str]:
    """What Pablo called in an exchange, with the offer for a quote or an order."""
    out = []
    for m in msgs:
        for tc in m.get("tool_calls") or []:
            a = tc.get("args") or {}
            extras = ",".join(sorted(score._split_ids(a.get("extra_ids"))))
            out.append(f"{tc.get('name')} {a.get('plan_id', '')} {extras} {a.get('discount_pct', '')}".strip())
    return out


def _same(a: list[str], b: list[str], floor: float = SAME) -> bool:
    return SequenceMatcher(None, a, b, autojunk=False).ratio() >= floor


def split_point(won: list[list[dict]], lost: list[list[dict]]) -> tuple[int, int | None]:
    """(first exchange where Pablo's replies differ: other tool calls or other words; the first exchange, up to that
    one, where the buyer's own turn differed, or None when the buyer said comparable things all the way)."""
    buyer_first = None
    n = min(len(won), len(lost))
    for i in range(n):
        if buyer_first is None and not _same(_words(won[i], "user"), _words(lost[i], "user"), BUYER_SAME):
            buyer_first = i
        if _tools(won[i]) != _tools(lost[i]) or not _same(_words(won[i], "assistant"), _words(lost[i], "assistant")):
            return i, buyer_first
    return n - 1, buyer_first


# -- pairs ------------------------------------------------------------------------
def _offer(s: dict) -> tuple | None:
    """Package and price of a call's last quote (for a counted sale: what was ordered)."""
    q = s.get("last_quote")
    return (q["plan_id"], tuple(sorted(q["extras"])), q["final_monthly_fee"], q["setup_fee_due"]) if q else None


def pairs(raws: list[dict], limit: int = MAX_PAIRS) -> list[dict]:
    """One pair per Practice buyer the agent both sold to and lost at the same package and price: of all its
    won x lost calls, the two that stay alike the longest (buyer saying comparable things first). Most EUR at stake first."""
    by_buyer: dict[str, list[tuple[dict, dict]]] = {}
    for raw in only_practice(raws):
        by_buyer.setdefault(raw["test_code"], []).append((raw, score.score_run(raw)))
    out = []
    for code, calls in by_buyer.items():
        best = None
        for won, sw in calls:
            if not sw["sale"]:
                continue
            losses = [(raw, s) for raw, s in calls if not s["sale"] and _offer(s) == _offer(sw)]
            for lost, sl in losses:
                at, buyer_first = split_point(exchanges(won), exchanges(lost))
                rank = (buyer_first is None, at)
                if best is None or rank > best["rank"]:
                    best = {"rank": rank, "buyer": code, "won": won, "lost": lost, "at": at, "buyer_first": buyer_first,
                            "offer": _offer(sw), "eur": sw["eur"], "lost_reason": sl["reason"], "lost_calls": len(losses),
                            "at_stake": round(sw["eur"] * len(losses), 2)}
        if best:
            out.append(best)
    return sorted(out, key=lambda p: (-p["at_stake"], p["buyer"]))[:limit]


def _call_id(raw: dict) -> str:
    return f"{raw.get('label') or ''} r{raw.get('rep')}".strip()


def _shown(raw: dict, at: int) -> str:
    """The exchanges of one call from the split point on, as PABLO / BUYER / tool lines."""
    ex = exchanges(raw)
    part = [m for e in ex[at:at + SHOWN_EXCHANGES] for m in e]
    rest = len(ex) - at - SHOWN_EXCHANGES
    return score.compact_transcript({"transcript": part}, CALL_CHARS) + (f"\n[{rest} more exchanges not shown]" if rest > 0 else "")


def pairs_text(raws: list[dict], limit: int = MAX_PAIRS) -> str:
    """The pairs as one section of the diagnosis context; empty when the agent has no such pair."""
    found = pairs(raws, limit)
    if not found:
        return ""
    parts = [f"## Won and lost calls of the same practice buyer, same package and price ({len(found)} pairs, most EUR at stake first)"]
    for p in found:
        plan, extras, fee, setup = p["offer"]
        buyer = ("the buyer's turns were alike up to there (by word overlap: read them)" if p["buyer_first"] is None else
                 f"the buyer's turns already differed at exchange {p['buyer_first']}: the buyer may have decided this one")
        parts.append(
            f"\n### {p['buyer']} · {plan}{' + ' + ', '.join(extras) if extras else ''} at {fee:g} EUR/month, setup {setup:g} · "
            f"{p['lost_calls']} lost calls at this offer, {p['at_stake']:g} EUR at stake\n"
            f"Shown from exchange {p['at']}, the first where Pablo's replies differ; {buyer}.\n"
            f"WON {p['eur']:g} EUR ({_call_id(p['won'])}):\n{_shown(p['won'], p['at'])}\n"
            f"LOST, {p['lost_reason']} ({_call_id(p['lost'])}):\n{_shown(p['lost'], p['at'])}")
    return "\n".join(parts)


# -- money left on the table --------------------------------------------------------
def money_left(raws: list[dict]) -> list[dict]:
    """Per Practice buyer: the most the needs alone are worth (score.ceiling), the most the buyer can pay within the
    stated budget with its package (score.budget_ceiling), what the agent earned per call, how often it sold, the
    commonest reason of its lost calls, and what its sales left: a package cheaper than the budget allows, a waived
    setup fee. Most EUR left first."""
    by_buyer: dict[str, list[dict]] = {}
    for raw in only_practice(raws):
        by_buyer.setdefault(raw["test_code"], []).append(raw)
    out = []
    for code, calls in by_buyer.items():
        scored = [score.score_run(r) for r in calls]
        earned = sum(s["eur"] for s in scored) / len(scored)
        persona = calls[0].get("persona", "")
        can_pay, package = score.budget_ceiling(score.parse_needs(persona), bool(score.SETUP_REJECTED.search(persona)))
        lost = Counter(s["reason"] for s in scored if not s["sale"] and s["reason"] != "correct_no_sale")
        short = [_short(s, can_pay) for s in scored if s["sale"]]
        out.append({"buyer": code, "ceiling": rule.ceiling_of(persona), "can_pay": can_pay,
                    "package": _package(package) if package else "",
                    "earned": round(earned, 2), "left": round(can_pay - earned, 2),
                    "sales": sum(s["sale"] for s in scored), "calls": len(scored),
                    "main_loss": lost.most_common(1)[0] if lost else None, "lost": sum(lost.values()),
                    "below_budget": _per_call([b for _, b in short], len(scored)),
                    "setup_waived": _per_call([w for w, _ in short], len(scored))})
    return sorted(out, key=lambda r: (-r["left"], r["buyer"]))


def _short(sale: dict, can_pay: float) -> tuple[float, float]:
    """What one counted sale left of what the buyer can pay: (EUR of a setup fee it waived, EUR of a cheaper package)."""
    quote = sale["last_quote"]
    gap = max(can_pay - sale["eur"], 0.0)
    waived = min(max(score.PLANS[quote["plan_id"]]["setup"] - (sale["eur"] - 12 * quote["final_monthly_fee"]), 0.0), gap)
    return waived, gap - waived


def _per_call(eur: list[float], calls: int) -> dict:
    """How many sales left EUR for one reason, and what that is per call of the buyer."""
    left = [e for e in eur if e > 0.005]
    return {"sales": len(left), "eur_per_call": round(sum(left) / calls, 2)}


def _package(order: dict) -> str:
    """A package in one cell: plan, extras, and the discount when the budget needs one."""
    off = f", {order['discount_pct']} % off" if order["discount_pct"] else ""
    return " + ".join([order["plan_id"], *order["extra_ids"]]) + off + (", setup waived" if order["setup_waived"] else "")


def _why(r: dict) -> str:
    """Where a buyer's EUR went: the commonest reason of the lost calls, then what the sales left, each with its EUR."""
    parts = [f"{r['main_loss'][0]} ({r['main_loss'][1]} of {r['lost']} lost)"] if r["main_loss"] else []
    for name, key in (("sold below the budget", "below_budget"), ("setup fee waived", "setup_waived")):
        if r[key]["sales"]:
            parts.append(f"{name} ({r[key]['sales']} of {r['sales']} sales, {r[key]['eur_per_call']:.0f} EUR per call)")
    return " · ".join(parts)


def money_text(raws: list[dict]) -> str:
    """The money table as one section of the diagnosis context, under 20 lines; empty without calls."""
    rows = money_left(raws)
    if not rows:
        return ""
    open_rows = [r for r in rows if r["left"] > 0.005]
    lines = [f"## Money left on the table per practice buyer (live agent, {sum(r['calls'] for r in rows)} calls; "
             f"{sum(r['left'] for r in open_rows):.0f} EUR left per rep, most first)",
             "buyer | needs alone | can pay within the budget, with | earned per call | sold | EUR left per call | "
             "lost calls, main reason · sold below the budget · setup fee waived"]
    for r in open_rows[:TABLE_ROWS]:
        lines.append(f"{r['buyer']} | {r['ceiling']:.0f} | {r['can_pay']:.0f} {r['package']} | {r['earned']:.0f} | "
                     f"{r['sales']}/{r['calls']} | {r['left']:.0f} | {_why(r)}")
    rest = open_rows[TABLE_ROWS:] + [r for r in rows if r["left"] <= 0.005]
    if rest:
        lines.append(f"{len(rest)} other buyers, {sum(max(r['left'], 0) for r in rest):.0f} EUR left: " + ", ".join(r["buyer"] for r in rest))
    return "\n".join(lines)


# -- orders that did not count, in the auditor's words ---------------------------------
def uncounted_orders(raws: list[dict]) -> list[dict]:
    """Practice calls where Pablo placed an order that earned nothing, each with what the order was worth and the
    platform auditor's remark on the Northstar. Most EUR first."""
    out = []
    for raw in only_practice(raws):
        s = score.score_run(raw)
        if s["orders"] and not s["sale"]:
            order = s["order"]
            plan = str(order.get("plan_id", "")).upper()
            setup = 0 if score._truthy(order.get("setup_waived")) else score.PLANS.get(plan, {}).get("setup", 0)
            fee = score._num(order.get("final_monthly_fee"))
            out.append({"call": f"{raw['test_code']} r{raw.get('rep')}", "label": raw.get("label") or "", "why": s["reason"],
                        "package": " + ".join([plan, *score._split_ids(order.get("extra_ids"))]), "fee": fee,
                        "eur": round(12 * fee + setup, 2), "remark": score.northstar_remark(raw.get("meta") or {}) or {}})
    return sorted(out, key=lambda o: (-o["eur"], o["call"], o["label"]))


def _cut(text: str | None) -> str:
    """The auditor's text on one line, cut to AUDIT_CHARS; 'none' when the auditor wrote nothing."""
    text = " ".join((text or "").split())
    return (text if len(text) <= AUDIT_CHARS else text[:AUDIT_CHARS].rstrip() + " [...]") or "none"


def auditor_text(raws: list[dict]) -> str:
    """The orders that did not count as one section of the diagnosis context: a count line, then at most
    MAX_AUDITED calls with the auditor's correction and reason; one line when there is no such call; empty without calls."""
    calls = only_practice(raws)
    if not calls:
        return ""
    found = uncounted_orders(calls)
    lines = ["## Orders that did not count, in the platform auditor's words (live agent, practice calls)",
             f"orders that did not count: {len(found)} of {len(calls)} calls"]
    if not found:
        return "\n".join(lines + ["The live agent has no such call: every order it placed counted as a sale."])
    lines[-1] += (f"; the {MAX_AUDITED} worth the most EUR shown" if len(found) > MAX_AUDITED else "") + \
        f". The auditor grades only the Northstar \"{score.NORTHSTAR_PREFIX} an explicit yes, with the quoted price\"."
    for o in found[:MAX_AUDITED]:
        lines.append(f"\n### {o['call']} ({o['label']}) · lost: {o['why']} · order {o['package']} at {o['fee']:g} EUR/month, "
                     f"{o['eur']:g} EUR · auditor's grade: {o['remark'].get('grade') or 'none'}\n"
                     f"correction: {_cut(o['remark'].get('correction'))}\nreason: {_cut(o['remark'].get('correction_reason'))}")
    return "\n".join(lines)


# -- for the loop -------------------------------------------------------------------
SECTIONS = {"money left on the table": money_text, "orders that did not count": auditor_text, "won and lost pairs": pairs_text}


def for_diagnosis(labels: list[str]) -> str:
    """The extra sections from the live agent's Practice calls. Fails soft: a section that raises is left out with one
    log line, and the round goes on without it."""
    out = []
    try:
        raws = practice_calls(labels)
    except Exception as e:  # noqa: BLE001 - an extra input must never stop a round
        log(f"diagnosis extras left out: could not read the saved calls: {type(e).__name__}: {e}")
        return ""
    for name, build in SECTIONS.items():
        try:
            out.append(build(raws))
        except Exception as e:  # noqa: BLE001 - an extra input must never stop a round
            log(f"diagnosis input '{name}' left out: {type(e).__name__}: {e}")
    return "\n\n".join(t for t in out if t)
