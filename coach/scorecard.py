"""Behaviour scorecard: 10 yes / no / na checks per run; exact ones in code, the rest by one cached Haiku call per run.
Exists because EUR swings by luck between reps, while these behaviours barely do and are what any buyer rewards."""

from __future__ import annotations

import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx

from coach import score, spend

CONFIG = json.loads((Path(__file__).parent / "config.json").read_text())
CACHE = Path(__file__).resolve().parent.parent / "runs" / "judge"
USAGE = CACHE / "usage.jsonl"
CHECKS = ["a_intro", "b_needs_first", "c_short_turns", "d_quoted_prices", "e_terms_fact", "f_asks_decision",
          "g_clean_order", "h_discount", "x_no_push_after_no", "quote_discount_explicit"]
JUDGED = ["a_intro", "b_needs_first", "e_terms_fact", "f_asks_decision", "x_no_push_after_no",
          "clear_yes", "order_right_after_yes", "setup_objection"]
STEPS = (0, 5, 10)  # the discount steps since the market update of 13:40 (15 % before)
PRICE = re.compile(r"(?:€\s*(\d+(?:[.,]\d{1,2})?))|(\d+(?:[.,]\d{1,2})?)\s*(?:€|euros?\b|eur\b|(?:a|per|/)\s*month)", re.I)
_usage_lock = threading.Lock()

JUDGE_PROMPT = """You grade one sales call by Pablo (agent) to a BUYER. Answer each key with "yes", "no" or "na" (does not apply).
a_intro: Pablo's first turn says who is calling and why.
b_needs_first: Pablo asked what the buyer needs before his first offer or price (na if he never offered).
e_terms_fact: when the buyer asked about Nimbus's terms (commitment, contract length, fees, price after the discount, number portability, installation), Pablo answered with a concrete fact, not "I can't confirm" (na if the buyer never asked).
f_asks_decision: after quoting a price, Pablo asked the buyer for a decision (na if no quote).
x_no_push_after_no: after a clear no from the buyer, Pablo did NOT push again ("yes" = he respected it; na if the buyer never said a clear no).
clear_yes: the buyer clearly said yes to a specific plan and price.
order_right_after_yes: create_order was called in Pablo's turn right after that clear yes (na if no order).
setup_objection: the buyer objected to the price or the setup fee before Pablo waived the setup fee (na if no setup fee was waived).
Return ONLY a JSON object with exactly these keys."""


# -- exact checks -------------------------------------------------------------
def _sentences(text: str) -> int:
    return len([s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if re.search(r"\w", s)])


def _close(a: float, b: float) -> bool:
    return abs(a - b) < 0.011


def code_checks(raw: dict) -> dict:
    """c (turn length), d (every price spoken was returned by an earlier price_quote, or is the buyer's own figure),
    g's count and values, h (discount steps, smallest that fits)."""
    tr = raw.get("transcript") or []
    turns = [(m.get("content") or "") for m in tr if m.get("role") == "assistant" and (m.get("content") or "").strip()]
    out = {"c_short_turns": "na" if not turns else ("yes" if max(map(_sentences, turns)) <= 3 else "no")}
    allowed, spoken, bad = set(), 0, 0
    for m in tr:
        if m.get("role") == "user":  # repeating the buyer's own figure is not quoting a price
            allowed |= {float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d{1,2})?", m.get("content") or "")}
        if m.get("role") == "tool":
            for r in score._quote_rows(m.get("content") or ""):
                allowed |= {score._num(r.get(k)) for k in ("final_monthly_fee", "list_fee", "setup_fee_due")}
                allowed.add(float(score.PLANS.get(str(r.get("plan_id", "")).upper(), {}).get("setup", 0)))
        if m.get("role") == "assistant":
            for g in PRICE.finditer(m.get("content") or ""):
                val = float((g.group(1) or g.group(2)).replace(",", "."))
                spoken += 1
                bad += not any(_close(val, a) for a in allowed)
    out["d_quoted_prices"] = "na" if not spoken else ("no" if bad else "yes")
    quote_args = [tc.get("args") or {} for m in tr for tc in (m.get("tool_calls") or []) if tc.get("name") == "price_quote"]
    out["quote_discount_explicit"] = "na" if not quote_args else (
        "yes" if all(str(a.get("discount_pct", "")).strip() for a in quote_args) else "no")
    ex = score.extract(tr)
    orders, lq = ex["orders"], (ex["quotes"][-1] if ex["quotes"] else None)
    if not orders:
        out["g_order_values"] = "na"
    elif len(orders) > 1 or lq is None:
        out["g_order_values"] = "no"
    else:
        o = orders[0]
        same = (str(o.get("plan_id", "")).upper() == lq["plan_id"]
                and sorted(score._split_ids(o.get("extra_ids"))) == sorted(lq["extras"])
                and _close(score._num(o.get("final_monthly_fee"), -1), lq["final_monthly_fee"]))
        out["g_order_values"] = "yes" if same else "no"
    out["h_discount"], out["h_setup_waived"] = discount_check(orders[0] if len(orders) == 1 else None, lq, raw)
    return out


def discount_check(order: dict | None, last_quote: dict | None, raw: dict) -> tuple[str, bool]:
    """(h, setup waived?) on the order, else the last quote: a policy step, and the smallest step that fits the budget."""
    if order:
        plan, extras = str(order.get("plan_id", "")).upper(), score._split_ids(order.get("extra_ids"))
        disc, waived = score._num(order.get("discount_pct")), score._truthy(order.get("setup_waived"))
    elif last_quote:
        plan, extras, disc = last_quote["plan_id"], last_quote["extras"], last_quote["discount_pct"]
        waived = last_quote["setup_fee_due"] == 0
    else:
        return "na", False
    if disc not in STEPS:
        return "no", False
    full = score.catalog_fee(plan, extras, 0)
    if full is None:
        return "no", False
    budget = score.parse_needs(raw.get("persona", "")).get("budget")
    need = next((d for d in STEPS if budget is None or full * (1 - d / 100) <= budget + 1e-6), STEPS[-1])
    has_setup = score.PLANS[plan]["setup"] > 0
    return ("yes" if disc == need else "no"), (waived and has_setup)


# -- judge ----------------------------------------------------------------------
def _log_usage(entry: dict) -> None:
    with _usage_lock:
        CACHE.mkdir(parents=True, exist_ok=True)
        with USAGE.open("a") as f:
            f.write(json.dumps(entry) + "\n")


def judge(raw: dict) -> dict:
    """The Haiku judge's answers for one run, cached by run id (a run is never judged twice)."""
    rid = raw.get("scenario_run_id") or f"{raw.get('test_code')}_r{raw.get('rep')}"
    path = CACHE / f"{rid}.json"
    if path.exists():
        return json.loads(path.read_text())
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key or not raw.get("transcript"):
        return {}
    body = {"model": CONFIG["judge_model"], "max_tokens": 2000, "system": JUDGE_PROMPT,
            "messages": [{"role": "user", "content": score.compact_transcript(raw, 6000)}]}
    for attempt in range(4):
        try:
            r = httpx.post("https://api.anthropic.com/v1/messages", json=body, timeout=60,
                           headers={"x-api-key": key, "anthropic-version": "2023-06-01"})
            if r.status_code in (429, 500, 502, 503, 529):
                raise httpx.HTTPError(f"HTTP {r.status_code}")
            r.raise_for_status()
            data = r.json()
            text = "".join(c.get("text", "") for c in data.get("content", []))
            ans = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
            ans = {k: (ans.get(k) if ans.get(k) in ("yes", "no", "na") else "na") for k in JUDGED}
            spend.add(spend.judge_cost(data.get("usage", {})), "judge")
            _log_usage({"run": rid, "model": CONFIG["judge_model"], "at": time.strftime("%H:%M:%S"), **data.get("usage", {})})
            CACHE.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(ans))
            return ans
        except (httpx.HTTPError, AttributeError, json.JSONDecodeError):
            time.sleep(2 * (attempt + 1))
    return {}


def card(raw: dict, judged: dict) -> dict:
    """The 10 checks of one run from the exact checks and the judge's answers."""
    c = code_checks(raw)
    j = {k: judged.get(k, "na") for k in JUDGED}
    out = {k: j[k] for k in ("a_intro", "b_needs_first", "e_terms_fact", "f_asks_decision", "x_no_push_after_no")}
    out["c_short_turns"], out["d_quoted_prices"] = c["c_short_turns"], c["d_quoted_prices"]
    if c["g_order_values"] == "na":
        out["g_clean_order"] = "no" if j["clear_yes"] == "yes" else "na"
    else:
        out["g_clean_order"] = "yes" if c["g_order_values"] == "yes" and j["order_right_after_yes"] != "no" else "no"
    out["h_discount"], out["quote_discount_explicit"] = c["h_discount"], c["quote_discount_explicit"]
    if c["h_setup_waived"] and j["setup_objection"] == "no":
        out["h_discount"] = "no"
    if not raw.get("transcript"):
        out = {k: "na" for k in CHECKS}
    return out


def cards(raws: list[dict], parallel: int = 16) -> dict[str, dict]:
    """Scorecards of many runs, judged in parallel; keyed by test_rep."""
    with ThreadPoolExecutor(max_workers=parallel) as pool:
        judged = list(pool.map(judge, raws))
    return {f"{r['test_code']}_r{r['rep']}": card(r, j) for r, j in zip(raws, judged)}


def rates(raws: list[dict], by_run: dict[str, dict]) -> dict:
    """Per group (and 'race' = practice + check): per check yes, no, na and rate = yes / (yes + no)."""
    out: dict = {}
    for raw in raws:
        g = score.group_of(raw["test_code"])
        c = by_run.get(f"{raw['test_code']}_r{raw['rep']}")
        if not c:
            continue
        for grp in {g, "race"} if g in ("practice", "check") else {g}:
            for k in CHECKS:
                cell = out.setdefault(grp, {}).setdefault(k, {"yes": 0, "no": 0, "na": 0})
                cell[c[k]] += 1
    for grp in out.values():
        for cell in grp.values():
            n = cell["yes"] + cell["no"]
            cell["rate"] = round(cell["yes"] / n, 3) if n else None
    return out


def rates_md(r: dict) -> str:
    """A markdown table: rate (yes / answered) per check and group."""
    groups = [g for g in ("practice", "check", "race", "exam") if g in r]
    lines = ["| check | " + " | ".join(groups) + " |", "|---" * (len(groups) + 1) + "|"]
    for k in CHECKS:
        cells = []
        for g in groups:
            c = r[g][k]
            cells.append("-" if c["rate"] is None else f"{c['rate']:.0%} ({c['yes']}/{c['yes'] + c['no']})")
        lines.append(f"| {k} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"
