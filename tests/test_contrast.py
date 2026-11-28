"""The won-and-lost pairs the diagnosis gets: Practice buyers only, same offer, cut where Pablo's replies part, and never able to stop a round."""
import json
from pathlib import Path

from coach import contrast, loop, measure, score

PERSONA = json.loads((Path(__file__).parent / "fixtures" / "P-013_r1.json").read_text())["persona"]  # 600 Mb, 2 lines, TV
OPENING = "Hi, this is Pablo from Nimbus Telecom. What do you need at home?"
NEEDS = "We need 600 Mb fiber, two mobile lines and the TV pack."
QUOTE = "Fiber 600 with two lines and the TV pack is 65 euros a month. Shall I place the order?"
ASK_TERM = "Before I decide, is there a commitment period on that plan?"
FACT = "No commitment on the base plan, and keeping your number is free. Shall I place the order at 65 euros?"
DODGE = "I cannot confirm that detail right now, someone would have to call you back about it."
FIBER_300 = {"plan": "FIB_300", "extras": "", "fee": 29}


def quote(plan="FIB_600_2", extras="TV_PACK", fee=65):
    args = {"plan_id": plan, "extra_ids": extras, "discount_pct": "0", "setup_waived": "false"}
    row = {"plan_id": plan, "final_monthly_fee": fee, "list_fee": fee, "discount_pct": 0, "setup_fee_due": 0}
    return [{"role": "assistant", "content": "", "tool_calls": [{"name": "price_quote", "args": args}]},
            {"role": "tool", "content": json.dumps({"steps": [{"output": {"rows": [row]}}]})}]


def order(plan="FIB_600_2", extras="TV_PACK", fee=65):
    args = {"plan_id": plan, "extra_ids": extras, "discount_pct": "0", "setup_waived": "false", "final_monthly_fee": str(fee)}
    return [{"role": "assistant", "content": "", "tool_calls": [{"name": "create_order", "args": args}]}]


def say(role, text):
    return [{"role": role, "content": text}]


def call(code, rep, won, label="live", fee=65, buyer_asks=ASK_TERM, plan="FIB_600_2", extras="TV_PACK"):
    """A call that reaches the same quote; won: Pablo answers the terms question with a fact and gets the order."""
    t = say("assistant", OPENING) + say("user", NEEDS) + quote(plan, extras, fee) + say("assistant", QUOTE) + say("user", buyer_asks)
    if won:
        t += say("assistant", FACT) + say("user", "Yes, go ahead at that price.") + order(plan, extras, fee) + say("assistant", "Order placed.")
    else:
        t += say("assistant", DODGE) + say("user", "Then I will not sign up today, goodbye.")
    return {"test_code": code, "rep": rep, "label": label, "persona": PERSONA, "scenario_run_id": f"{code}-{rep}",
            "meta": {"status": "completed", "result_state": "passed", "created_at": "2026-11-28T10:00:00Z"}, "transcript": t}  # the morning's catalog


def test_a_pair_is_a_counted_sale_next_to_a_lost_call_at_the_same_offer():
    won, lost = call("P-013", 1, True), call("P-013", 2, False)
    assert score.score_run(won)["sale"] and score.score_run(lost)["reason"] == "no_order"
    (p,) = contrast.pairs([won, lost])
    assert (p["buyer"], p["eur"], p["at_stake"], p["lost_calls"]) == ("P-013", 780.0, 780.0, 1)
    assert p["offer"] == ("FIB_600_2", ("TV_PACK",), 65.0, 0.0)


def test_the_pair_is_shown_from_the_first_exchange_where_pablos_replies_differ():
    (p,) = contrast.pairs([call("P-013", 1, True), call("P-013", 2, False)])
    assert p["at"] == 2 and p["buyer_first"] is None  # opening and quote are the same; the terms answer is not
    text = contrast.pairs_text([call("P-013", 1, True), call("P-013", 2, False)])
    assert FACT in text and DODGE in text and "WON 780 EUR (live r1)" in text and "LOST, no_order (live r2)" in text
    assert OPENING not in text and QUOTE not in text  # what both calls share is not repeated


def test_a_buyer_who_changed_the_call_first_is_flagged():
    lost = call("P-013", 2, False, buyer_asks="My partner just told me we are moving abroad next month, so forget it.")
    (p,) = contrast.pairs([call("P-013", 1, True), lost])
    assert p["buyer_first"] == 2
    assert "buyer's turns already differed at exchange 2" in contrast.pairs_text([call("P-013", 1, True), lost])


def test_no_pair_without_the_same_package_and_price():
    cheaper = call("P-013", 2, False)
    cheaper["transcript"][2:4] = quote(extras="", fee=55)  # the lost call quoted another package
    assert contrast.pairs([call("P-013", 1, True), cheaper]) == []
    assert contrast.pairs_text([call("P-013", 1, True), call("P-013", 3, True)]) == ""  # sold twice, never lost


def test_only_practice_buyers_reach_the_diagnosis(monkeypatch):
    """The overfitting guard: the same won and lost calls under a Check or an Exam buyer give nothing."""
    monkeypatch.setitem(score.EXAM_BUYERS, "X-01", {"needs": score.parse_needs(PERSONA)})  # so X-01 would make a pair
    hidden = [call(code, rep, rep == 1) for code in ("P-006", "H-01", "X-01") for rep in (1, 2)]
    assert all(score.score_run(r)["sale"] == (r["rep"] == 1) for r in hidden)  # each would pair if it were let in
    assert {score.group_of(r["test_code"]) for r in hidden} == {"check", "exam"}
    assert contrast.only_practice(hidden) == [] and contrast.pairs(hidden) == [] and contrast.pairs_text(hidden) == ""
    text = contrast.pairs_text(hidden + [call("P-013", 1, True), call("P-013", 2, False)])
    assert "P-013" in text and not any(code in text for code in ("P-006", "H-01", "X-"))
    assert {p["buyer"] for p in contrast.pairs(hidden + [call("P-013", 1, True), call("P-013", 2, False)])} == {"P-013"}


def test_saved_calls_are_read_for_practice_buyers_only(tmp_path, monkeypatch):
    monkeypatch.setattr(measure, "RUNS", tmp_path)
    (tmp_path / "live").mkdir()
    for code in ("P-013", "P-006", "H-01", "X-01"):
        for rep in (1, 2):
            (tmp_path / "live" / f"{code}_r{rep}.json").write_text(json.dumps(call(code, rep, rep == 1)))
    assert {r["test_code"] for r in contrast.practice_calls(["live", "no-such-label"])} == {"P-013"}
    text = contrast.for_diagnosis(["live"])
    assert "### P-013" in text and not any(code in text for code in ("P-006", "H-01", "X-01"))


def test_at_most_four_pairs_most_eur_at_stake_first():
    raws = []
    for i, code in enumerate(score.SPLIT["practice"][:6]):
        raws += [call(code, 1, True)] + [call(code, 2 + k, False) for k in range(i + 1)]  # buyer i lost i + 1 calls
    found = contrast.pairs(raws)
    assert len(found) == 4 and [p["lost_calls"] for p in found] == [6, 5, 4, 3]
    assert found[0]["at_stake"] == 6 * 780.0


def test_a_call_that_broke_is_not_a_lost_call():
    broke = call("P-013", 2, False)
    broke["meta"]["status"] = "error"
    assert contrast.pairs([call("P-013", 1, True), broke]) == []


def test_money_left_per_buyer_most_eur_first_with_the_main_reason_of_the_lost_calls(monkeypatch):
    monkeypatch.setitem(score.PLANS["FIB_600_2"], "monthly", 55)  # the morning's catalog, as in these calls
    raws = [call("P-013", 1, True), call("P-013", 2, False), call("P-013", 3, False),  # sells 1 of 3
            call("P-002", 1, False), call("P-002", 2, False),                           # never sells
            call("P-016", 1, True)]                                                     # always sells, at the ceiling
    rows = contrast.money_left(raws)
    assert [r["buyer"] for r in rows] == ["P-002", "P-013", "P-016"]
    assert rows[0] == {"buyer": "P-002", "ceiling": 780.0, "can_pay": 780.0, "package": "FIB_600_2 + TV_PACK", "earned": 0.0,
                       "left": 780.0, "sales": 0, "calls": 2, "main_loss": ("no_order", 2), "lost": 2,
                       "below_budget": {"sales": 0, "eur_per_call": 0.0}, "setup_waived": {"sales": 0, "eur_per_call": 0.0}}
    assert (rows[1]["earned"], rows[1]["left"], rows[1]["sales"], rows[1]["calls"]) == (260.0, 520.0, 1, 3)
    text = contrast.money_text(raws)
    assert "P-002 | 780 | 780 FIB_600_2 + TV_PACK | 0 | 0/2 | 780 | no_order (2 of 2 lost)" in text
    assert "P-013 | 780 | 780 FIB_600_2 + TV_PACK | 260 | 1/3 | 520 | no_order (2 of 2 lost)" in text
    assert "1 other buyers, 0 EUR left: P-016" in text and "1300 EUR left per rep" in text
    assert "sold below the budget (" not in text  # the budget of 66 leaves no room above the 65 EUR package


def test_a_sale_below_what_the_budget_allows_is_money_left_and_named_with_its_eur():
    """Budget 35, 300 Mb: the mesh (5) fits on top of FIB_300 (29), so a sale at 29 leaves 12 x 5 = 60 EUR."""
    raws = [call("P-013", 1, True, **FIBER_300), call("P-013", 2, True, **FIBER_300),    # always sells, at 29
            call("P-002", 1, True, **FIBER_300), call("P-002", 2, False, **FIBER_300)]   # sells 1 of 2, at 29
    for r in raws:
        r["persona"] = "What you need: fiber of at least 300 Mb. Your budget: at most 35 EUR per month."
    rows = {r["buyer"]: r for r in contrast.money_left(raws)}
    assert (rows["P-013"]["ceiling"], rows["P-013"]["can_pay"], rows["P-013"]["left"]) == (348.0, 408.0, 60.0)
    assert rows["P-013"]["below_budget"] == {"sales": 2, "eur_per_call": 60.0}
    text = contrast.money_text(raws)
    assert "P-013 | 348 | 408 FIB_300 + MESH | 348 | 2/2 | 60 | sold below the budget (2 of 2 sales, 60 EUR per call)" in text
    assert ("P-002 | 348 | 408 FIB_300 + MESH | 174 | 1/2 | 234 | "
            "no_order (1 of 1 lost) · sold below the budget (1 of 1 sales, 30 EUR per call)") in text
    assert "setup fee waived" not in text.split("\n", 2)[2]  # FIB_300 has no setup fee to waive
    assert "294 EUR left per rep" in text and "accepts; never by adding what the buyer refused" in loop.DIAG_PROMPT.read_text()


def test_a_waived_setup_fee_is_named_apart_from_a_package_below_the_budget():
    """1 Gb, 2 unlimited lines, budget 74: the mesh fits (74 x 12 + 49 = 937). Sold FIB_1G_2 at 69 with the setup fee waived."""
    won = call("P-012", 1, True, plan="FIB_1G_2", extras="", fee=69)
    won["persona"] = "What you need: fiber of at least 1 Gb, 2 mobile lines with unlimited data. Your budget: at most 74 EUR per month."
    won["transcript"][-2]["tool_calls"][0]["args"]["setup_waived"] = "true"
    assert score.score_run(won)["eur"] == 12 * 69
    (row,) = contrast.money_left([won])
    assert (row["can_pay"], row["package"], row["left"]) == (937.0, "FIB_1G_2 + MESH", 109.0)
    assert row["below_budget"] == {"sales": 1, "eur_per_call": 60.0} and row["setup_waived"] == {"sales": 1, "eur_per_call": 49.0}
    assert ("| 109 | sold below the budget (1 of 1 sales, 60 EUR per call) · setup fee waived (1 of 1 sales, 49 EUR per call)"
            in contrast.money_text([won]))


def test_the_money_table_holds_practice_buyers_only_and_stays_under_20_lines(monkeypatch):
    monkeypatch.setitem(score.EXAM_BUYERS, "X-01", {"needs": score.parse_needs(PERSONA)})
    hidden = [call(code, 1, False) for code in ("P-006", "P-008", "H-01", "H-16", "X-01")]
    assert contrast.money_left(hidden) == [] and contrast.money_text(hidden) == ""
    text = contrast.money_text(hidden + [call(code, 1, False) for code in score.SPLIT["practice"]])
    assert len(text.splitlines()) < 20
    assert not any(code in text for code in ("P-006", "P-008", "H-01", "H-16", "X-"))
    assert all(code in text for code in score.SPLIT["practice"])


def refused(code, rep, correction="I should have waited for a clear yes.", reason="The buyer only asked a question.", **offer):
    """A call whose order the platform's auditor failed on the Northstar: it earns nothing."""
    raw = call(code, rep, True, **offer)
    raw["meta"]["audit_remarks"] = [
        {"northstar_name": "Tone", "grade": "failed", "correction": "another Northstar", "correction_reason": "not ours"},
        {"northstar_name": "Order only after an explicit yes, with the quoted price", "grade": "failed",
         "correction": correction, "correction_reason": reason}]
    return raw


def test_the_auditors_correction_and_reason_reach_the_diagnosis_for_orders_that_did_not_count():
    raws = [refused("P-013", 1), call("P-013", 2, True), call("P-013", 3, False)]
    assert score.score_run(raws[0])["reason"] == "northstar_failed"
    text = contrast.auditor_text(raws)
    assert "orders that did not count: 1 of 3 calls." in text
    assert ("### P-013 r1 (live) · lost: northstar_failed · order FIB_600_2 + TV_PACK at 65 EUR/month, 780 EUR · auditor's grade: failed\n"
            "correction: I should have waited for a clear yes.\nreason: The buyer only asked a question.") in text
    assert "another Northstar" not in text and "not ours" not in text  # only the remark on the order's Northstar


def test_an_order_the_auditor_passed_but_the_scorer_refused_shows_the_grade_and_no_correction():
    over = call("P-013", 1, True, fee=70, extras="TV_PACK,MESH")  # over the budget of 66
    over["meta"]["audit_remarks"] = [{"northstar_name": "Order only after an explicit yes, with the quoted price",
                                      "grade": "passed", "correction": None, "correction_reason": "The buyer said yes to 70."}]
    bare = call("P-002", 1, True, fee=70, extras="TV_PACK,MESH")  # the auditor left nothing
    assert [score.score_run(r)["reason"] for r in (over, bare)] == ["over_budget", "over_budget"]
    text = contrast.auditor_text([over, bare])
    assert "lost: over_budget · order FIB_600_2 + TV_PACK + MESH at 70 EUR/month, 840 EUR · auditor's grade: passed\ncorrection: none\nreason: The buyer said yes to 70." in text
    assert "auditor's grade: none\ncorrection: none\nreason: none" in text


def test_the_auditors_words_are_cut_to_300_characters_and_six_calls_most_eur_first():
    long = "word " * 200
    codes = score.SPLIT["practice"][:8]
    raws = [refused(code, 1, correction=long, reason=long, **FIBER_300) for code in codes[:7]] + [refused(codes[7], 1)]
    found = contrast.uncounted_orders(raws)
    assert len(found) == 8 and found[0]["call"] == f"{codes[7]} r1" and found[0]["eur"] == 780.0  # 65 a month before 29
    text = contrast.auditor_text(raws)
    assert "orders that did not count: 8 of 8 calls; the 6 worth the most EUR shown." in text
    assert text.count("\n### ") == 6 and text.index(f"### {codes[7]} r1") < text.index(f"### {codes[0]} r1")
    cut = [line for line in text.splitlines() if line.startswith(("correction: word", "reason: word"))]
    assert len(cut) == 10 and all(len(line) <= len("correction: ") + 300 + len(" [...]") and line.endswith("word [...]") for line in cut)


def test_without_such_a_call_the_section_says_so_in_one_line():
    text = contrast.auditor_text([call("P-013", 1, True), call("P-013", 2, False)])
    assert text.splitlines()[1:] == ["orders that did not count: 0 of 2 calls",
                                     "The live agent has no such call: every order it placed counted as a sale."]
    assert contrast.auditor_text([]) == ""


def test_the_auditors_words_come_from_practice_buyers_only(tmp_path, monkeypatch):
    """The overfitting guard: a refused order of a Check or an Exam buyer never reaches the diagnosis."""
    monkeypatch.setitem(score.EXAM_BUYERS, "X-01", {"needs": score.parse_needs(PERSONA)})
    hidden = [refused(code, 1, correction=f"secret of {code}", reason=f"secret of {code}") for code in ("P-006", "P-008", "H-01", "X-01")]
    assert all(score.score_run(r)["reason"] == "northstar_failed" for r in hidden)  # each would be shown if it were let in
    assert contrast.uncounted_orders(hidden) == [] and contrast.auditor_text(hidden) == ""
    text = contrast.auditor_text(hidden + [refused("P-013", 1)])
    assert "orders that did not count: 1 of 1 calls." in text and "### P-013 r1" in text
    assert not any(word in text for word in ("P-006", "P-008", "H-01", "X-", "secret"))
    monkeypatch.setattr(measure, "RUNS", tmp_path)
    (tmp_path / "live").mkdir()
    for r in hidden + [refused("P-013", 1)]:
        (tmp_path / "live" / f"{r['test_code']}_r1.json").write_text(json.dumps(r))
    ctx = contrast.for_diagnosis(["live"])
    assert "## Orders that did not count" in ctx and "### P-013 r1 (live)" in ctx and "secret" not in ctx
    assert "Orders that did not count (a section below)" in loop.DIAG_PROMPT.read_text()


def test_a_broken_audit_remark_leaves_only_that_section_out(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(measure, "RUNS", tmp_path)
    (tmp_path / "live").mkdir()
    (tmp_path / "live" / "P-013_r1.json").write_text(json.dumps(call("P-013", 1, True)))
    monkeypatch.setattr(score, "northstar_remark", lambda meta: 1 / 0)
    monkeypatch.setattr(score, "northstar_passed", lambda meta: True)
    text = contrast.for_diagnosis(["live"])
    assert text.startswith("## Money left") and "Orders that did not count" in text  # no order was refused: the remark is not read
    (tmp_path / "live" / "P-013_r2.json").write_text(json.dumps(call("P-013", 2, True, fee=70, extras="TV_PACK,MESH")))
    text = contrast.for_diagnosis(["live"])
    assert text.startswith("## Money left") and "Orders that did not count" not in text
    assert "diagnosis input 'orders that did not count' left out: ZeroDivisionError" in capsys.readouterr().out


def test_a_failing_input_never_stops_the_round(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(measure, "RUNS", tmp_path)
    (tmp_path / "live").mkdir()
    (tmp_path / "live" / "P-013_r1.json").write_text(json.dumps(call("P-013", 1, True)))
    monkeypatch.setitem(contrast.SECTIONS, "won and lost pairs", lambda raws: 1 / 0)
    assert contrast.for_diagnosis(["live"]).startswith("## Money left")  # the other input still arrives
    assert "diagnosis input 'won and lost pairs' left out: ZeroDivisionError" in capsys.readouterr().out
    (tmp_path / "live" / "P-013_r2.json").write_text("{ half a file")
    assert contrast.for_diagnosis(["live"]) == ""
    assert "could not read the saved calls" in capsys.readouterr().out


def test_the_diagnosis_context_carries_the_pairs_of_the_live_agent(tmp_path, monkeypatch):
    monkeypatch.setattr(measure, "RUNS", tmp_path)
    monkeypatch.setitem(score.PLANS["FIB_600_2"], "monthly", 55)  # the morning's catalog, as in these calls
    for label, rep, won in (("deployed", 1, True), ("v9-control", 1, False), ("old-agent", 1, False)):
        (tmp_path / label).mkdir()
        (tmp_path / label / f"P-013_r{rep}.json").write_text(json.dumps(call("P-013", rep, won, label)))
    monkeypatch.setattr(loop, "evidence", lambda label: "(runs)")
    st = {"deployed_label": "deployed", "control_labels": ["v9-control"], "tried": []}
    agent = loop.hrctl.read_agent()
    ctx = loop.context(st, agent, {"label": "deployed", "totals": {}}, "(tools)")
    assert "WON 780 EUR (deployed r1)" in ctx and "LOST, no_order (v9-control r1)" in ctx and "old-agent" not in ctx
    assert "P-013 | 780 | 780 FIB_600_2 + TV_PACK | 390 | 1/2 | 390 | no_order (1 of 1 lost)" in ctx  # 2 calls of the live agent, not the old one's
    assert "seen in a won and a lost call of the same buyer" in loop.DIAG_PROMPT.read_text()


def test_the_idea_written_for_claude_is_offered_only_while_a_claude_model_plays_pablo(tmp_path, monkeypatch):
    monkeypatch.setattr(loop, "IDEAS", tmp_path / "ideas.json")
    (tmp_path / "ideas.json").write_text(json.dumps(
        [{"id": i, "kind": "pablo", "idea": f"idea {i}", "status": "open"} for i in ("R6", "R1", "R2", "R3", "A1", "R7")]))
    offered = lambda: [line.split()[1] for line in loop.open_ideas().splitlines()]  # noqa: E731
    monkeypatch.setitem(loop.CONFIG, "targets", {k: v for k, v in loop.CONFIG["targets"].items() if k != "model"})
    assert offered() == ["R6", "R1", "R2", "R3", "A1"]  # the starting model is not Claude
    monkeypatch.setitem(loop.CONFIG["targets"], "model", "gpt-5.6-terra")
    assert "R7" not in offered()
    monkeypatch.setitem(loop.CONFIG["targets"], "model", "claude-sonnet-5-5")
    assert offered() == ["R6", "R1", "R2", "R3", "A1", "R7"]  # the order of the file is kept: R6, R1, R2, R3 first


def test_a_call_is_valued_with_the_catalog_of_its_time():
    morning = call("P-013", 1, True)  # 55 + 10 = 65 EUR, made before the market update of 13:40
    assert score.score_run(morning)["eur"] == 780.0
    after = call("P-013", 2, True, fee=59)  # 49 + 10 = 59 EUR since the update
    after["meta"]["created_at"] = "2026-11-28T13:00:00Z"
    assert score.score_run(after)["eur"] == 708.0
    stale = call("P-013", 3, True)  # the morning's price quoted after the update
    stale["meta"]["created_at"] = "2026-11-28T13:00:00Z"
    assert score.score_run(stale)["reason"] == "price_mismatch"
