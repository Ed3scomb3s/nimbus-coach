"""The keep-or-drop statistic (stats/RULE.md): EUR gain per rep summed over buyers, against the current agent, with a
per-buyer binomial noise model. Exists because every buyer is a coin; testing EUR this way keeps 5 % of useless changes."""

from __future__ import annotations

import math

from coach import measure, score

PENALTY = 200.0


def calls(raws: list[dict]) -> dict[str, list[dict]]:
    """Scored calls per buyer; calls that broke (error, timeout, no transcript) are left out, never lost sales."""
    out: dict[str, list[dict]] = {}
    for r in raws:
        if measure.failed(r):
            continue
        s = score.score_run(r)
        out.setdefault(r["test_code"], []).append(
            {"eur": s["eur"], "sale": s["sale"], "penalty": s["penalty"],
             "bad": s["penalty"] or s["bad_sale"] or s["double_order"], "persona": r.get("persona", "")})
    return out


def ceiling_of(persona: str) -> float:
    """The most the buyer can be worth (0 for a buyer who needs nothing)."""
    return score.ceiling(score.parse_needs(persona), bool(score.SETUP_REJECTED.search(persona)))[0]


def gain_z(cand: dict[str, list[dict]], ctrl: dict[str, list[dict]], buyers: set[str] | None = None) -> tuple[float, float, float]:
    """(gain EUR per rep, SE, z) over the buyers with calls on both sides (optionally only `buyers`)."""
    gain = var = 0.0
    for b in sorted(set(cand) & set(ctrl) & (buyers if buyers is not None else set(cand))):
        a, c = cand[b], ctrl[b]
        na, nb = len(a), len(c)
        gain += sum(x["eur"] for x in a) / na - sum(x["eur"] for x in c) / nb
        sold = [x["eur"] for x in a + c if x["sale"]]
        cap = ceiling_of(a[0]["persona"])
        v = sum(sold) / len(sold) if sold else cap
        p = (len(sold) + 0.5) / (na + nb + 1) if cap > 0 else 0.0
        q = sum(x["penalty"] for x in a + c) / (na + nb)
        var += (v * v * p * (1 - p) + PENALTY ** 2 * q * (1 - q)) * (1 / na + 1 / nb)
    se = math.sqrt(var)
    return gain, se, (gain / se if se else 0.0)


def bad_z(cand: dict[str, list[dict]], ctrl: dict[str, list[dict]]) -> float:
    """z of the rise in bad events (penalty, sale to a buyer who needs nothing, double order); never a raw count."""
    diff = var = 0.0
    for b in set(cand) & set(ctrl):
        a, c = cand[b], ctrl[b]
        na, nb = len(a), len(c)
        diff += sum(x["bad"] for x in a) / na - sum(x["bad"] for x in c) / nb
        q = sum(x["bad"] for x in a + c) / (na + nb)
        var += q * (1 - q) * (1 / na + 1 / nb)
    return diff / math.sqrt(var) if var else 0.0


def merge(*groups: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """Pool calls per buyer."""
    out: dict[str, list[dict]] = {}
    for g in groups:
        for b, xs in g.items():
            out.setdefault(b, []).extend(xs)
    return out
