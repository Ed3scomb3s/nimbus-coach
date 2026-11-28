"""Round pieces: questions, seeded lanes, failed lanes, timing, ideas, history, spend guard (the statistic: test_rule.py)."""
import json

import pytest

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


def test_history(tmp_path, monkeypatch):
    monkeypatch.setattr(loop, "HISTORY", tmp_path / "h.json")
    loop.record_history("v2", summ([6000, 6600], [2000, 2000], 15))
    h = json.loads((tmp_path / "h.json").read_text())
    assert h[0]["eur_per_rep"]["race"] == 6300 and h[0]["scorecard"]["race"]["b_needs_first"] == 0.5


def test_a_question_with_only_seeded_lanes_is_open_and_may_set_its_own_bench(tmp_path, monkeypatch):
    q = {"id": "q9", "question": "?", "target": "objection_answer", "variants": [], "status": "open", "answer": None,
         "evidence": None, "race": {"candidates_per_round": 2},
         "seeded": [{"value": "a", "branch_id": "b1", "source": "s", "evidence": "e"}]}
    later = {"id": "q4", "question": "?", "target": "discount_style", "variants": [{"value": "x", "instruction": "y"}],
             "status": "open", "answer": None, "evidence": None}
    monkeypatch.setattr(loop, "QUESTIONS", tmp_path / "q.json")
    (tmp_path / "q.json").write_text(json.dumps([q, later]))
    assert loop.open_question()["id"] == "q9"
    (tmp_path / "q.json").write_text(json.dumps([{**q, "seeded": []}, later]))
    assert loop.open_question()["id"] == "q4"  # nothing to race: the next question


def test_close_question_settles_and_sets_target(tmp_path, monkeypatch):
    q = json.loads(loop.QUESTIONS.read_text())
    cfg = json.loads(loop.CONFIG_FILE.read_text())
    monkeypatch.setattr(loop, "QUESTIONS", tmp_path / "q.json")
    monkeypatch.setattr(loop, "CONFIG_FILE", tmp_path / "c.json")
    monkeypatch.setattr(loop, "CONFIG", json.loads(json.dumps(cfg)))
    (tmp_path / "q.json").write_text(json.dumps(q))
    (tmp_path / "c.json").write_text(json.dumps(cfg))
    win = {"id": "v3a", "variant": {"value": 150}, "status": "deployed", "after": summ([7000], [2000], 3)}
    lose = {"id": "v3b", "variant": {"value": 600}, "status": "out in heat 1", "summary": summ([5000], [2000], 3)}
    q1 = next(x for x in q if x["id"] == "q1")
    loop.close_question(q1, [win, lose], win, dry_run=False)
    assert next(x for x in json.loads((tmp_path / "q.json").read_text()) if x["id"] == "q1")["status"] == "settled"
    assert json.loads((tmp_path / "c.json").read_text())["targets"]["prompt_words"] == 150
    assert loop.open_question()["id"] != "q1"  # the next open question in the file takes over


def test_spend_guard(tmp_path, monkeypatch):
    from coach import spend
    monkeypatch.setattr(spend, "LOG", tmp_path / "s.jsonl")
    monkeypatch.setattr(spend, "ROOT", tmp_path)
    spend.add(1.5, "x")
    assert spend.over_budget() is None
    spend.add(spend.CONFIG["budget_usd"], "y")
    assert "budget" in spend.over_budget() and (tmp_path / "ALERT").exists()
    assert round(spend.judge_cost({"input_tokens": 1_000_000, "output_tokens": 0}), 6) == spend.CONFIG["judge_usd_per_mtok"]["input"]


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
    silent = [{"role": "assistant", "content": "Hi, this is Pablo"}, {"role": "user", "content": "Hi"},
              {"role": "user", "content": "Hello?"}, {"role": "event", "content": "session_closed"}]
    assert loop.measure.failed({"transcript": silent, "meta": {"status": "completed"}})  # gpt-6.1-sol in round v3
    talk = silent[:2] + [{"role": "assistant", "content": "What do you need?"}]
    assert not loop.measure.failed({"transcript": talk, "meta": {"status": "completed"}})


def test_h05_h06_are_practice_now():
    assert loop.score.group_of("H-05") == "practice" and loop.score.group_of("H-06") == "practice"
    assert loop.score.group_of("H-07") == "check" and loop.score.group_of("P-006") == "check"


def test_a_taken_branch_name_gets_a_fresh_one(monkeypatch):
    """Round v3 was killed and left coach/v3a-...; the next round asked for the same name and crashed."""
    asked, remembered = [], {}

    def call(tool, args):
        assert tool == "create_branch"
        asked.append(args["name"])
        if len(asked) == 1:
            return {"success": False, "status": "error", "error": "A branch with this name already exists"}
        return {"branch_id": "new-id"}
    monkeypatch.setattr(loop.hrctl.hr, "call", call)
    monkeypatch.setattr(loop.hrctl, "remember_branch", lambda n, b: remembered.update({n: b}))
    monkeypatch.setattr(loop.hrctl, "log", lambda m: None)
    name, bid = loop.hrctl.fresh_branch("coach/v3a-q7-claude-sonnet-5-5")
    assert bid == "new-id" and name != asked[0] and name.startswith(asked[0] + "-") and remembered == {name: "new-id"}


def test_a_taken_branch_name_raised_as_error_also_gets_a_fresh_one(monkeypatch):
    asked = []

    def call(tool, args):
        asked.append(args["name"])
        if len(asked) == 1:
            raise loop.hrctl.hr.HRError('create_branch: {"success": false, "error": "A branch with this name already exists"}')
        return {"branch_id": "new-id"}
    monkeypatch.setattr(loop.hrctl.hr, "call", call)
    monkeypatch.setattr(loop.hrctl, "remember_branch", lambda n, b: None)
    monkeypatch.setattr(loop.hrctl, "log", lambda m: None)
    assert loop.hrctl.new_branch("coach/v3a-x") == "new-id" and len(asked) == 2


def test_other_branch_errors_still_raise(monkeypatch):
    def call(tool, args):
        raise loop.hrctl.hr.HRError("forbidden")
    monkeypatch.setattr(loop.hrctl.hr, "call", call)
    with pytest.raises(loop.hrctl.hr.HRError):
        loop.hrctl.fresh_branch("coach/v3a-x")


def test_leftovers_of_a_dead_round_are_moved_aside_not_reused(tmp_path, monkeypatch):
    runs, it = tmp_path / "runs", tmp_path / "iterations"
    for d in ("v3-control", "v3a-q7-claude-sonnet-5-5", "v3d-q7-gpt-6-1-sol", "v30-control", "v2a-old", "baseline"):
        (runs / d).mkdir(parents=True)
        (runs / d / "P-001_r1.json").write_text("{}")
    (it / "v3").mkdir(parents=True)
    monkeypatch.setattr(loop.measure, "RUNS", runs)
    monkeypatch.setattr(loop, "ITER", it)
    monkeypatch.setattr(loop, "log", lambda m: None)
    moved = loop.clear_leftovers("v3")
    assert sorted(moved) == ["v3", "v3-control", "v3a-q7-claude-sonnet-5-5", "v3d-q7-gpt-6-1-sol"]
    left = sorted(d.name for d in runs.iterdir() if d.name != ".stale")
    assert left == ["baseline", "v2a-old", "v30-control"] and not (it / "v3").exists()
    assert len(list((runs / ".stale").iterdir())) == 4  # kept, not deleted
    assert loop.clear_leftovers("v3") == []


def _repo_pair(tmp_path, monkeypatch):
    import subprocess
    for k, v in {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t",
                 "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(loop, "log", lambda m: None)
    run = lambda cwd, *a: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True)  # noqa: E731
    remote, a, b = tmp_path / "remote.git", tmp_path / "a", tmp_path / "b"
    run(tmp_path, "init", "-q", "--bare", "-b", "main", str(remote))
    run(tmp_path, "clone", "-q", str(remote), str(a))
    (a / "coach").mkdir()
    q = [{"id": "q7", "status": "open", "answer": None, "evidence": None, "race": {"finalists": 99}},
         {"id": "q1", "status": "open", "answer": None, "evidence": None}]
    (a / "coach" / "questions.json").write_text(json.dumps(q, indent=1) + "\n")
    (a / "coach" / "config.json").write_text(json.dumps({"_note": "n", "targets": {"model": "luna"}}, indent=2) + "\n")
    (a / "CHANGELOG.md").write_text("# Changelog\n\n## v2\nfirst\n")
    for f in ("agent/prompt.md", "iterations/state.json", "coach/known_commits.json", "coach/ideas.json"):
        (a / f).parent.mkdir(exist_ok=True)
        (a / f).write_text("[]\n")
    run(a, "add", "-A")
    run(a, "commit", "-q", "-m", "start")
    run(a, "push", "-q", "-u", "origin", "main")
    run(tmp_path, "clone", "-q", str(remote), str(b))
    return run, remote, a, b


def test_a_round_commit_survives_a_moved_remote(tmp_path, monkeypatch):
    """Round v3 started at b1297fb; meanwhile coach-loop got two pushes (q8 inserted right after q7, an exam file)."""
    run, remote, a, b = _repo_pair(tmp_path, monkeypatch)
    qs = json.loads((b / "coach" / "questions.json").read_text())
    qs.insert(1, {"id": "q8", "status": "open", "answer": None, "evidence": None, "race": {"finalists": 99}})
    (b / "coach" / "questions.json").write_text(json.dumps(qs, indent=1) + "\n")
    cfg = json.loads((b / "coach" / "config.json").read_text())
    cfg["_note"] = "changed by the builder"
    (b / "coach" / "config.json").write_text(json.dumps(cfg, indent=2) + "\n")
    (b / "exam.json").write_text("{}")
    run(b, "add", "-A")
    run(b, "commit", "-q", "-m", "q8 and an exam")
    run(b, "push", "-q")
    # the round settles q7, sets the model target, writes its log
    qs = json.loads((a / "coach" / "questions.json").read_text())
    qs[0].update(status="settled", answer="claude-sonnet-5-5", evidence="z +2.4")
    (a / "coach" / "questions.json").write_text(json.dumps(qs, indent=1) + "\n")
    cfg = json.loads((a / "coach" / "config.json").read_text())
    cfg["_note"] = "the round's old note"
    cfg["targets"]["model"] = "claude-sonnet-5-5"
    (a / "coach" / "config.json").write_text(json.dumps(cfg, indent=2) + "\n")
    (a / "CHANGELOG.md").write_text("# Changelog\n\n## v3\nkept\n\n## v2\nfirst\n")
    (a / "iterations" / "v3").mkdir(parents=True)
    (a / "iterations" / "v3" / "changelog.md").write_text("kept")
    seen, real = [], loop.merge_conflict
    monkeypatch.setattr(loop, "merge_conflict", lambda f, up, me: seen.append(f) or real(f, up, me))
    loop.git_commit_push("Coach v3: deployed v3a", root=a)
    assert "coach/config.json" in seen  # a real conflict was met and resolved
    run(b, "pull", "-q", "--rebase")
    qs = json.loads((b / "coach" / "questions.json").read_text())
    assert [q["id"] for q in qs] == ["q7", "q8", "q1"] and qs[0]["status"] == "settled" and qs[1]["status"] == "open"
    cfg = json.loads((b / "coach" / "config.json").read_text())
    assert cfg["targets"]["model"] == "claude-sonnet-5-5" and cfg["_note"] == "changed by the builder"
    assert "## v3" in (b / "CHANGELOG.md").read_text() and (b / "iterations" / "v3" / "changelog.md").exists()
    assert (b / "exam.json").exists()


def test_a_push_that_cannot_rebase_keeps_the_commit_locally(tmp_path, monkeypatch):
    run, remote, a, b = _repo_pair(tmp_path, monkeypatch)
    monkeypatch.setattr(loop, "rebase_on_remote", lambda root: False)
    (b / "x").write_text("1")
    run(b, "add", "-A")
    run(b, "commit", "-q", "-m", "moved")
    run(b, "push", "-q")
    (a / "CHANGELOG.md").write_text("# Changelog\n\n## v3\nkept\n")
    loop.git_commit_push("Coach v3", root=a)
    import subprocess
    assert "Coach v3" in subprocess.run(["git", "log", "-1", "--format=%s"], cwd=a, capture_output=True, text=True).stdout


def test_a_question_that_stays_open_keeps_what_it_raced_when_the_remote_moved():
    """The remote added variants to an open question during the round: the merge keeps them and marks the raced ones."""
    remote = [{"id": "q8", "status": "open", "variants": [{"value": "a"}, {"value": "b"}, {"value": "new"}]}]
    mine = [{"id": "q8", "status": "open", "variants": [{"value": "a", "raced": "v4a: dropped"}, {"value": "b"}]}]
    merged = json.loads(loop.merge_conflict("coach/questions.json", json.dumps(remote), json.dumps(mine)))
    assert merged[0]["variants"] == [{"value": "a", "raced": "v4a: dropped"}, {"value": "b"}, {"value": "new"}]
    assert merged[0]["status"] == "open"
