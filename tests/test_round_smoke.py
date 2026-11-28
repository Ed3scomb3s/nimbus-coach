"""A whole round end to end (experiment and normal) with HappyRobot, Claude and git stubbed: catches crashes in the race code."""
import json

import pytest

from coach import loop
from tests.test_race import summ


@pytest.fixture
def stubbed(tmp_path, monkeypatch):
    agent = loop.hrctl.read_agent()
    short = "You are Pablo from Nimbus Telecom. Ask what the buyer needs first. Quote with price_quote. Ask for the decision.\n"
    calls = {"pushed": [], "shipped": []}
    qs = json.loads(loop.QUESTIONS.read_text())  # the tests race q7 as it was before round v3 settled it
    for q in qs:
        if q["id"] == "q7":
            q.update(status="open", answer=None, evidence=None)
            for v in q["variants"]:
                v.pop("raced", None)
    qs.sort(key=lambda q: q["id"] != "q7")
    questions = json.dumps(qs)
    monkeypatch.setattr(loop, "ITER", tmp_path / "iterations")
    monkeypatch.setattr(loop.measure, "RUNS", tmp_path / "runs")  # clear_leftovers must never touch real runs
    monkeypatch.setattr(loop, "STATE", tmp_path / "state.json")
    monkeypatch.setattr(loop, "QUESTIONS", tmp_path / "q.json")
    monkeypatch.setattr(loop, "IDEAS", tmp_path / "ideas.json")
    cfg = loop.CONFIG_FILE.read_text()
    monkeypatch.setattr(loop, "CONFIG_FILE", tmp_path / "config.json")
    (tmp_path / "config.json").write_text(cfg)
    monkeypatch.setattr(loop, "CONFIG", json.loads(cfg))
    monkeypatch.setattr(loop.hrctl, "write_agent", lambda a: calls.setdefault("written", a))
    monkeypatch.setattr(loop, "NO_DEPLOY_AFTER", "23:59")
    (tmp_path / "q.json").write_text(questions)
    (tmp_path / "ideas.json").write_text("[]")
    monkeypatch.setattr(loop.hrctl, "read_agent", lambda *a: dict(agent))
    monkeypatch.setattr(loop.hrctl, "tool_reality", lambda *a: "price_quote: SQL ...")
    monkeypatch.setattr(loop.hrctl, "dev_head", lambda: calls.get("head", "head-1"))
    monkeypatch.setattr(loop.hrctl, "fresh_branch", lambda name: (name, f"id-{name}"))
    monkeypatch.setattr(loop.hrctl, "push_agent", lambda b, a, base=None: calls["pushed"].append(b) or ["prompt"])
    monkeypatch.setattr(loop.hrctl, "commit", lambda b, m: None)
    monkeypatch.setattr(loop.hrctl, "ship", lambda *a: calls["shipped"].append(a) or {})
    monkeypatch.setattr(loop, "git_commit_push", lambda m: None)
    monkeypatch.setattr(loop, "prepend_changelog", lambda t: None)
    monkeypatch.setattr(loop, "save_state", lambda st: None)
    monkeypatch.setattr(loop, "record_history", lambda *a: None)
    monkeypatch.setattr(loop, "evidence", lambda label: "(runs)")
    monkeypatch.setattr(loop.measure, "summary_md", lambda s, run_ids=False: "(table)")
    base = summ([6000, 6500, 5500], [2000, 2200, 1800], 3, practice_rates={"b_needs_first": 0.1})
    monkeypatch.setattr(loop, "deployed_measurement", lambda st, reps: base)
    monkeypatch.setattr(loop, "comparable", lambda b, a: (b, a))
    broken = dict(summ([0, 0, 0], [0, 0, 0], 0), runs_total=28, failed_runs=28)
    good = summ([7600, 7700, 7400], [2600, 2700, 2500], 24, practice_rates={"b_needs_first": 0.9})

    reps_of = {}

    def measure_all(cands, reps, which, cut=None):
        calls.setdefault("cuts", []).append(cut is not None)
        for c in cands:
            calls.setdefault("first_reps", []).append((c["id"], c.get("first_rep", 1)))
            calls.setdefault("measured", []).append((c["id"], c.get("reps") or reps, which))
            reps_of[c["label"]] = c.get("reps") or reps
            c["summary"] = dict(base if c.get("control") else broken if "haiku" in c["label"] else good, label=c["label"])
    monkeypatch.setattr(loop, "measure_all", measure_all)
    monkeypatch.setattr(loop.measure, "list_tests", lambda b: [{"code": c, "id": c} for c in ("P-001", "H-03", "P-005")])

    def run_jobs(jobs, branch_id, outdir, parallel=0):  # gemini stays silent after its opening, like in round v3
        calls.setdefault("preflight", []).append(outdir.name)
        talk = [{"role": "assistant", "content": "Hi"}, {"role": "user", "content": "Hi"}]
        if "gemini" not in outdir.name:
            talk.append({"role": "assistant", "content": "What do you need?"})
        return [{"transcript": talk, "meta": {"status": "completed"}} for _ in jobs]
    monkeypatch.setattr(loop.measure, "run_jobs", run_jobs)
    monkeypatch.setattr(loop.measure, "load_summary", lambda label: base)

    def fake_calls(label, after=0):  # 35 buyers; control sells 30 % of calls, a lane 80 %; a "lucky" lane 100 % in heat 1, then 30 %
        n = reps_of.get(label, 0)

        def rate(k):
            if label.endswith("-control"):
                return 0.3
            if any(x in label for x in calls.get("lucky", ())):
                return 1.0 if k < 2 else 0.3
            return 0.8
        return {f"P-{i:03d}": [{"eur": 600.0 if (k + i) % 10 < rate(k) * 10 else 0.0, "sale": (k + i) % 10 < rate(k) * 10,
                                "penalty": False, "bad": False, "persona": "x"} for k in range(after, n)] for i in range(35)}
    monkeypatch.setattr(loop, "load_raws", fake_calls)
    monkeypatch.setattr(loop.rule, "calls", lambda raws: raws)
    monkeypatch.setattr(loop.measure, "orders_note", lambda raws: calls.get("orders_note", ""))
    monkeypatch.setattr(loop.rule, "ceiling_of", lambda persona: 600.0)

    def ask(prompt):
        calls.setdefault("asked", []).append(prompt[:60])
        if "experiment on one question" in prompt:
            return {"prompt": short, "tools": agent["tools"], "initial_message": agent["initial_message"],
                    "change_summary": "shorter", "evidence": "P-001 r1"}
        return {"diagnosis": "d", "candidates": [
            {"target_check": "b_needs_first", "evidence": "e", "slug": "needs", "change_summary": "c",
             "change": {"kind": "prompt", "target": "", "new_text": short}}]}
    monkeypatch.setattr(loop, "ask_claude", ask)
    return calls


def test_mixed_round_takes_two_question_lanes_and_fills_with_diagnosis(stubbed):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 0}
    loop.race(st, dry_run=True, mode="auto")
    assert len(stubbed["pushed"]) == 3 and not stubbed["shipped"]  # q7 sonnet + opus (max_question_lanes 2) + 1 diagnosis lane
    assert any("sonnet" in b for b in stubbed["pushed"]) and any("opus" in b for b in stubbed["pushed"])
    m = stubbed["measured"]
    heat1 = m[:4]
    assert {r for i, r, _ in heat1 if not i.endswith("0")} == {2} and [r for i, r, _ in heat1 if i.endswith("0")] == [6]
    assert all(w == "race" for _, _, w in m)  # every heat on all 35 buyers
    assert len(stubbed["preflight"]) == 2  # model lanes only
    assert len(m[4:]) == 4  # both model lanes, the diagnosis lane, the control


def test_runner_ups_take_the_room_left_by_the_question(stubbed):
    spec = {"target_check": "b_needs_first", "evidence": "e", "slug": "ru", "change_summary": "c",
            "change": {"kind": "prompt", "target": "", "new_text": "You are Pablo. Ask needs first. Quote with price_quote.\n"}}
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 3, "runner_ups": [spec, dict(spec, slug="ru2")]}
    loop.race(st, dry_run=True, mode="auto")
    assert len(stubbed["pushed"]) == 5  # 2 q7 lanes + 2 runner-ups + 1 diagnosis lane (the stub proposes one)
    assert any(b.endswith("-ru") for b in stubbed["pushed"]) and any(b.endswith("-ru2") for b in stubbed["pushed"])


def test_question_continues_two_lanes_at_a_time(stubbed, tmp_path, monkeypatch):
    monkeypatch.setattr(loop.hrctl, "ship", lambda *a: (_ for _ in ()).throw(AssertionError("no ship")))
    stubbed["lucky"] = ["q7", "needs"]  # nothing really beats the current agent
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 0}
    st = loop.race(st, dry_run=False, mode="auto")
    q7 = json.loads((tmp_path / "q.json").read_text())[0]
    assert q7["status"] == "open" and [bool(v.get("raced")) for v in q7["variants"]] == [True, True, False, False, False]
    stubbed["pushed"].clear()
    loop.race(st, dry_run=True, mode="auto")
    assert any("haiku" in b for b in stubbed["pushed"]) and any("gpt-6-1-sol" in b for b in stubbed["pushed"])


def test_normal_round_runs_end_to_end(stubbed):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 1}
    loop.race(st, dry_run=True, mode="normal")
    assert len(stubbed["pushed"]) == 1 and not stubbed["shipped"]


def test_real_model_round_ships_one_and_settles_q7(stubbed, tmp_path):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 0}
    st = loop.race(st, dry_run=False, mode="auto")
    assert len(stubbed["shipped"]) == 1 and st["version"] == 3 and st["rounds"] == 1
    q7 = json.loads((tmp_path / "q.json").read_text())[0]
    assert q7["id"] == "q7" and q7["status"] == "settled"
    assert json.loads((tmp_path / "config.json").read_text())["targets"]["model"] == "claude-sonnet-5-5"
    assert [r["slug"] for r in st["runner_ups"]] == ["needs"]  # the diagnosis lane passed too; model lanes are not runner-ups


def test_question_stays_open_when_another_lane_wins():
    q = {"id": "q8"}
    lane = {"variant": {"value": "gpt-5.6-terra"}, "status": "not merged", "summary": None}
    assert "stays open" in loop.close_question(q, [lane], {"id": "v4f"}, dry_run=True)


def test_a_lane_lucky_in_heat_1_is_not_kept_on_its_nomination_calls(stubbed):
    """Best of six on 2 reps, then judged again on those same calls: the hole the RULE.md review found."""
    stubbed["lucky"] = ["needs"]
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 1}
    st = loop.race(st, dry_run=False, mode="normal")
    assert not stubbed["shipped"]
    lane = [t for t in st["tried"] if t["change_summary"] == "c"][0]
    assert lane["outcome"] == "dropped" and "nominated at z +" in lane["result"] and "fresh: z" in lane["result"]


def test_a_kept_lane_shows_nomination_and_fresh_calls(stubbed):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 1}
    st = loop.race(st, dry_run=False, mode="normal")
    r = st["tried"][0]["result"]
    assert stubbed["shipped"] and r.startswith("nominated at z +") and "(70 vs 210 calls)" in r
    assert "fresh: z +" in r and "140 calls vs 140 control calls" in r  # reps 3-6 of the lane vs reps 7-10 of the control


def test_a_model_that_fails_preflight_gets_no_lane_and_the_log_says_so(stubbed, monkeypatch):
    monkeypatch.setitem(loop.RACE, "max_question_lanes", 5)
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 0}
    st = loop.race(st, dry_run=True, mode="experiment")
    gem = [t for t in st["tried"] if "gemini" in t["change_summary"]][0]
    assert gem["outcome"] == "no lane: model failed preflight" and "3 of 3 calls" in gem["result"]


def test_only_heat_1_may_stop_waiting_and_heat_2_asks_only_new_reps(stubbed):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 1}
    loop.race(st, dry_run=True, mode="normal")
    assert stubbed["cuts"][0] is True and not any(stubbed["cuts"][1:])  # deciding heats wait for every call
    heat2 = {i[-1]: r for i, r in stubbed["first_reps"][2:4]}
    assert heat2 == {"a": 3, "0": 7}  # lane reps 3-6, control 7-10: nothing from heat 1 is asked again


def test_the_next_diagnosis_is_written_during_the_deciding_heat_and_used_once(stubbed, tmp_path):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 1}
    stubbed["lucky"] = ["needs"]  # nominated, then dropped: nothing deployed, the live commit stays
    st = loop.race(st, dry_run=False, mode="normal")
    saved = json.loads((tmp_path / "runs" / "early_diagnosis.json").read_text())
    assert saved["head"] == "head-1" and saved["round"] == "v3" and saved["diag"]["candidates"]
    asked = len(stubbed["asked"])
    stubbed.pop("lucky")
    loop.race(st, dry_run=False, mode="normal")
    diag_asks = [a for a in stubbed["asked"][asked:] if "experiment on one question" not in a]
    assert len(diag_asks) == 1  # only the next early diagnosis: the round itself used the saved one
    assert (tmp_path / "runs" / "early_diagnosis.used.json").exists()


def test_an_early_diagnosis_is_not_used_if_the_live_agent_changed_or_it_is_old(stubbed, tmp_path, monkeypatch):
    path = tmp_path / "runs" / "early_diagnosis.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    monkeypatch.setattr(loop, "log", lambda m: lines.append(m))
    path.write_text(json.dumps({"at": loop.time.time(), "head": "head-0", "round": "v3", "diag": {"candidates": [1]}}))
    assert loop.take_early() is None and "live agent changed" in lines[-1]
    path.write_text(json.dumps({"at": loop.time.time() - 21 * 60, "head": "head-1", "round": "v3", "diag": {"candidates": [1]}}))
    assert loop.take_early() is None and "21 min old" in lines[-1]
    assert loop.take_early() is None and lines[-1].startswith("no early diagnosis saved")
    path.write_text(json.dumps({"at": loop.time.time() - 60, "head": "head-1", "round": "v3", "diag": {"candidates": [1]}}))
    assert loop.take_early() == {"candidates": [1]} and loop.take_early() is None  # used once


def test_an_early_diagnosis_that_fails_never_touches_the_round(stubbed, tmp_path, monkeypatch):
    lines = []
    monkeypatch.setattr(loop, "log", lambda *m: lines.append(" ".join(map(str, m))))
    monkeypatch.setattr(loop, "context", lambda *a: "ctx")
    monkeypatch.setattr(loop, "diagnose", lambda ctx, n: (_ for _ in ()).throw(RuntimeError("claude down")))
    agent = loop.hrctl.read_agent()
    t = loop.start_early_diagnosis({"tried": [], "deployed_label": "x"}, agent, {"label": "x"}, [], "v3")
    t.join(5)
    assert any("early diagnosis failed" in x and "claude down" in x for x in lines), lines
    assert not (tmp_path / "runs" / "early_diagnosis.json").exists()


def test_ungraded_orders_are_named_in_every_reason(stubbed):
    stubbed["orders_note"] = "3 of 40 orders ungraded"
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 1}
    st = loop.race(st, dry_run=True, mode="normal")
    r = st["tried"][0]["result"]
    assert "lane: 3 of 40 orders ungraded" in r and "control: 3 of 40 orders ungraded" in r
