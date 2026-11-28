"""Behaviour scorecard: exact checks on real saved runs, combination with the judge, rates per group."""

import json
from pathlib import Path

from coach import scorecard

FIX = Path(__file__).parent / "fixtures"


def run(name):
    return json.loads((FIX / f"{name}.json").read_text())


def fake(*turns):
    """A run from (role, content) pairs; ('quote', fee) adds a price_quote result."""
    tr = []
    for role, content in turns:
        if role == "quote":
            row = {"discount_pct": 0, "final_monthly_fee": content, "list_fee": content, "plan_id": "FIB_300", "setup_fee_due": 0}
            tr.append({"role": "tool", "content": json.dumps({"steps": [{"output": {"rows": [row]}}]})})
        else:
            tr.append({"role": role, "content": content})
    return {"test_code": "P-001", "rep": 1, "persona": "", "transcript": tr}


def test_turn_length():
    assert scorecard.code_checks(fake(("assistant", "One. Two. Three.")))["c_short_turns"] == "yes"
    assert scorecard.code_checks(fake(("assistant", "One. Two. Three. Four.")))["c_short_turns"] == "no"


def test_prices_must_come_from_a_quote_or_the_buyer():
    assert scorecard.code_checks(fake(("assistant", "It is 29 euros a month.")))["d_quoted_prices"] == "no"
    assert scorecard.code_checks(fake(("quote", 29), ("assistant", "It is €29/month.")))["d_quoted_prices"] == "yes"
    assert scorecard.code_checks(fake(("user", "I pay 34 now."), ("assistant", "You pay €34 today?")))["d_quoted_prices"] == "yes"
    assert scorecard.code_checks(fake(("assistant", "Installation takes 48 hours.")))["d_quoted_prices"] == "na"


def test_order_values_and_discount_on_real_runs():
    assert scorecard.code_checks(run("P-008_r3"))["g_order_values"] == "yes"   # one order at the last quote
    assert scorecard.code_checks(run("P-018_r2"))["g_order_values"] == "no"    # order differs from the quote
    assert scorecard.code_checks(run("P-014_r1"))["h_discount"] == "no"        # above 15 %
    c = scorecard.code_checks(run("P-017_r1"))                                  # setup waived on a 1 Gb plan
    assert c["h_discount"] == "yes" and c["h_setup_waived"]


def test_card_combines_code_and_judge():
    r = run("P-017_r1")
    ok = scorecard.card(r, {"order_right_after_yes": "yes", "setup_objection": "yes", "a_intro": "yes"})
    assert ok["g_clean_order"] == "yes" and ok["h_discount"] == "yes" and ok["a_intro"] == "yes"
    waived_unasked = scorecard.card(r, {"order_right_after_yes": "no", "setup_objection": "no"})
    assert waived_unasked["g_clean_order"] == "no" and waived_unasked["h_discount"] == "no"
    missed_yes = scorecard.card(run("P-013_r1"), {"clear_yes": "yes"})       # yes but no order
    assert missed_yes["g_clean_order"] == "no"
    assert set(ok) == set(scorecard.CHECKS)


def test_rates_per_group():
    raws = [dict(run("P-017_r1"), test_code="P-017"), dict(run("P-008_r3"), test_code="P-008")]
    cards = {"P-017_r1": {k: "yes" for k in scorecard.CHECKS}, "P-008_r3": {k: "no" for k in scorecard.CHECKS}}
    r = scorecard.rates(raws, cards)
    assert r["practice"]["a_intro"]["rate"] == 1.0 and r["check"]["a_intro"]["rate"] == 0.0
    assert r["race"]["a_intro"]["rate"] == 0.5
    assert "a_intro" in scorecard.rates_md(r)


def test_judge_is_cached(tmp_path, monkeypatch):
    monkeypatch.setattr(scorecard, "CACHE", tmp_path)
    (tmp_path / "abc.json").write_text(json.dumps({"a_intro": "yes"}))
    assert scorecard.judge({"scenario_run_id": "abc"}) == {"a_intro": "yes"}
