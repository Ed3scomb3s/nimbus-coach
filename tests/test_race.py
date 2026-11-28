"""The race decisions: heat 1 cut, keep / drop / unclear with standard errors, history for the demo."""
import pytest

import json

from coach import loop, scorecard


def summ(race_eur, check_eur, target_yes, n=30, penalties=0, practice_rates=None, clean_yes=None):
    """A minimal summary: per-rep EUR for race and check, a target check (b_needs_first) answered n times,
    and optionally g_clean_order with clean_yes of 40."""
    sc = {g: {k: {"yes": 0, "no": 0, "na": 0, "rate": None} for k in scorecard.CHECKS} for g in ("race", "practice")}
    sc["race"]["b_needs_first"] = {"yes": target_yes, "no": n - target_yes, "na": 0, "rate": target_yes / n}
    if clean_yes is not None:
        sc["race"]["g_clean_order"] = {"yes": clean_yes, "no": 40 - clean_yes, "na": 0, "rate": clean_yes / 40}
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


def test_experiment_keeps_only_a_clear_eur_gain():
    up = summ([7500, 7700, 7300], [2100, 2300, 1900], 3)
    assert loop.decide_experiment(BASE, up)[0] == "keep"
    small = summ([6200, 6700, 5700], [2000, 2200, 1800], 3)
    assert loop.decide_experiment(BASE, small)[0] == "unclear"
    assert loop.decide_experiment(BASE, small, final=True)[0] == "drop"
    check_down = summ([7500, 7700, 7300], [1000, 1100, 900], 3)
    assert loop.decide_experiment(BASE, check_down)[0] == "drop"


def test_candidates_fill_one_heat1_batch():
    assert loop.n_candidates() == min(loop.RACE["max_candidates"], loop.measure.MAX_PARALLEL // (loop.RACE["heat1_reps"] * 14))


def test_close_question_settles_and_sets_target(tmp_path, monkeypatch):
    q = json.loads(loop.QUESTIONS.read_text())
    cfg = json.loads(loop.CONFIG_FILE.read_text())
    monkeypatch.setattr(loop, "QUESTIONS", tmp_path / "q.json")
    monkeypatch.setattr(loop, "CONFIG_FILE", tmp_path / "c.json")
    monkeypatch.setattr(loop, "CONFIG", json.loads(json.dumps(cfg)))
    (tmp_path / "q.json").write_text(json.dumps(q))
    (tmp_path / "c.json").write_text(json.dumps(cfg))
    win = {"variant": {"value": 150}, "status": "deployed", "after": summ([7000], [2000], 3)}
    lose = {"variant": {"value": 600}, "status": "out in heat 1", "summary": summ([5000], [2000], 3)}
    q1 = next(x for x in q if x["id"] == "q1")
    loop.close_question(q1, [win, lose], win, dry_run=False)
    assert next(x for x in json.loads((tmp_path / "q.json").read_text()) if x["id"] == "q1")["status"] == "settled"
    assert json.loads((tmp_path / "c.json").read_text())["targets"]["prompt_words"] == 150
    assert loop.open_question()["id"] == "q7"  # the model race goes first


def test_spend_guard(tmp_path, monkeypatch):
    from coach import spend
    monkeypatch.setattr(spend, "LOG", tmp_path / "s.jsonl")
    monkeypatch.setattr(spend, "ROOT", tmp_path)
    spend.add(1.5, "x")
    assert spend.over_budget() is None
    spend.add(spend.CONFIG["budget_usd"], "y")
    assert "budget" in spend.over_budget() and (tmp_path / "ALERT").exists()
    assert round(spend.judge_cost({"input_tokens": 1_000_000, "output_tokens": 0}), 6) == spend.CONFIG["judge_usd_per_mtok"]["input"]


def test_a_fallen_check_blocks_or_delays_the_keep():
    base = summ([6000, 6500, 5500], [2000, 2200, 1800], 3, clean_yes=36)
    good = [6600, 6400, 6200], [2100, 2300, 1900]
    status, why = loop.decide(base, summ(*good, 24, clean_yes=24), "b_needs_first")   # 90 % -> 60 %: > 2 SE
    assert status == "drop" and "g_clean_order fell" in why
    assert loop.decide(base, summ(*good, 24, clean_yes=32), "b_needs_first")[0] == "unclear"   # 90 % -> 80 %: 1-2 SE
    assert loop.decide(base, summ(*good, 24, clean_yes=32), "b_needs_first", final=True)[0] == "drop"
    assert loop.decide(base, summ(*good, 24, clean_yes=35), "b_needs_first")[0] == "keep"


def test_seeded_lane_refused_when_the_branch_changes_more(monkeypatch):
    agent = loop.hrctl.read_agent()
    q = {"id": "q1"}
    seed = {"value": 788, "branch_id": "b", "source": "a teammate"}
    monkeypatch.setattr(loop.hrctl, "seed_problems", lambda b: "changes more than prompt: node Webhook modified")
    monkeypatch.setattr(loop.hrctl, "branch_agent", lambda b: dict(agent, prompt="You are Pablo from Nimbus. Ask needs first, quote with price_quote, ask for the decision.\n"))
    c = loop.seeded_lane(seed, agent, "v3d", q)
    assert c["status"] == "refused" and "Webhook" in c["reason"] and c["seeded"]
    monkeypatch.setattr(loop.hrctl, "seed_problems", lambda b: None)
    c = loop.seeded_lane(seed, agent, "v3d", q)
    assert c["status"] == "", c["reason"]
    assert c["branch_id"] == "b" and "a teammate" in c["spec"]["change_summary"]


def test_timing_from_timestamps():
    raw = {"meta": {"started_at": "2026-11-28T10:00:00Z", "completed_at": "2026-11-28T10:00:40Z"},
           "transcript": [{"role": "assistant", "content": "Hi", "timestamp": "2026-11-28T10:00:01Z"},
                          {"role": "user", "content": "Hello", "timestamp": "2026-11-28T10:00:02Z"},
                          {"role": "assistant", "content": "", "tool_calls": [{}], "timestamp": "2026-11-28T10:00:03Z"},
                          {"role": "assistant", "content": "29 EUR", "timestamp": "2026-11-28T10:00:06Z"}]}
    t = loop.measure.timing([raw])
    assert t["reply_s_median"] == 4.0 and t["run_s_median"] == 40.0 and t["replies"] == 1


def test_ideas_marked_tried(tmp_path, monkeypatch):
    monkeypatch.setattr(loop, "IDEAS", tmp_path / "i.json")
    (tmp_path / "i.json").write_text(json.dumps([{"id": "i1", "idea": "x", "kind": "pablo", "status": "open"}, {"id": "i2", "idea": "y", "kind": "pablo", "status": "open"},
                                              {"id": "m1", "idea": "z", "kind": "measurement", "status": "open"}]))
    assert "i1" in loop.open_ideas() and "m1" not in loop.open_ideas()
    loop.mark_ideas([{"spec": {"idea_id": "i1"}, "status": "rolled back"}], "v3")
    assert "i1" not in loop.open_ideas() and "i2" in loop.open_ideas()


def test_run_one_creates_its_folder(tmp_path, monkeypatch):
    def stop(*a, **k):
        raise RuntimeError("stop before any platform call")
    monkeypatch.setattr(loop.measure.hr, "call", stop)
    out = tmp_path / "new" / "folder"
    with pytest.raises(RuntimeError):
        loop.measure.run_one({"code": "P-001", "id": "x"}, "b", 1, out)
    assert out.is_dir()


def test_a_lane_whose_calls_fail_is_dropped_not_scored():
    c = {"id": "v3a", "status": "", "summary": {"runs_total": 28, "failed_runs": 9}}
    assert loop.drop_failed(c) and c["status"].startswith("dropped") and "not counted as lost sales" in c["reason"]
    ok = {"id": "v3b", "status": "", "summary": {"runs_total": 28, "failed_runs": 1}}
    assert not loop.drop_failed(ok) and ok["status"] == ""
    assert loop.measure.failed({"transcript": [], "meta": {"status": "completed"}})
    assert loop.measure.failed({"transcript": [{"role": "assistant"}], "meta": {"status": "timed_out"}})
    assert not loop.measure.failed({"transcript": [{"role": "assistant"}], "meta": {"status": "completed"}})
