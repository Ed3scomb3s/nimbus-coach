"""The keep-or-drop statistic against the statistician's simulator cases (stats/RULE.md), on the starting agent's
per-buyer sale probability, value and penalty rate (tests/fixtures/buyers_starting_agent.json, 798 real calls)."""
import json
import random
from pathlib import Path

import pytest

from coach import rule

BUYERS = json.loads((Path(__file__).parent / "fixtures" / "buyers_starting_agent.json").read_text())


@pytest.fixture(autouse=True)
def ceilings(monkeypatch):
    monkeypatch.setattr(rule, "ceiling_of", lambda persona: BUYERS[persona]["ceiling"])


def multiplier(lift):
    """m such that raising p to min(0.97, p (1 + m)) on a random half of the buyers adds `lift` to the expected EUR."""
    total = sum(d["p"] * d["v"] for d in BUYERS.values())
    lo, hi = 0.0, 50.0
    for _ in range(60):
        m = (lo + hi) / 2
        gain = 0.5 * sum((min(0.97, d["p"] * (1 + m)) - d["p"]) * d["v"] for d in BUYERS.values() if d["ceiling"] > 0)
        lo, hi = (m, hi) if gain < lift * total else (lo, m)
    return m


def arm(reps, rng, lift=0.0):
    """Calls per buyer; a gain of `lift` (share of expected EUR) via the sale probability of a random half (RULE.md 'prob')."""
    out = {}
    m = multiplier(lift) if lift else 0.0
    for b, d in BUYERS.items():
        p = d["p"]
        if lift and d["ceiling"] > 0 and rng.random() < 0.5:
            p = min(0.97, p * (1 + m))
        calls = []
        for _ in range(reps):
            pen = rng.random() < d["q"]
            sale = not pen and rng.random() < p
            calls.append({"eur": -200.0 if pen else (d["v"] if sale else 0.0), "sale": sale, "penalty": pen,
                          "bad": pen, "persona": b})
        out[b] = calls
    return out


def keep_rate(cand_reps, ctrl_reps, lift, z, sims=600, seed=1):
    rng = random.Random(seed)
    kept = 0
    for _ in range(sims):
        kept += rule.gain_z(arm(cand_reps, rng, lift), arm(ctrl_reps, rng))[2] >= z
    return kept / sims


def test_no_effect_keeps_about_five_percent_at_every_size():
    for cand, ctrl in ((1, 1), (2, 4), (3, 3), (9, 12)):
        assert 0.01 <= keep_rate(cand, ctrl, 0.0, 1.645) <= 0.10, (cand, ctrl)


def test_a_real_forty_percent_gain_is_kept_at_nine_reps():
    assert keep_rate(9, 12, 0.4, 2.0, sims=200) >= 0.9


def test_more_calls_never_hurt_a_real_gain():
    """The old 'no new penalty' guard made +40 % less likely to be kept at 9 reps than at 3; this statistic does not."""
    assert keep_rate(9, 12, 0.2, 2.0, sims=300) > keep_rate(3, 4, 0.2, 2.0, sims=300)


def test_gain_is_eur_per_rep_summed_over_shared_buyers():
    cand = {"P-001": [{"eur": 600.0, "sale": True, "penalty": False, "bad": False, "persona": "P-001"}] * 2}
    ctrl = {"P-001": [{"eur": 0.0, "sale": False, "penalty": False, "bad": False, "persona": "P-001"}] * 4,
            "P-002": [{"eur": 0.0, "sale": False, "penalty": False, "bad": False, "persona": "P-002"}]}
    g, se, z = rule.gain_z(cand, ctrl)
    assert g == 600.0 and se > 0 and z == pytest.approx(g / se)


def test_bad_events_drop_only_on_evidence():
    rng = random.Random(3)
    a, b = arm(2, rng), arm(4, rng)
    one_more = {k: [dict(x) for x in v] for k, v in a.items()}
    one_more["P-005"][0].update(bad=True)
    assert rule.bad_z(one_more, b) < 2  # one extra bad call is luck
    many = {k: [dict(x, bad=True) for x in v] for k, v in a.items()}
    assert rule.bad_z(many, b) >= 2


def test_failed_calls_are_left_out(monkeypatch):
    monkeypatch.setattr(rule.score, "score_run", lambda r: {"eur": 0.0, "sale": False, "penalty": False,
                                                          "bad_sale": False, "double_order": False})
    raws = [{"test_code": "P-001", "transcript": [], "meta": {"status": "completed"}},
            {"test_code": "P-001", "transcript": [{"role": "assistant"}], "meta": {"status": "completed"}}]
    assert len(rule.calls(raws)["P-001"]) == 1
