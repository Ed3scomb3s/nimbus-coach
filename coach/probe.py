"""Probes how many test runs HappyRobot takes at once: runs batches of N on a side branch, records duration and errors.
Exists to set parallel_runs in coach/config.json from measured numbers, not from the guide's 20. CLI: python -m coach.probe 40 60 100."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from coach import hr, hrctl, measure, score
from coach.measure import log

OUT = Path(__file__).resolve().parent.parent / "iterations" / "batch_probe.json"


def probe(size: int, branch_id: str, tests: list[dict]) -> dict:
    """Run `size` runs at once (tests cycled), return duration and error counts."""
    jobs = [(tests[i % len(tests)], i // len(tests) + 1) for i in range(size)]
    label = f"probe-{size}-{time.strftime('%H%M')}"
    t0 = time.time()
    raws = measure.run_jobs(jobs, branch_id, measure.RUNS / label, parallel=size)
    took = round(time.time() - t0)
    scored = [score.score_run(r) for r in raws]
    errors = sum(s["reason"] == "run_error" for s in scored) + (size - len(raws))
    ungraded = sum(s["northstar"] is None for s in scored)
    res = {"size": size, "seconds": took, "runs_back": len(raws), "errors": errors, "ungraded": ungraded,
           "label": label, "at": time.strftime("%H:%M")}
    log(f"probe {size}: {res}")
    return res


def main(argv: list[str]) -> int:
    """CLI: probe each size in turn on branch coach/probe-batch, append to iterations/batch_probe.json."""
    sizes = [int(a) for a in argv] or [40, 60, 100]
    try:
        branch_id = measure.resolve_branch("coach/probe-batch")
    except SystemExit:
        branch_id = hrctl.new_branch("coach/probe-batch")
    tests = measure.select(measure.list_tests(branch_id), "race")
    results = json.loads(OUT.read_text()) if OUT.exists() else []
    for n in sizes:
        results.append(probe(n, branch_id, tests))
        OUT.write_text(json.dumps(results, indent=1) + "\n")
    print(json.dumps(results, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
