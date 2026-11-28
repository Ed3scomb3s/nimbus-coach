"""race.rollback_check: a kept change that sells less in the next round is put back through hrctl.ship(); off by default;
an error inside never stops the round; a market change between the two sets skips it. HappyRobot stubbed, as in the smoke test."""
from coach import loop
from tests.test_round_smoke import stubbed  # noqa: F401 - the fixture


def two_rounds(stubbed, monkeypatch, on=True, worse=False, market=False, broken=False):  # noqa: F811
    """Round v3 keeps the 'needs' lane (sells 80 % against 30 %); round v4 runs with the kept agent as control."""
    monkeypatch.setitem(loop.RACE, "rollback_check", on)
    lines, written, entries, verified = [], [], [], []
    monkeypatch.setattr(loop, "log", lambda m: lines.append(m))
    monkeypatch.setattr(loop.hrctl, "write_agent", lambda a: written.append(a))
    monkeypatch.setattr(loop.hrctl, "verify_deployed", lambda: verified.append(1) or (True, {"live_commit": "c-9"}))
    monkeypatch.setattr(loop, "prepend_changelog", lambda t: entries.append(t))
    monkeypatch.setattr(loop, "market_between", lambda old, new: market)
    fake = loop.load_raws

    def load(label, after=0):  # the kept agent sells nothing in round v4
        out = fake(label, after)
        return {b: [dict(x, eur=0.0, sale=False) for x in xs] for b, xs in out.items()} if worse and label == "v4-control" else out
    monkeypatch.setattr(loop, "load_raws", load)
    if broken:
        monkeypatch.setattr(loop.hrctl, "fresh_branch",
                            lambda n: (_ for _ in ()).throw(RuntimeError("platform down")) if "rollback" in n else (n, f"id-{n}"))
    old = loop.hrctl.read_agent()
    st = loop.race({"version": 2, "deployed_label": "x", "tried": [], "rounds": 1}, dry_run=False, mode="normal")
    assert len(stubbed["shipped"]) == 1 and st["deployed_label"] != "x"
    st = loop.race(st, dry_run=False, mode="normal")
    return st, {"lines": lines, "written": written, "entries": entries, "verified": verified, "old": old}


def test_a_kept_change_that_sells_less_is_rolled_back(stubbed, monkeypatch):  # noqa: F811
    st, r = two_rounds(stubbed, monkeypatch, worse=True)
    assert len(stubbed["shipped"]) == 2 and stubbed["shipped"][1][1] == "coach v4: roll back v3"
    assert "id-coach/v4-rollback" in stubbed["pushed"] and r["written"][-1] == r["old"] and r["verified"]
    assert st["deployed_label"] == "x" and st["control_labels"] == [] and "rollback" not in st
    back = [t for t in st["tried"] if t["outcome"] == "rolled back after deploy"]
    assert len(back) == 1 and back[0]["version"] == 3 and "z -" in back[0]["result"]
    entry = r["entries"][-1]
    assert entry.startswith("## v4 · ") and "rolled back: c" in entry and "EUR per rep on 35 buyers" in entry
    assert "deployment checked" in entry and "210 calls of the new one in v4" in entry
    v4 = [t for t in st["tried"] if t["version"] == 4]
    assert v4 and all(t["outcome"] == "stopped: live agent rolled back" for t in v4)  # the round ended after heat 1
    assert not any(i.startswith("v4") and r_ > 2 for i, r_, _ in stubbed["measured"] if not i.endswith("0"))


def test_a_kept_change_that_does_not_sell_less_stays(stubbed, monkeypatch):  # noqa: F811
    st, r = two_rounds(stubbed, monkeypatch)
    assert "id-coach/v4-rollback" not in stubbed["pushed"] and not r["verified"]
    assert st["rollback"]["version"] == 4 and st["rollback"]["old_label"].startswith("v3")  # v3 checked once; v4's keep is next
    assert any("kept change of v3 checked on 210 fresh calls: z " in x and x.endswith("stays") for x in r["lines"])
    assert "kept change of v3 checked on 210 fresh calls" in r["entries"][-1].splitlines()[0]
    assert len(stubbed["shipped"]) == 2  # round v4 goes on as today and keeps its own lane


def test_switch_off_is_todays_round(stubbed, monkeypatch):  # noqa: F811
    st, r = two_rounds(stubbed, monkeypatch, on=False, worse=True)
    assert "rollback" not in st and set(st) <= {"version", "deployed_label", "tried", "rounds", "control_labels", "runner_ups"}
    assert not r["verified"] and not any("rollback" in b for b in stubbed["pushed"])
    assert not any("kept change" in x or "rollback" in x for x in r["lines"])
    assert not any(t["outcome"] == "rolled back after deploy" for t in st["tried"])


def test_an_error_inside_the_check_never_stops_the_round(stubbed, monkeypatch):  # noqa: F811
    st, r = two_rounds(stubbed, monkeypatch, worse=True, broken=True)
    assert any(x.startswith("rollback check failed: RuntimeError: platform down") for x in r["lines"])
    assert len(stubbed["shipped"]) == 2 and st["version"] == 4  # the round went on to heat 2 and kept its own lane
    assert st["rollback"]["version"] == 4 and not any(t["outcome"] == "rolled back after deploy" for t in st["tried"])
    assert not any(t["outcome"] == "stopped: live agent rolled back" for t in st["tried"])


def test_a_market_change_between_the_two_sets_skips_the_check(stubbed, monkeypatch):  # noqa: F811
    st, r = two_rounds(stubbed, monkeypatch, worse=True, market=True)
    assert "id-coach/v4-rollback" not in stubbed["pushed"] and st["rollback"]["version"] == 4
    assert any("kept change of v3 not checked: the market changed" in x for x in r["lines"])


def test_market_between_reads_the_call_times():
    at = lambda t: {"meta": {"created_at": f"2026-11-28T{t}:00"}}  # noqa: E731
    assert loop.market_between([at("12:10"), at("12:30")], [at("13:00")])
    assert not loop.market_between([at("12:50")], [at("13:00")])
    assert not loop.market_between([at("12:10")], [at("12:20")])
