"""The race decisions: heat 1 cut, keep / drop / unclear with standard errors, history for the demo."""

import json

from coach import loop, scorecard


def summ(race_eur, check_eur, target_yes, n=30, penalties=0, practice_rates=None):
    """A minimal summary: per-rep EUR for race and check, and a target check (b_needs_first) answered n times."""
    sc = {g: {k: {"yes": 0, "no": 0, "na": 0, "rate": None} for k in scorecard.CHECKS} for g in ("race", "practice")}
    sc["race"]["b_needs_first"] = {"yes": target_yes, "no": n - target_yes, "na": 0, "rate": target_yes / n}
    for k, r in (practice_rates or {}).items():
        sc["practice"][k] = {"yes": round(r * 10), "no": 10 - round(r * 10), "na": 0, "rate": r}
    tot = lambda e: {"eur_per_rep": e, "penalties": penalties, "double_orders": 0, "bad_sales": 0, "tests": 3, "sales": 1, "runs": 3}
    return {"label": "x", "totals": {"race": tot(race_eur), "check": tot(check_eur), "practice": tot(race_eur)},
            "scorecard": sc, "tests": {}}


BASE = summ([6000, 6500, 5500], [2000, 2200, 1800], 3)


def test_keep_when_target_clearly_up_and_eur_not_down():
    assert loop.decide(BASE, summ([6600, 6400, 6200], [2100, 2300, 1900], 24), "b_needs_first")[0] == "keep"


def test_drop_when_target_does_not_move():
    assert loop.decide(BASE, summ([9000, 9000, 9000], [3000, 3000, 3000], 3), "b_needs_first")[0] == "drop"


def test_drop_when_check_eur_falls_beyond_one_se():
    status, why = loop.decide(BASE, summ([6000, 6500, 5500], [1000, 1100, 900], 24), "b_needs_first")
    assert status == "drop" and "check EUR down" in why


def test_unclear_when_eur_dips_within_noise_then_rule_at_last_reps():
    after = summ([5900, 6400, 5400], [1950, 2150, 1750], 24)
    assert loop.decide(BASE, after, "b_needs_first")[0] == "unclear"
    assert loop.decide(BASE, after, "b_needs_first", final=True)[0] == "keep"


def test_drop_on_new_penalty():
    assert loop.decide(BASE, summ([6600, 6400, 6200], [2100, 2300, 1900], 24, penalties=2), "b_needs_first")[0] == "drop"


def test_heat1_cuts_missed_target_and_broken_other_check():
    b = summ([1], [1], 3, practice_rates={"b_needs_first": 0.1, "c_short_turns": 0.8})
    assert loop.heat1(b, summ([1], [1], 3, practice_rates={"b_needs_first": 0.6, "c_short_turns": 0.8}), "b_needs_first")[0]
    assert not loop.heat1(b, summ([1], [1], 3, practice_rates={"b_needs_first": 0.1, "c_short_turns": 0.8}), "b_needs_first")[0]
    assert not loop.heat1(b, summ([1], [1], 3, practice_rates={"b_needs_first": 0.6, "c_short_turns": 0.3}), "b_needs_first")[0]


def test_history(tmp_path, monkeypatch):
    monkeypatch.setattr(loop, "HISTORY", tmp_path / "h.json")
    loop.record_history("v2", summ([6000, 6600], [2000, 2000], 15))
    h = json.loads((tmp_path / "h.json").read_text())
    assert h[0]["eur_per_rep"]["race"] == 6300 and h[0]["scorecard"]["race"]["b_needs_first"] == 0.5
