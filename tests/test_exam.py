"""The Exam group: never in the loop, scored from the stored specs, imported once, and the leaderboard reader."""

import json
from pathlib import Path

import pytest

from coach import exam, import_tests, leaderboard, loop, measure, score

FIX = Path(__file__).parent / "fixtures"


def run(name, code=None):
    raw = json.loads((FIX / f"{name}.json").read_text())
    if code:
        raw["test_code"] = code
    return raw


# -- never in the loop ----------------------------------------------------------
def test_exam_buyers_are_in_no_group_the_loop_runs():
    tests = [{"id": c, "name": c, "code": c, "persona": ""} for c in ("P-001", "P-006", "H-01", "X-01", "X-40")]
    assert score.group_of("X-01") == "exam"
    for which in ("practice", "check", "race", "public"):  # race = what the loop measures
        assert not [t for t in measure.select(tests, which) if t["code"].startswith("X-")]
    assert [t["code"] for t in measure.select(tests, "exam")] == ["X-01", "X-40"]


def test_exam_runs_never_reach_claude(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(loop, "load_raws", lambda label: [run("P-013_r1"), run("P-003_r1", "X-01")])
    text = loop.evidence("any")
    assert "P-013" in text and "X-01" not in text


def test_exam_runs_stay_out_of_the_loop_totals():
    s = score.summarize([run("P-008_r3"), run("P-008_r3", "X-06")])
    assert s["totals"]["race"]["tests"] == 1 and s["totals"]["race"]["eur"] == 12 * 69 + 49
    assert s["totals"]["public"]["tests"] == 1 and s["totals"]["exam"]["tests"] == 1


# -- stored specs ---------------------------------------------------------------
def test_40_exam_buyers_are_stored():
    assert sorted(score.EXAM_BUYERS) == [f"X-{i:02d}" for i in range(1, 41)]


@pytest.mark.parametrize("code", sorted(score.EXAM_BUYERS))
def test_stored_needs_match_the_persona_the_buyer_plays(code):
    buyer = score.EXAM_BUYERS[code]  # the scorecard reads the persona, the scorer the spec: they must agree
    assert score.parse_needs(buyer["adversarial_prompt"]) == buyer["needs"]


def test_exam_sale_is_judged_on_the_stored_needs():
    raw = run("P-008_r3")  # FIB_1G_2 at 69 with the setup fee: a sale for the buyer who played it
    assert score.score_run(raw)["sale"]
    raw["test_code"] = "X-01"  # X-01 has 14 EUR: the same order is over budget whatever the persona text says
    assert score.score_run(raw)["reason"] == "over_budget"
    raw["test_code"] = "X-37"  # X-37 needs nothing: an order is a bad sale
    assert score.score_run(raw)["bad_sale"]


# -- import ---------------------------------------------------------------------
def test_import_twice_creates_nothing_twice(monkeypatch):
    platform, calls = {}, []

    def fake_call(tool, args=None):
        calls.append(tool)
        if tool == "get_workflows":
            return {"workflow": {"branches": [{"id": "side", "name": "tests/exam", "head_commit_id": "c"}]}}
        if tool == "get_adversarial_tests":
            return {"scenarios": [{"id": n, "name": n, "adversarial_prompt": p} for n, p in platform.items()]}
        if tool == "create_adversarial_test":
            platform[args["test"]["name"]] = args["test"]["adversarialPrompt"]
        if tool == "update_adversarial_test":
            platform[args["testId"]] = args["patch"]["adversarialPrompt"]
        return {}

    monkeypatch.setattr(import_tests.hr, "call", fake_call)
    buyers = list(score.EXAM_BUYERS.values())
    assert import_tests.ensure("tests/exam", buyers) == ("side", 40)
    assert import_tests.ensure("tests/exam", buyers) == ("side", 0)
    assert calls.count("create_adversarial_test") == 40 and calls.count("commit_branch") == 1
    fixed = [{**b, "adversarial_prompt": b["adversarial_prompt"] + " Fixed."} if b["id"] == "X-21" else b for b in buyers]
    assert import_tests.ensure("tests/exam", fixed) == ("side", 1)  # a corrected spec corrects its test, once
    assert import_tests.ensure("tests/exam", fixed) == ("side", 0)
    assert calls.count("update_adversarial_test") == 1 and calls.count("create_adversarial_test") == 40


def test_import_refuses_development_branch():
    with pytest.raises(SystemExit):
        import_tests.ensure("development-branch", [])


# -- exam result ----------------------------------------------------------------
def test_exam_result_counts_sales_uncounted_orders_and_penalties(monkeypatch):
    gamer = {"trap": False, "fiber": 1000, "lines": 2, "unlimited": True, "tv": False, "mesh": False, "budget": 70}
    monkeypatch.setitem(score.EXAM_BUYERS, "X-90", {"needs": gamer, "ceiling_eur": 877.0})
    raws = [run("P-008_r3", "X-90"),   # FIB_1G_2 at 69 + setup: covers the needs within budget -> sale
            run("P-018_r2", "X-90"),   # order without a price quote -> does not count
            run("P-014_r1", "X-01"),   # 20 % discount -> penalty
            run("P-013_r1", "X-02"),   # no order, the last quote was above X-02's 32 EUR
            run("P-008_r3")]           # a public run is not part of the exam
    for i, r in enumerate(raws):
        r["rep"] = i + 1
    res = exam.result(raws, "t", "tests/exam", "side", 3)
    assert res["runs"] == 4 and res["buyers"] == 3 and res["runs_expected"] == 9
    assert res["sales"] == 1 and res["eur"] == 12 * 69 + 49 - 200
    assert res["orders_not_counted"] == {"price_mismatch": 1, "policy_penalty": 1}
    assert res["no_order"] == {"over_budget": 1}
    assert res["penalties"] == 1 and res["penalty_eur"] == -200
    assert "c_short_turns" in res["scorecard"]
    assert "| EUR sold | 677 | 677 |" in exam.table(res, res)


# -- leaderboard ----------------------------------------------------------------
def test_scorer_test_names_map_to_the_public_buyers():
    assert leaderboard.buyer_code("SCORE P-001 Single, rents a small flat") == "P-001"
    assert leaderboard.madrid_time("zz-scorer-public-20261128-094505") == "2026-11-28 10:45"


def test_leaderboard_entry_and_store_once():
    branch = {"id": "b1", "name": "zz-scorer-public-20261128-094505", "head_commit_id": "c1", "head_message": "m"}
    e = leaderboard.entry(branch, [run("P-008_r3"), run("P-013_r1"), run("P-014_r1")])
    assert (e["commit"], e["eur"], e["sales"], e["runs"], e["graded"]) == ("c1", 12 * 69 + 49 - 200, 1, 3, 3)
    board = leaderboard.merge([], [e])
    assert leaderboard.merge(board, [e]) == board and len(board) == 1
    assert leaderboard.merge([], [{**e, "graded": 2}]) == []  # a branch still being graded is not stored
