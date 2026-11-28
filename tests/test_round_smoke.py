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
    questions = loop.QUESTIONS.read_text()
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

    def measure_all(cands, reps, which):
        for c in cands:
            calls.setdefault("measured", []).append((c["id"], c.get("reps") or reps, which))
            reps_of[c["label"]] = c.get("reps") or reps
            c["summary"] = dict(base if c.get("control") else broken if "haiku" in c["label"] else good, label=c["label"])
    monkeypatch.setattr(loop, "measure_all", measure_all)
    monkeypatch.setattr(loop.measure, "load_summary", lambda label: base)

    def fake_calls(label):  # 35 buyers; control sells 30 % of calls, a lane 80 %
        n, rate = reps_of.get(label, 0), (0.3 if label.endswith("-control") else 0.8)
        return {f"P-{i:03d}": [{"eur": 600.0 if (k + i) % 10 < rate * 10 else 0.0, "sale": (k + i) % 10 < rate * 10,
                                "penalty": False, "bad": False, "persona": "x"} for k in range(n)] for i in range(35)}
    monkeypatch.setattr(loop, "load_raws", fake_calls)
    monkeypatch.setattr(loop.rule, "calls", lambda raws: raws)
    monkeypatch.setattr(loop.rule, "ceiling_of", lambda persona: 600.0)

    def ask(prompt):
        if "experiment on one question" in prompt:
            return {"prompt": short, "tools": agent["tools"], "initial_message": agent["initial_message"],
                    "change_summary": "shorter", "evidence": "P-001 r1"}
        return {"diagnosis": "d", "candidates": [
            {"target_check": "b_needs_first", "evidence": "e", "slug": "needs", "change_summary": "c",
             "change": {"kind": "prompt", "target": "", "new_text": short}}]}
    monkeypatch.setattr(loop, "ask_claude", ask)
    return calls


def test_model_round_runs_end_to_end_with_a_control_arm(stubbed):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 0}
    loop.race(st, dry_run=True, mode="auto")
    assert len(stubbed["pushed"]) == 5 and not stubbed["shipped"]  # one lane per q7 model, dry run never ships
    m = stubbed["measured"]
    heat1 = m[:6]
    assert {r for i, r, _ in heat1 if not i.endswith("0")} == {2} and [r for i, r, _ in heat1 if i.endswith("0")] == [6]
    assert all(w == "race" for _, _, w in m)  # every heat on all 35 buyers
    heat2 = m[6:]
    assert len(heat2) == 5 and {r for i, r, _ in heat2 if not i.endswith("0")} == {6}  # 4 lanes (haiku failed) + control


def test_normal_round_runs_end_to_end(stubbed):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 1}
    loop.race(st, dry_run=True, mode="auto")
    assert len(stubbed["pushed"]) == 1 and not stubbed["shipped"]


def test_real_model_round_ships_one_and_settles_q7(stubbed, tmp_path):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 0}
    st = loop.race(st, dry_run=False, mode="auto")
    assert len(stubbed["shipped"]) == 1 and st["version"] == 3 and st["rounds"] == 1
    q7 = json.loads((tmp_path / "q.json").read_text())[0]
    assert q7["id"] == "q7" and q7["status"] == "settled"
    assert json.loads((tmp_path / "config.json").read_text())["targets"]["model"] == "claude-sonnet-5-5"
    assert st["runner_ups"] == []  # experiment lanes are not raced again as runner-ups
