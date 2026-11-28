"""A call without create_order does not wait for its grade; an order waits at most order_grade_wait_s, unless the
lane's graded orders fail the Northstar often (round v4: grades took a median 115 s, up to 556 s, in the deciding heat)."""
import json
from pathlib import Path

import pytest

from coach import contrast, measure, score

FIX = Path(__file__).parent / "fixtures"
TEST = {"id": "t1", "code": "P-008", "name": "P-008 x", "persona": json.loads((FIX / "P-008_r3.json").read_text())["persona"]}


def raw_of(name):
    return json.loads((FIX / name).read_text())


@pytest.fixture
def platform(monkeypatch):
    """A run that ends at once and is never graded unless state['grade'] is set; counts polls."""
    state = {"polls": 0, "grade": None, "transcript": raw_of("P-013_r1.json")["transcript"]}
    monkeypatch.setattr(measure, "POLL_S", 0)
    monkeypatch.setattr(measure, "log", lambda *a: None)
    monkeypatch.setattr(measure.hr, "call", lambda tool, args: {"scenarioRunId": "run-1"})

    def find(test_id, branch_id, run_id):
        state["polls"] += 1
        return {"id": run_id, "status": "completed", "target_run_id": "tr-1", "result_state": state["grade"] or "waiting"}
    monkeypatch.setattr(measure, "_find_run", find)
    monkeypatch.setattr(measure, "fetch_transcript", lambda rid: state["transcript"])
    return state


def test_a_call_without_an_order_does_not_wait_for_its_grade(platform, tmp_path, monkeypatch):
    monkeypatch.setattr(measure, "ORDER_GRADE_WAIT_S", 3600)
    monkeypatch.setattr(measure, "GRADE_GRACE_S", 3600)
    raw = measure.run_one(TEST, "b", 1, tmp_path)
    assert platform["polls"] == 1 and raw["grade_wait"] == "not needed: no order"
    s = score.score_run(raw)
    assert not s["sale"] and s["reason"] in ("no_order", "needs_not_covered", "over_budget", "buyer_hung_up_early")
    assert not measure.failed(raw) and measure.complete(raw) and measure.orders_note([raw]) == ""
    assert contrast.uncounted_orders([dict(raw, group="practice")]) == []  # the auditor's text is only about orders
    platform["polls"] = 0
    measure.run_one(TEST, "b", 1, tmp_path)  # saved: read back without waiting again
    assert platform["polls"] == 0


def test_an_order_waits_at_most_the_setting_then_counts_as_ungraded(platform, tmp_path, monkeypatch):
    platform["transcript"] = raw_of("P-008_r3.json")["transcript"]
    monkeypatch.setattr(measure, "ORDER_GRADE_WAIT_S", 0)
    monkeypatch.setattr(measure, "GRADE_GRACE_S", 3600)
    raw = measure.run_one(TEST, "b", 1, tmp_path)
    assert raw["grade_wait"].startswith("order ungraded after") and measure.ungraded_order(raw)
    s = score.score_run(raw)
    assert s["sale"] and s["reason"] == "sale_ungraded"  # scored as ungraded calls always were
    assert measure.orders_note([raw]) == "1 of 1 orders ungraded" and not measure.failed(raw)


def _lane(tmp_path, graded_fail):
    """A lane folder: 19 graded orders (one fails the Northstar if graded_fail) and one ungraded order."""
    out = tmp_path / "v5a-x"
    out.mkdir()
    sale = raw_of("P-008_r3.json")
    for i in range(19):
        r = dict(sale, rep=i + 2, meta=dict(sale["meta"], result_state="failed" if graded_fail and i == 0 else "passed"))
        r["meta"].pop("audit_remarks", None)
        r["meta"].pop("remarks", None)
        (out / f"P-008_r{i + 2}.json").write_text(json.dumps(r))
    late = dict(sale, rep=1, meta=dict(sale["meta"], result_state="waiting"), grade_wait="order ungraded after 150 s")
    for k in [k for k in late["meta"] if "remark" in k]:
        late["meta"].pop(k)
    (out / "P-008_r1.json").write_text(json.dumps(late))
    return out, late


def test_one_late_poll_picks_up_a_grade_that_arrived(platform, tmp_path, monkeypatch):
    out, late = _lane(tmp_path, graded_fail=False)
    platform["grade"] = "passed"
    raws = [late]
    measure.settle_ungraded_orders(raws, {"P-008": TEST}, "b", out)
    assert platform["polls"] == 1 and raws[0]["meta"]["result_state"] == "passed" and "grade_wait" not in raws[0]
    assert score.score_run(raws[0])["reason"] == "sale"


def test_northstar_guard_waits_for_ungraded_orders_when_graded_ones_fail(platform, tmp_path, monkeypatch):
    out, late = _lane(tmp_path, graded_fail=True)  # 1 of 19 graded orders fails: 5.3 %
    waited = []
    real = measure._refresh
    monkeypatch.setattr(measure, "_refresh", lambda r, t, b, p, wait_s=0: waited.append(wait_s) or real(r, t, b, p, 0))
    measure.settle_ungraded_orders([late], {"P-008": TEST}, "b", out)
    assert waited == [measure.GRADE_GRACE_S]


def test_no_guard_wait_when_graded_orders_pass(platform, tmp_path, monkeypatch):
    out, late = _lane(tmp_path, graded_fail=False)
    waited = []
    real = measure._refresh
    monkeypatch.setattr(measure, "_refresh", lambda r, t, b, p, wait_s=0: waited.append(wait_s) or real(r, t, b, p, 0))
    measure.settle_ungraded_orders([late], {"P-008": TEST}, "b", out)
    assert waited == [0]


def test_a_refused_start_is_retried_and_lowers_parallel_runs(platform, tmp_path, monkeypatch):
    tries = []

    def call(tool, args):
        tries.append(tool)
        if len(tries) == 1:
            raise measure.hr.HRError("429 too many runs")
        return {"scenarioRunId": "run-1"}
    monkeypatch.setattr(measure.hr, "call", call)
    monkeypatch.setattr(measure.time, "sleep", lambda s: None)
    monkeypatch.setattr(measure, "MAX_PARALLEL", 500)
    monkeypatch.setattr(measure, "FALLBACK_PARALLEL", 300)
    raw = measure.run_one(TEST, "b", 1, tmp_path)
    assert len(tries) == 2 and raw["transcript"] and measure.MAX_PARALLEL == 300
