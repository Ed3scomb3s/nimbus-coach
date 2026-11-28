"""Runs every test x N reps on a branch (parallel_runs at once, coach/config.json), waits until each run is graded, saves it to runs/<label>/ and scores.
Exists because one run per test is noise: buyers flip between 0/3 and 3/3 sales. CLI: python -m coach.measure --branch B --reps 3 --label L."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import threading
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

from coach import hr, score, scorecard

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
BRANCHES = RUNS / "branches.json"
CONFIG = json.loads((Path(__file__).parent / "config.json").read_text())
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")

FINAL = {"completed", "failed", "error", "cancelled", "canceled", "timed_out"}
POLL_S = 12
RUN_TIMEOUT_S = 12 * 60
GRADE_GRACE_S = 6 * 60  # the longest a grade is waited for when it matters (the Northstar guard below)
ORDER_GRADE_WAIT_S = CONFIG.get("race", {}).get("order_grade_wait_s", GRADE_GRACE_S)  # an order's grade, after the call ended
NS_FAIL_GUARD = CONFIG.get("race", {}).get("northstar_fail_guard", 0.05)
MAX_PARALLEL = CONFIG.get("parallel_runs", 20)
FALLBACK_PARALLEL = CONFIG.get("parallel_runs_fallback", MAX_PARALLEL)
START_RETRIES = 3


def log(*a):
    """Print with a timestamp."""
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# -- branches and tests -------------------------------------------------------
def remember_branch(name: str, branch_id: str) -> None:
    """Store a branch name -> id in runs/branches.json."""
    BRANCHES.parent.mkdir(exist_ok=True)
    data = json.loads(BRANCHES.read_text()) if BRANCHES.exists() else {}
    data[name] = branch_id
    BRANCHES.write_text(json.dumps(data, indent=2) + "\n")


def resolve_branch(name_or_id: str) -> str:
    """A branch id from an id, development-branch or a remembered name."""
    if UUID.match(name_or_id):
        return name_or_id
    if name_or_id == "development-branch":
        return hr.DEV_BRANCH
    data = json.loads(BRANCHES.read_text()) if BRANCHES.exists() else {}
    if name_or_id in data:
        return data[name_or_id]
    raise SystemExit(f"unknown branch {name_or_id!r}: pass its id")


def code_of(name: str) -> str:
    """The test code (P-001, H-01) from a test name."""
    return name.split()[0] if name else ""


def list_tests(branch_id: str) -> list[dict]:
    """Enabled tests on a branch, sorted by code."""
    out = hr.call("get_adversarial_tests", {"useCaseId": hr.USE_CASE, "branchId": branch_id})
    tests = []
    for s in out.get("scenarios", []):
        if not s.get("enabled", True):
            continue
        tests.append({"id": s["id"], "name": s["name"], "code": code_of(s["name"]),
                      "persona": s.get("adversarial_prompt", "")})
    return sorted(tests, key=lambda t: t["code"])


def select(tests: list[dict], which: str) -> list[dict]:
    """The tests of one group: practice, check, exam, race (practice + check) or public."""
    if which == "race":
        return [t for t in tests if score.group_of(t["code"]) in ("practice", "check")]
    if which == "public":
        return [t for t in tests if t["code"].startswith("P-")]
    return [t for t in tests if score.group_of(t["code"]) == which]


# -- one run ------------------------------------------------------------------
_poll_cache: dict[tuple[str, str], tuple[float, list]] = {}
_poll_lock = threading.Lock()


def _test_runs(test_id: str, branch_id: str) -> list[dict]:
    """All runs of one test on a branch; one call serves every rep polling within POLL_S."""
    key = (test_id, branch_id)
    with _poll_lock:
        hit = _poll_cache.get(key)
        if hit and time.time() - hit[0] < POLL_S - 1:
            return hit[1]
    out = hr.call("get_adversarial_test_runs", {"testId": test_id, "useCaseId": hr.USE_CASE, "branchId": branch_id})
    runs = out.get("runs", {})
    if isinstance(runs, dict):
        runs = runs.get("runs", [])
    with _poll_lock:
        _poll_cache[key] = (time.time(), runs)
    return runs


def _find_run(test_id: str, branch_id: str, run_id: str) -> dict | None:
    for r in _test_runs(test_id, branch_id):
        if r.get("id") == run_id:
            return r
    return None


UNGRADED = (None, "", "waiting", "generating", "pending", "running")


def _graded(r: dict) -> bool:
    # result_state goes waiting -> generating -> passed | inconclusive | failed
    return r.get("result_state") not in UNGRADED


def has_order(transcript: list[dict]) -> bool:
    return bool(score.extract(transcript or [])["orders"])


def complete(raw: dict) -> bool:
    """Saved and needing nothing more: graded, or no order (the grade cannot change a call without create_order), or
    an order whose grade was given up after ORDER_GRADE_WAIT_S (scored as ungraded)."""
    return bool(raw.get("transcript")) and (_graded(raw.get("meta") or {}) or bool(raw.get("grade_wait")))


def ungraded_order(raw: dict) -> bool:
    return bool(raw.get("transcript")) and has_order(raw["transcript"]) and not _graded(raw.get("meta") or {})


def overloaded() -> None:
    """The platform refused to start a call: fewer calls at once for the rest of this round (one log line)."""
    global MAX_PARALLEL
    if MAX_PARALLEL > FALLBACK_PARALLEL:
        MAX_PARALLEL = FALLBACK_PARALLEL
        log(f"platform refused calls: parallel_runs down to {FALLBACK_PARALLEL} for the rest of the round")


def fetch_transcript(target_run_id: str) -> list[dict]:
    """The agent node's transcript of one run."""
    out = hr.call("view_run", {"run_id": target_run_id, "use_case_id": hr.USE_CASE,
                               "action": "node", "node_id": hr.AGENT_NODE})
    return (out.get("transcript") or {}).get("messages", []) if isinstance(out, dict) else []


def _refresh(raw: dict, test: dict, branch_id: str, path: Path, wait_s: float = GRADE_GRACE_S) -> dict:
    """A saved run that was not graded yet (or has no transcript): wait for it again (wait_s 0: one poll)."""
    t0 = time.time()
    meta = raw.get("meta") or {}
    while True:
        meta = _find_run(test["id"], branch_id, raw["scenario_run_id"]) or meta
        if _graded(meta) or time.time() - t0 >= wait_s:
            break
        time.sleep(POLL_S)
    raw["meta"] = {k: v for k, v in meta.items() if k != "adversarial_input_snapshot"}
    if _graded(meta):
        raw.pop("grade_wait", None)
    if not raw.get("transcript") and meta.get("target_run_id"):
        try:
            raw["transcript"] = fetch_transcript(meta["target_run_id"])
        except hr.HRError as e:
            log("transcript error", test["code"], raw.get("rep"), e)
    path.write_text(json.dumps(raw, indent=1, ensure_ascii=False))
    return raw


class Abandoned(Exception):
    """A call no longer waited for (heat 1 closed without it)."""


class Cut:
    """Heat 1 only nominates, so it need not wait for the slowest calls. Shared by every lane of one batch: once
    `share` of all its calls are back, the batch closes `grace_s` later; a lane then stops waiting as soon as at least
    `lane_min_share` of its own calls are back. Calls not back are left out (never lost sales) and counted in `left`."""

    def __init__(self, share: float, grace_s: float, lane_min_share: float):
        self.share, self.grace_s, self.lane_min_share = share, grace_s, lane_min_share
        self.total = self.back = 0
        self.t_share: float | None = None
        self.left: dict[str, int] = {}
        self.lock = threading.Lock()

    def add(self, n: int) -> None:
        with self.lock:
            self.total += n

    def one_back(self) -> None:
        with self.lock:
            self.back += 1
            if self.t_share is None and self.total and self.back >= self.share * self.total:
                self.t_share = time.time()

    def closed(self) -> bool:
        with self.lock:
            return self.t_share is not None and time.time() >= self.t_share + self.grace_s

    def lane_may_leave(self, back: int, total: int) -> bool:
        return self.closed() and back >= self.lane_min_share * total


def run_one(test: dict, branch_id: str, rep: int, outdir: Path, stop: threading.Event | None = None) -> dict:
    """Start one run, wait until it is graded, save and return it (skips runs already saved)."""
    path = outdir / f"{test['code']}_r{rep}.json"
    outdir.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raw = json.loads(path.read_text())
        if complete(raw):
            return raw
        return _refresh(raw, test, branch_id, path)
    for attempt in range(START_RETRIES + 1):  # a refusal under our own load is retried, never a failed call
        try:
            started = hr.call("run_adversarial_test", {"testId": test["id"], "useCaseId": hr.USE_CASE, "branchId": branch_id})
            break
        except hr.HRError:
            if attempt == START_RETRIES:
                raise
            overloaded()
            time.sleep(15 * (attempt + 1))
    run_id = started.get("scenarioRunId") or started.get("id") or (started.get("run") or {}).get("id")
    if not run_id:
        raise hr.HRError(f"run_adversarial_test returned no id: {str(started)[:300]}")
    t0 = time.time()
    done_at = None
    meta = None
    transcript: list[dict] = []
    grade_wait = None
    while True:
        if stop is not None and stop.wait(POLL_S):
            raise Abandoned(f"{test['code']} r{rep} left out: heat 1 closed")
        if stop is None:
            time.sleep(POLL_S)
        meta = _find_run(test["id"], branch_id, run_id) or meta
        if meta and meta.get("status") in FINAL:
            done_at = done_at or time.time()
            if not transcript and meta.get("target_run_id"):
                try:
                    transcript = fetch_transcript(meta["target_run_id"])
                except hr.HRError as e:
                    log("transcript error", test["code"], rep, e)
            if _graded(meta):
                break
            if transcript and not has_order(transcript):
                grade_wait = "not needed: no order"  # no create_order: no sale whatever the grade says
                break
            if transcript and time.time() - done_at > ORDER_GRADE_WAIT_S:
                grade_wait = f"order ungraded after {ORDER_GRADE_WAIT_S} s"
                break
            if time.time() - done_at > GRADE_GRACE_S:
                break
        if time.time() - t0 > RUN_TIMEOUT_S + GRADE_GRACE_S:
            break
    if not transcript and meta and meta.get("target_run_id"):
        try:
            transcript = fetch_transcript(meta["target_run_id"])
        except hr.HRError as e:
            log("transcript error", test["code"], rep, e)
    raw = {
        "test_id": test["id"], "test_code": test["code"], "test_name": test["name"],
        "group": score.group_of(test["code"]), "rep": rep, "branch_id": branch_id,
        "scenario_run_id": run_id, "persona": test["persona"],
        "meta": {k: v for k, v in (meta or {}).items() if k != "adversarial_input_snapshot"},
        "opening_message": ((meta or {}).get("adversarial_input_snapshot") or {}).get("opening_message"),
        "transcript": transcript,
    }
    if grade_wait:
        raw["grade_wait"] = grade_wait
    path.write_text(json.dumps(raw, indent=1, ensure_ascii=False))
    return raw


# -- the whole measurement ----------------------------------------------------
def run_jobs(jobs: list[tuple[dict, int]], branch_id: str, outdir: Path, parallel: int = 0, cut: Cut | None = None) -> list[dict]:
    """Run (test, rep) jobs, at most `parallel` at once; returns the saved raw runs. With a Cut (heat 1), stops
    waiting once the batch has closed and enough of this lane's calls are back; the rest are left out."""
    outdir.mkdir(parents=True, exist_ok=True)
    raws = []
    stop = threading.Event() if cut else None
    if cut:
        cut.add(len(jobs))
    with ThreadPoolExecutor(max_workers=parallel or MAX_PARALLEL) as pool:
        futs = {}
        for t, r in jobs:
            futs[pool.submit(run_one, t, branch_id, r, outdir, stop)] = (t["code"], r)
            time.sleep(0.3)  # do not burst the API
        pending = set(futs)
        while pending:
            done, pending = wait(pending, timeout=2, return_when=FIRST_COMPLETED)
            for f in done:
                code, r = futs[f]
                if cut:
                    cut.one_back()
                try:
                    raw = f.result()
                    raws.append(raw)
                    s = score.score_run(raw)
                    log(f"  {code} r{r}: {'SALE ' + str(s['eur']) if s['sale'] else s['reason']}")
                except Exception as e:  # noqa: BLE001 - one broken run must not kill the batch
                    log(f"  {code} r{r}: ERROR {e}")
            if cut and pending and cut.lane_may_leave(len(futs) - len(pending), len(futs)):
                stop.set()
                for f in pending:
                    f.cancel()
                with cut.lock:
                    cut.left[outdir.name] = len(pending)
                log(f"{outdir.name}: heat 1 closed, {len(pending)} of {len(futs)} calls not back are left out")
                break
    settle_ungraded_orders(raws, {t["code"]: t for t, _ in jobs}, branch_id, outdir)
    return raws


def settle_ungraded_orders(raws: list[dict], tests: dict, branch_id: str, outdir: Path) -> None:
    """Orders saved without a grade: one more poll each (a late grade is cheap to pick up). If this lane's graded
    orders fail the Northstar at NS_FAIL_GUARD or more, its ungraded orders are waited for in full as before, so a
    candidate that closes without a clear yes cannot slip through on ungraded orders."""
    late = [i for i, r in enumerate(raws) if ungraded_order(r) and r.get("test_code") in tests]
    if not late:
        return
    saved = [json.loads(p.read_text()) for p in outdir.glob("*_r*.json")]
    graded = [score.northstar_passed(r.get("meta") or {}) for r in saved if r.get("transcript") and has_order(r["transcript"])
              and _graded(r.get("meta") or {})]
    fails = sum(g is False for g in graded) / len(graded) if graded else 0.0
    wait_s = GRADE_GRACE_S if fails >= NS_FAIL_GUARD else 0
    if wait_s:
        log(f"{outdir.name}: {fails:.0%} of graded orders fail the Northstar: waiting for {len(late)} ungraded orders")
    for i in late:
        r = raws[i]
        raws[i] = _refresh(r, tests[r["test_code"]], branch_id, outdir / f"{r['test_code']}_r{r['rep']}.json", wait_s)


def orders_note(raws: list[dict]) -> str:
    """'N of M orders ungraded' for the log and the CHANGELOG, or '' when every order was graded."""
    orders = [r for r in raws if r.get("transcript") and has_order(r["transcript"])]
    n = sum(not _graded(r.get("meta") or {}) for r in orders)
    return f"{n} of {len(orders)} orders ungraded" if n else ""


def measure(branch: str, reps: int, label: str, which: str = "race", parallel: int = 0, first_rep: int = 1,
            cut: Cut | None = None) -> dict:
    """Run tests x reps first_rep..reps on a branch, save every run under runs/<label>/; the summary covers every
    saved run of the label. With a Cut, calls not back when heat 1 closes are left out (not failed: 'not_back')."""
    branch_id = resolve_branch(branch)
    outdir = RUNS / label
    tests = select(list_tests(branch_id), which)
    jobs = [(t, r) for t in tests for r in range(first_rep, reps + 1)]
    log(f"measure {label}: {len(tests)} tests x reps {first_rep}-{reps} on {branch} ({branch_id})")
    raws = run_jobs(jobs, branch_id, outdir, parallel, cut)
    left = (cut.left.get(outdir.name, 0) if cut else 0)
    broke = len(jobs) - len(raws) - left  # runs that raised count as failed calls
    saved = {(r["test_code"], r["rep"]): r for r in raws}
    if first_rep > 1:  # the earlier reps of this label count in its summary too
        for p in outdir.glob("*_r*.json"):
            r = json.loads(p.read_text())
            if r.get("rep", 0) < first_rep:
                saved.setdefault((r["test_code"], r["rep"]), r)
    s = save_summary(list(saved.values()), label, branch, reps)
    if broke:
        s["runs_total"], s["failed_runs"] = s["runs_total"] + broke, s["failed_runs"] + broke
    s["not_back"] = left
    return s


def summarize(raws: list[dict], label: str, branch: str, reps: int) -> dict:
    """EUR summary plus the behaviour scorecard rates per group."""
    s = score.summarize(raws, label=label, branch=branch, reps=reps)
    s["scorecard"] = scorecard.rates(raws, scorecard.cards(raws))
    s["timing"] = timing(raws)
    s["runs_total"], s["failed_runs"] = len(raws), sum(failed(r) for r in raws)
    return s


def failed(raw: dict) -> bool:
    """The call itself broke: error, timeout, no transcript, or Pablo never spoke after his opening although the
    buyer did (a model the platform cannot run answers nothing). Not a lost sale."""
    t = raw.get("transcript") or []
    if not t or (raw.get("meta") or {}).get("status") != "completed":
        return True
    spoke = sum(1 for x in t if x.get("role") == "assistant" and (x.get("content") or "").strip())
    return spoke <= 1 and any(x.get("role") == "user" for x in t)


def timing(raws: list[dict]) -> dict:
    """Seconds from a buyer turn to Pablo's next spoken turn (tool calls included), and per run, from the platform's timestamps."""
    def ts(x):
        return dt.datetime.fromisoformat(x.replace("Z", "+00:00"))
    gaps, totals = [], []
    for r in raws:
        m, prev = r.get("meta") or {}, None
        if m.get("started_at") and m.get("completed_at"):
            totals.append((ts(m["completed_at"]) - ts(m["started_at"])).total_seconds())
        for x in r.get("transcript") or []:
            if not x.get("timestamp"):
                continue
            if x.get("role") == "user":
                prev = ts(x["timestamp"])
            elif x.get("role") == "assistant" and x.get("content") and prev:
                gaps.append((ts(x["timestamp"]) - prev).total_seconds())
                prev = None
    q = lambda v, p: round(sorted(v)[int(p * (len(v) - 1))], 2) if v else None  # noqa: E731
    return {"reply_s_median": q(gaps, .5), "reply_s_p90": q(gaps, .9), "run_s_median": q(totals, .5), "replies": len(gaps)}


def summary_md(s: dict, run_ids: bool = False) -> str:
    """EUR tables plus the scorecard table."""
    return score.summary_md(s, run_ids) + "\nBehaviour scorecard (yes / answered):\n\n" + scorecard.rates_md(s.get("scorecard") or {})


def save_summary(raws: list[dict], label: str, branch: str, reps: int) -> dict:
    """Summarize and save runs/<label>/summary.json and summary.md."""
    summary = summarize(raws, label, branch, reps)
    outdir = RUNS / label
    (outdir / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    (outdir / "summary.md").write_text(summary_md(summary))
    return summary


def load_summary(label: str) -> dict | None:
    """The saved summary of a measurement, or None."""
    p = RUNS / label / "summary.json"
    return json.loads(p.read_text()) if p.exists() else None


def main(argv: list[str]) -> int:
    """CLI: measure a branch, or re-score saved runs."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--branch", default="development-branch")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--label", required=True)
    ap.add_argument("--tests", default="race", choices=["practice", "check", "exam", "race", "public"])
    ap.add_argument("--rescore", action="store_true", help="only re-score the saved runs")
    a = ap.parse_args(argv)
    if a.rescore:
        outdir = RUNS / a.label
        raws = [json.loads(p.read_text()) for p in sorted(outdir.glob("*_r*.json"))]
        summary = save_summary(raws, a.label, a.branch, a.reps)
    else:
        summary = measure(a.branch, a.reps, a.label, a.tests)
    print(summary_md(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
