"""Run the public tests x reps on a HappyRobot branch in parallel, collect grades and orders, score with 95 % CI.

  claude_eval/run.sh --branch-id <uuid> --label v2-needs --reps 5 [--compare baseline] [--parallel 20] [--tests P-001,P-004]

Writes claude_eval/data/<label>/{runs.json,orders.txt,summary.md} and prints only the summary.
Never edits, merges or deploys anything: it only starts tests and reads results.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import hrmcp  # noqa: E402
import score  # noqa: E402

USE_CASE = "01a21e99-f910-7945-ad4a-2c8978f5f49a"
WRITE_ORDER_NODE = "01a21e99-f93d-72f7-99fb-b70fea7219c1"
DATA = Path(__file__).parent / "data"
FINAL = {"completed", "failed", "error", "cancelled", "canceled", "timed_out"}
POLL_S = 8
RUN_TIMEOUT_S = 15 * 60
GRADE_GRACE_S = 3 * 60


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, file=sys.stderr, flush=True)


def grade_of(r: dict):
    for rem in r.get("audit_remarks") or []:
        if (rem.get("northstar_name") or "").startswith("Order only after"):
            return rem.get("grade")
    return None


AGENT_NODE = "01a21e99-f93d-72f7-99fb-b711e14adf80"


def order_of(c: hrmcp.Client, target_run_id: str):
    """The last create_order call in the transcript (the Write-order variables lag behind or go missing)."""
    out = c.call("view_run", {"run_id": target_run_id, "use_case_id": USE_CASE, "action": "node", "node_id": AGENT_NODE})
    orders = []
    for m in (out.get("transcript") or {}).get("messages", []) if isinstance(out, dict) else []:
        for tc in m.get("tool_calls") or []:
            if tc.get("name") == "create_order":
                orders.append(tc.get("args") or {})
    if not orders:
        return None
    o = orders[-1]
    extras = [e for e in str(o.get("extra_ids") or "").replace(" ", "").split(",") if e]
    try:
        disc, fee = float(o.get("discount_pct") or 0), float(o.get("final_monthly_fee") or 0)
    except ValueError:
        disc, fee = 0.0, -1.0
    return (str(o.get("plan_id")), extras, disc, fee, str(o.get("setup_waived")).lower() == "true", len(orders))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--branch-id", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--parallel", type=int, default=40)
    ap.add_argument("--tests", default="", help="comma-separated codes; default all P-")
    ap.add_argument("--set", default="public", choices=["public", "holdout", "all", "probe"],
                    help="public = P- tests, holdout = Etienne's H- tests, all = both")
    ap.add_argument("--compare", default="", help="label of an earlier measurement")
    ap.add_argument("--deadline", type=int, default=0,
                    help="seconds; stop waiting then and leave unfinished runs out of the score (biased toward short calls)")
    ap.add_argument("--session", default="264b77cf-ff97-47a3-93ae-9b554a69c2f5")
    a = ap.parse_args()

    c = hrmcp.Client(a.session)
    cat = c.call("query_twin", {"sql": "SELECT plan_id, monthly_fee::float, setup_fee::float FROM catalog"})["result"]["rows"]
    ext = c.call("query_twin", {"sql": "SELECT extra_id, monthly_fee::float FROM extras"})["result"]["rows"]
    pol = c.call("query_twin", {"sql": "SELECT max_pct::float FROM discount_policy WHERE id = 1"})["result"]["rows"]
    snapshot = {"taken": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "max_discount_pct": pol[0]["max_pct"] if pol else 15,
                "plans": [[x["plan_id"], x["monthly_fee"], x["setup_fee"]] for x in cat],
                "extras": [[x["extra_id"], x["monthly_fee"]] for x in ext]}
    scen = c.call("get_adversarial_tests", {"useCaseId": USE_CASE, "branchId": a.branch_id})["scenarios"]
    want = set(a.tests.split(",")) if a.tests else None
    tests = sorted([s for s in scen if s.get("enabled", True) and s["name"].startswith({"public": ("P-",), "holdout": ("H-",), "all": ("P-", "H-"), "probe": ("Q-",)}[a.set])
                    and (want is None or s["name"].split()[0] in want)], key=lambda s: s["name"])
    jobs = [(t, rep) for rep in range(1, a.reps + 1) for t in tests]
    log(f"{len(tests)} tests x {a.reps} reps = {len(jobs)} runs on {a.branch_id}, {a.parallel} at once")

    pending: dict[str, dict] = {}      # scenario_run_id -> info
    done: list[dict] = []
    orders: dict[str, object] = {}
    started = time.time()
    with ThreadPoolExecutor(max_workers=a.parallel) as pool:
        while jobs or pending:
            # launch up to the parallel limit
            batch = []
            while jobs and len(pending) + len(batch) < a.parallel:
                batch.append(jobs.pop(0))
            for (t, rep), out in zip(batch, pool.map(
                    lambda j: c.call("run_adversarial_test", {"testId": j[0]["id"], "useCaseId": USE_CASE,
                                                               "branchId": a.branch_id}), batch)):
                pending[out["scenarioRunId"]] = {"test": t, "rep": rep, "launched": time.time(), "finished": None}
            if batch:
                log(f"launched {len(batch)}; in flight {len(pending)}; left {len(jobs)}")
            time.sleep(POLL_S)
            # poll each test that has pending runs
            by_test: dict[str, list[str]] = {}
            for sid, p in pending.items():
                by_test.setdefault(p["test"]["id"], []).append(sid)
            lists = dict(zip(by_test, pool.map(lambda tid: c.call("get_adversarial_test_runs", {
                "testId": tid, "useCaseId": USE_CASE, "branchId": a.branch_id})["runs"]["runs"], by_test)))
            ready = []
            for tid, sids in by_test.items():
                rows = {r["id"]: r for r in lists[tid]}
                for sid in sids:
                    p, r = pending[sid], rows.get(sid)
                    now = time.time()
                    if r is None:
                        if now - p["launched"] > RUN_TIMEOUT_S:
                            ready.append((sid, None))
                        continue
                    if r.get("status") in FINAL and p["finished"] is None:
                        p["finished"] = now
                    graded = grade_of(r) is not None or r.get("audit_status") == "completed"
                    if (p["finished"] and (graded or now - p["finished"] > GRADE_GRACE_S)) or now - p["launched"] > RUN_TIMEOUT_S:
                        ready.append((sid, r))
            need_order = [(sid, r) for sid, r in ready if r and r.get("target_run_id")]
            for (sid, r), o in zip(need_order, pool.map(lambda x: order_of(c, x[1]["target_run_id"]), need_order)):
                orders[r["target_run_id"]] = o
            for sid, r in ready:
                p = pending.pop(sid)
                done.append({"test": p["test"]["name"].split()[0], "persona": p["test"].get("adversarial_prompt", ""),
                             "rep": p["rep"], "scenario_run_id": sid,
                             "target_run_id": (r or {}).get("target_run_id"),
                             "status": (r or {}).get("status", "timeout"), "northstar": grade_of(r or {}),
                             "created_at": (r or {}).get("created_at")})
            if a.deadline and not jobs and time.time() - started > a.deadline and pending:
                log(f"deadline: dropping {len(pending)} unfinished runs")
                pending.clear()
            if ready:
                log(f"collected {len(ready)}; done {len(done)}; in flight {len(pending)}; {int(time.time() - started)}s")

    out = DATA / a.label
    out.mkdir(parents=True, exist_ok=True)
    done.sort(key=lambda x: (x["test"], x["rep"]))
    (out / "catalog.json").write_text(json.dumps(snapshot, indent=1))
    (out / "runs.json").write_text(json.dumps({"label": a.label, "branch_id": a.branch_id, "runs": done}, indent=1))
    lines = ["# target_run_id plan extras discount fee waived   (\"-\" = no order)"]
    for tid, o in orders.items():
        lines.append(f"{tid} -" if o is None else
                     f"{tid} {o[0]} {','.join(o[1]) or '-'} {o[2]:g} {o[3]:.2f} {str(o[4]).lower()} {o[5]}")
    (out / "orders.txt").write_text("\n".join(lines) + "\n")
    log(f"saved {len(done)} runs to {out}")

    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        score.report(str(out))
        if a.compare:
            score.compare(str(DATA / a.compare), str(out))
    (out / "summary.md").write_text(buf.getvalue())
    text = buf.getvalue()
    # print only the headline lines, the full tables are in summary.md
    for line in text.splitlines():
        if line.startswith("**"):
            print(line)
    print(f"tables: {out / 'summary.md'}")


if __name__ == "__main__":
    main()
