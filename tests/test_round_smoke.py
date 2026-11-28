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
    monkeypatch.setattr(loop.hrctl, "new_branch", lambda name: f"id-{name}")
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
    good = summ([7600, 7700, 7400], [2600, 2700, 2500], 24, practice_rates={"b_needs_first": 0.9})

    def measure_all(cands, reps, which):
        for c in cands:
            c["summary"] = dict(good, label=c["label"])
    monkeypatch.setattr(loop, "measure_all", measure_all)

    def ask(prompt):
        if "experiment on one question" in prompt:
            return {"prompt": short, "tools": agent["tools"], "initial_message": agent["initial_message"],
                    "change_summary": "shorter", "evidence": "P-001 r1"}
        return {"diagnosis": "d", "candidates": [
            {"target_check": "b_needs_first", "evidence": "e", "slug": "needs", "change_summary": "c",
             "change": {"kind": "prompt", "target": "", "new_text": short}}]}
    monkeypatch.setattr(loop, "ask_claude", ask)
    return calls


def test_experiment_round_runs_end_to_end(stubbed):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 0}
    loop.race(st, dry_run=True, mode="auto")
    assert len(stubbed["pushed"]) == 3 and not stubbed["shipped"]  # one lane per q1 variant, dry run never ships


def test_normal_round_runs_end_to_end(stubbed):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 1}
    loop.race(st, dry_run=True, mode="auto")
    assert len(stubbed["pushed"]) == 1 and not stubbed["shipped"]


def test_real_experiment_round_ships_one_and_settles_the_question(stubbed, tmp_path):
    st = {"version": 2, "deployed_label": "x", "tried": [], "rounds": 0}
    st = loop.race(st, dry_run=False, mode="auto")
    assert len(stubbed["shipped"]) == 1 and st["version"] == 3 and st["rounds"] == 1
    q1 = json.loads((tmp_path / "q.json").read_text())[0]
    assert q1["status"] == "settled" and json.loads((tmp_path / "config.json").read_text())["targets"]["prompt_words"] == 150
    assert st["runner_ups"] == []  # experiment lanes are not raced again as runner-ups
