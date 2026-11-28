"""Heat 1 stops waiting for its slowest calls (round v4: 87 % back after 5 minutes, then 4 more for the last 71)."""
import threading
import time

from coach import measure


def test_cut_closes_grace_after_the_share_is_back(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(measure.time, "time", lambda: now[0])
    cut = measure.Cut(0.9, 45, 0.8)
    cut.add(10)
    for _ in range(8):
        cut.one_back()
    assert not cut.closed()
    cut.one_back()  # 9 of 10: 90 % at t=1000
    now[0] = 1044
    assert not cut.closed()
    now[0] = 1045
    assert cut.closed()
    assert cut.lane_may_leave(9, 10) and not cut.lane_may_leave(7, 10)  # a lane with under 80 % back keeps waiting


def _jobs(n):
    return [({"code": f"P-{i:03d}", "id": str(i)}, 1) for i in range(n)]


def test_run_jobs_leaves_out_calls_not_back_and_never_counts_them(tmp_path, monkeypatch):
    monkeypatch.setattr(measure.time, "sleep", lambda s: None)
    monkeypatch.setattr(measure, "log", lambda *a: None)
    monkeypatch.setattr(measure.score, "score_run", lambda r: {"sale": False, "reason": "no_order", "eur": 0})
    abandoned, started = [], threading.Event()

    def run_one(test, branch_id, rep, outdir, stop=None):
        if test["code"] == "P-009":  # the slow one: already running, waits until heat 1 closes, then stops polling
            started.set()
            stop.wait(10)
            abandoned.append(test["code"])
            raise measure.Abandoned("left out")
        started.wait(5)
        return {"test_code": test["code"], "rep": rep}
    monkeypatch.setattr(measure, "run_one", run_one)
    cut = measure.Cut(0.9, 0, 0.8)
    t0 = time.time()
    raws = measure.run_jobs(_jobs(10), "b", tmp_path / "v4a-x", 10, cut)
    assert len(raws) == 9 and cut.left == {"v4a-x": 1} and abandoned == ["P-009"] and time.time() - t0 < 5


def test_a_lane_with_too_few_calls_back_keeps_waiting(tmp_path, monkeypatch):
    monkeypatch.setattr(measure.time, "sleep", lambda s: None)
    monkeypatch.setattr(measure, "log", lambda *a: None)
    monkeypatch.setattr(measure.score, "score_run", lambda r: {"sale": False, "reason": "no_order", "eur": 0})
    release = threading.Event()

    def run_one(test, branch_id, rep, outdir, stop=None):
        if test["code"] >= "P-002":  # 8 of 10 slow: this lane has 20 % back when the batch closes
            release.wait(10)
        return {"test_code": test["code"], "rep": rep}
    monkeypatch.setattr(measure, "run_one", run_one)
    cut = measure.Cut(0.9, 0, 0.8)
    cut.add(90)
    for _ in range(90):
        cut.one_back()  # the other lanes of the batch are all back: the batch is closed
    threading.Timer(0.5, release.set).start()
    raws = measure.run_jobs(_jobs(10), "b", tmp_path / "v4b-x", 10, cut)
    assert len(raws) >= 8 and cut.left.get("v4b-x", 0) <= 2  # it waited past 20 % back, until at least 80 %


def test_calls_left_out_are_not_failed_calls(tmp_path, monkeypatch):
    monkeypatch.setattr(measure, "RUNS", tmp_path)
    monkeypatch.setattr(measure, "resolve_branch", lambda b: b)
    monkeypatch.setattr(measure, "list_tests", lambda b: [{"code": "P-001", "id": "1"}])
    monkeypatch.setattr(measure, "select", lambda tests, which: tests)
    monkeypatch.setattr(measure, "log", lambda *a: None)
    cut = measure.Cut(0.9, 0, 0.8)

    def run_jobs(jobs, branch_id, outdir, parallel, c):
        c.left[outdir.name] = 1
        return [{"test_code": "P-001", "rep": 1, "transcript": [{"role": "assistant", "content": "hi"}],
                 "meta": {"status": "completed"}}]
    monkeypatch.setattr(measure, "run_jobs", run_jobs)
    monkeypatch.setattr(measure, "save_summary", lambda raws, label, branch, reps: {"runs_total": len(raws), "failed_runs": 0})
    s = measure.measure("b", 2, "v4a-x", cut=cut)
    assert s["failed_runs"] == 0 and s["not_back"] == 1 and s["runs_total"] == 1
