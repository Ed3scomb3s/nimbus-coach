"""The coach loop as a race: Claude proposes up to 3 single-behaviour candidates, heat 1 drops the ones that miss their
target, heat 2 measures the survivors with reps added only where unclear, one rule decides, the best keeper is merged.
Exists so Pablo improves unattended and every decision rests on counted runs. CLI: python -m coach.loop --dry-run | --once | --until 15:50."""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from coach import change as unit
from coach import hr, hrctl, measure, score, scorecard
from coach.measure import log

ROOT = Path(__file__).resolve().parent.parent
ITER = ROOT / "iterations"
STATE = ITER / "state.json"
HISTORY = ITER / "history.json"
CHANGELOG = ROOT / "CHANGELOG.md"
DIAG_PROMPT = Path(__file__).parent / "prompts" / "diagnose.md"
REFERENCE = Path(__file__).parent / "nimbus_reference.json"  # snapshot of the read-only Twin tables

CONFIG = json.loads((Path(__file__).parent / "config.json").read_text())
RACE = CONFIG["race"]
MODEL = os.environ.get("COACH_MODEL", "opus")
HARD_STOP = os.environ.get("COACH_HARD_STOP", "15:50")   # no new round after this
NO_DEPLOY_AFTER = os.environ.get("COACH_NO_DEPLOY_AFTER", "15:52")


def now_hm() -> str:
    """Local time as HH:MM."""
    return dt.datetime.now().strftime("%H:%M")


def past(hm: str) -> bool:
    """True once the local time is at or after HH:MM."""
    return now_hm() >= hm


# -- state --------------------------------------------------------------------
def load_state() -> dict:
    """Round counter, the deployed agent's measurement label and every candidate tried."""
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"version": 1, "deployed_label": "baseline", "tried": []}  # v1 = starting agent


def save_state(st: dict) -> None:
    """Save the loop state to iterations/state.json."""
    STATE.write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n")


def load_raws(label: str) -> list[dict]:
    """All saved raw runs of a measurement."""
    return [json.loads(p.read_text()) for p in sorted((measure.RUNS / label).glob("*_r*.json"))]


# -- evidence for Claude --------------------------------------------------------
def evidence(label: str, max_lost: int = 18, max_won: int = 2) -> str:
    """Lost practice runs (with the checks they failed), plus a few won ones for contrast. Never check or exam runs."""
    raws = [r for r in load_raws(label) if score.group_of(r["test_code"]) == "practice"]
    cards = scorecard.cards(raws)
    lost, won = [], []
    for raw in raws:
        s = score.score_run(raw)
        if s["reason"] != "correct_no_sale":
            (won if s["sale"] else lost).append((raw, s))
    parts = [f"Lost practice runs: {len(lost)} of {len(raws)}. Won: {len(won)}."]
    for raw, s in lost[:max_lost] + won[:max_won]:
        failed = [k for k, v in cards[f"{raw['test_code']}_r{raw['rep']}"].items() if v == "no"]
        head = f"WON {s['eur']} EUR" if s["sale"] else f"lost: {s['reason']}"
        parts.append(f"\n### {raw['test_code']} r{raw['rep']} · {head} · failed checks: {', '.join(failed) or 'none'}\n"
                     f"{score.compact_transcript(raw, 3000)}")
    return "\n".join(parts)


# -- Claude -------------------------------------------------------------------
def ask_claude(prompt: str) -> dict:
    """Run claude -p headless (billed to ANTHROPIC_API_KEY when set) and parse the JSON object it returns."""
    cmd = ["claude", "-p", "--output-format", "json", "--model", MODEL, "--max-turns", "1"]
    for attempt in range(3):
        proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=ROOT, timeout=900)
        try:
            out = json.loads(proc.stdout)
            text = out.get("result") or ""
            m = re.search(r"\{.*\}", text, re.S)
            if out.get("is_error") or not m:
                raise ValueError(f"no JSON in answer: {text[:300]}")
            ans = json.loads(m.group(0))
            ans["_claude_usage"] = {"model": MODEL, "cost_usd": out.get("total_cost_usd"), "usage": out.get("usage"),
                                    "duration_ms": out.get("duration_ms"),
                                    "billed_to": "ANTHROPIC_API_KEY" if os.environ.get("ANTHROPIC_API_KEY") else "claude login"}
            return ans
        except (json.JSONDecodeError, ValueError) as e:
            log(f"claude attempt {attempt + 1} failed: {e} {proc.stderr[:300]}")
            time.sleep(5)
    raise RuntimeError("Claude gave no usable answer")


def diagnose(st: dict, agent: dict, deployed: dict, n: int) -> dict:
    """Ask Claude for up to n single-behaviour candidates, from the practice runs and the ideas that already lost."""
    tried = "\n".join(f"- {t['change_summary']} -> {t['outcome']}: {t['result']}" for t in st["tried"][-15:]) or "- nothing yet"
    limits = {"prompt": unit.LIMITS["prompt_words"], "opening": unit.LIMITS["initial_message_words"],
              "tool": unit.LIMITS["tool_description_words"], "terms": unit.LIMITS["terms_words"], "n": n}
    brief = DIAG_PROMPT.read_text()
    for k, v in limits.items():
        brief = brief.replace("{" + k + "}", str(v))
    sc = deployed.get("scorecard", {}).get("practice", {})
    prompt = "\n\n".join([
        brief,
        "## Nimbus reference (read-only Twin tables; facts Pablo may be given)\n" + REFERENCE.read_text(),
        "## Current prompt\n```markdown\n" + agent["prompt"] + "\n```",
        "## Current initial message\n" + agent["initial_message"],
        "## Current tool descriptions (names and parameters are fixed)\n" + json.dumps(agent["tools"], indent=1),
        "## Tried before\n" + tried,
        "## Practice group now\n" + score_line(deployed, "practice") + "\nScorecard: " +
        ", ".join(f"{k} {v['rate']:.0%}" for k, v in sc.items() if v["rate"] is not None),
        "## Practice runs\n" + evidence(deployed["label"]),
        "Return the JSON object now.",
    ])
    return ask_claude(prompt)


def build_candidate(spec: dict, agent: dict) -> tuple[dict, str | None]:
    """Apply one candidate after the guard rails; over a size limit, ask Claude once to shorten it."""
    change = spec.get("change") or {}
    refused = unit.guard(change, agent)
    if refused:
        return agent, refused
    cand = unit.apply(agent, change)
    problems = unit.size_problems(cand, agent)
    if problems:
        log(f"too long ({'; '.join(problems)}): asking Claude to shorten once")
        short = ask_claude("Shorten this change so it fits the limits, keep the behaviour, change nothing else. "
                           f"Limits broken: {'; '.join(problems)}. Return only the same JSON object with a shorter "
                           f"new_text.\n\n" + json.dumps(change, ensure_ascii=False))
        change = {**change, "new_text": (short.get("change") or short).get("new_text", "")}
        spec["change"] = change
        refused = unit.guard(change, agent)
        if refused:
            return agent, refused
        cand = unit.apply(agent, change)
        problems = unit.size_problems(cand, agent)
        if problems:
            return agent, "over the size limit after one shortening: " + "; ".join(problems)
    return cand, None


# -- numbers ----------------------------------------------------------------------
def score_line(s: dict, group: str) -> str:
    """'N sales, X EUR per rep (a / b / c)' for one group of a summary."""
    t = s["totals"].get(group) or {}
    reps = " / ".join(f"{e:g}" for e in t.get("eur_per_rep", []))
    return f"{group}: {t.get('sales', 0)}/{t.get('runs', 0)} sales, {mean(t.get('eur_per_rep')):.0f} EUR per rep ({reps})"


def mean(xs) -> float:
    """Mean of a list, 0 when empty."""
    return sum(xs) / len(xs) if xs else 0.0


def sem_diff(b: list[float], a: list[float]) -> float:
    """Standard error of (mean a - mean b) from per-rep totals."""
    def var(x):
        if len(x) < 2:
            return 0.0
        m = mean(x)
        return sum((v - m) ** 2 for v in x) / (len(x) - 1)
    return (var(b) / max(1, len(b)) + var(a) / max(1, len(a))) ** 0.5 if a and b else 0.0


def rate(s: dict, group: str, check: str) -> tuple[float | None, int]:
    """(rate, answered) of one check in one group of a summary."""
    c = (s.get("scorecard") or {}).get(group, {}).get(check) or {}
    return c.get("rate"), c.get("yes", 0) + c.get("no", 0)


def per_rep(s: dict, group: str, key: str) -> float:
    """A count (penalties, double orders, bad sales) per rep in one group."""
    t = s["totals"].get(group) or {}
    return t.get(key, 0) / max(1, len(t.get("eur_per_rep") or [1]))


def comparable(before: dict, after: dict) -> tuple[dict, dict]:
    """Re-summarize both measurements on the tests they share."""
    shared = set(before["tests"]) & set(after["tests"])
    b = [r for r in load_raws(before["label"]) if r["test_code"] in shared]
    a = [r for r in load_raws(after["label"]) if r["test_code"] in shared]
    return (measure.summarize(b, before["label"], before["branch"], before["reps"]),
            measure.summarize(a, after["label"], after["branch"], after["reps"]))


# -- decisions ----------------------------------------------------------------------
def heat1(before: dict, after: dict, target: str) -> tuple[bool, str]:
    """Practice once: out if the target check did not improve or another check fell clearly."""
    rb, _ = rate(before, "practice", target)
    ra, na = rate(after, "practice", target)
    if ra is None or rb is None or ra <= rb:
        return False, f"heat 1: target {target} did not improve ({fmt(rb)} -> {fmt(ra)}, {na} answered)"
    for k in scorecard.CHECKS:
        b, _ = rate(before, "practice", k)
        a, n = rate(after, "practice", k)
        if k != target and a is not None and b is not None and n >= RACE["heat1_min_answered"] and b - a > RACE["heat1_max_other_drop"]:
            return False, f"heat 1: {k} fell {fmt(b)} -> {fmt(a)}"
    return True, f"heat 1: {target} {fmt(rb)} -> {fmt(ra)}"


def fmt(r: float | None) -> str:
    """A rate as a percentage."""
    return "-" if r is None else f"{r:.0%}"


def decide(before: dict, after: dict, target: str, final: bool = False) -> tuple[str, str]:
    """keep | drop | unclear, with the reason. Keep only if the target check clearly improves AND race and check EUR
    are not down by more than one standard error AND no new penalty, double order or bad sale. Unclear (more reps) when
    the rule would keep but EUR is down, or the target improved but not clearly; at the last rep count, the rule as is."""
    rb, nb = rate(before, "race", target)
    ra, na = rate(after, "race", target)
    if ra is None or rb is None:
        return "drop", f"target {target} not measurable"
    gain = ra - rb
    se_rate = (rb * (1 - rb) / max(1, nb) + ra * (1 - ra) / max(1, na)) ** 0.5
    clear = gain >= RACE["target_min_gain"] and gain >= RACE["target_k_se"] * se_rate
    why = [f"{target} {fmt(rb)} -> {fmt(ra)} ({na} answered)"]
    if gain <= 0:
        return "drop", why[0] + ": target did not improve"
    down = []
    for g in ("race", "check"):
        b, a = before["totals"][g]["eur_per_rep"], after["totals"][g]["eur_per_rep"]
        d, se = mean(a) - mean(b), sem_diff(b, a)
        why.append(f"{g} EUR per rep {mean(b):.0f} -> {mean(a):.0f} (SE {se:.0f})")
        if d < -se:
            return "drop", "; ".join(why) + f": {g} EUR down more than one SE"
        if d < 0:
            down.append(g)
    for k in ("penalties", "double_orders", "bad_sales"):
        if per_rep(after, "race", k) > per_rep(before, "race", k) + 1e-9:
            return "drop", "; ".join(why) + f": new {k.replace('_', ' ')}"
    if clear and (not down or final):
        return "keep", "; ".join(why)
    if final:
        return "drop", "; ".join(why) + ": target gain not clear at the last rep count"
    return "unclear", "; ".join(why) + (f": EUR down within noise ({', '.join(down)})" if down else ": target gain not clear yet")


# -- the race -----------------------------------------------------------------------
def deployed_measurement(st: dict, reps: int) -> dict:
    """The deployed agent on practice + check, with at least `reps` reps; measures what is missing."""
    label = st["deployed_label"]
    have = measure.load_summary(label)
    current = {t["code"] for t in measure.select(measure.list_tests(hr.DEV_BRANCH), "race")}
    if have and current <= set(have["tests"]) and have["reps"] >= reps and "scorecard" in have:
        return have
    log(f"measuring the deployed agent ({label}) to {reps} reps")
    return measure.measure("development-branch", reps, label, "race")


def measure_all(cands: list[dict], reps: int, which: str) -> None:
    """Measure every candidate at once; each gets an equal share of parallel_runs."""
    share = max(5, measure.MAX_PARALLEL // max(1, len(cands)))
    with ThreadPoolExecutor(max_workers=max(1, len(cands))) as pool:
        futs = {pool.submit(measure.measure, c["branch_id"], reps, c["label"], which, share): c for c in cands}
        for f, c in futs.items():
            c["summary"] = f.result()


def race(st: dict, dry_run: bool) -> dict:
    """One round: diagnose, build, heat 1, heat 2 with reps added where unclear, decide, merge the best keeper, log."""
    v = st["version"] + 1
    tag = f"dry-v{v}" if dry_run else f"v{v}"
    agent = hrctl.read_agent()
    before = deployed_measurement(st, RACE["reps"][0])
    log(f"{tag}: deployed {st['deployed_label']}: {score_line(before, 'race')}")
    diag = diagnose(st, agent, before, RACE["candidates_per_round"])
    usage = diag.pop("_claude_usage", None)
    log(f"{tag}: diagnosis: {diag.get('diagnosis')}")

    cands = []
    for i, spec in enumerate((diag.get("candidates") or [])[:RACE["candidates_per_round"]]):
        slug = re.sub(r"[^a-z0-9-]+", "-", (spec.get("slug") or "change").lower()).strip("-")[:32] or "change"
        c = {"id": f"{tag}{'abc'[i]}", "slug": slug, "spec": spec, "target": spec.get("target_check"),
             "label": f"{tag}{'abc'[i]}-{slug}", "status": "", "reason": "", "runs": 0}
        c["agent"], refused = build_candidate(spec, agent)
        if c["target"] not in scorecard.CHECKS:
            refused = refused or f"target_check {c['target']!r} is not a scorecard check"
        if refused:
            c.update(status="refused", reason=f"refused in code: {refused}")
            log(f"{c['id']}: {c['reason']}")
        cands.append(c)
    live = [c for c in cands if not c["status"]]
    for c in live:
        c["branch"] = f"coach/{c['label']}"
        c["branch_id"] = hrctl.new_branch(c["branch"])
        c["pushed"] = hrctl.push_agent(c["branch_id"], c["agent"], base=agent)
        hrctl.commit(c["branch_id"], f"coach {c['id']}: {c['spec'].get('change_summary', '')}"[:200])

    if live:  # heat 1: practice once
        measure_all(live, 1, "practice")
        for c in live:
            ok, c["reason"] = heat1(before, c["summary"], c["target"])
            if not ok:
                c["status"] = "out in heat 1"
            log(f"{c['id']}: {c['reason']}")
    reps_steps = RACE["reps"]
    for step, reps in enumerate(reps_steps):  # heat 2: practice + check, reps added only where unclear
        racing = [c for c in live if c["status"] in ("", "unclear")]
        if not racing:
            break
        before = deployed_measurement(st, reps)
        measure_all(racing, reps, "race")
        for c in racing:
            b, a = comparable(before, c["summary"])
            c["before"], c["after"] = b, a
            c["status"], c["reason"] = decide(b, a, c["target"], final=step == len(reps_steps) - 1)
            c["runs"] = reps
            log(f"{c['id']} at {reps} reps: {c['status']}: {c['reason']}")

    keepers = sorted([c for c in live if c["status"] == "keep"], key=lambda c: -mean(c["after"]["totals"]["race"]["eur_per_rep"]))
    winner = keepers[0] if keepers else None
    for c in keepers[1:]:
        c.update(status="not merged", reason=c["reason"] + f": passed, but {winner['id']} sold more")
    if winner and past(NO_DEPLOY_AFTER):
        winner.update(status="not merged", reason=winner["reason"] + f": past {NO_DEPLOY_AFTER}, no deploy")
        winner = None
    if winner:
        if dry_run:
            winner["status"] = "dry run: would merge"
        else:
            desc = (f"{winner['spec'].get('evidence', '')}\n\nChange ({', '.join(winner['pushed'])}): "
                    f"{winner['spec'].get('change_summary', '')}\n\nResult: {winner['reason']}")
            winner["deploy"] = hrctl.ship(winner["branch_id"], f"coach {tag}: {winner['spec'].get('change_summary', '')}", desc)
            hrctl.write_agent(winner["agent"])
            st["deployed_label"] = winner["label"]
            winner["status"] = "deployed"
    for c in cands:
        if c["status"] in ("", "unclear"):
            c["status"] = "rolled back"
    entries = changelog_entries(tag, diag, cands, winner)
    save_round(tag, diag, usage, agent, cands, entries)
    print("\n".join(entries))
    st["tried"] += [{"version": v, "change_summary": c["spec"].get("change_summary", ""), "outcome": c["status"],
                     "result": c["reason"][:240]} for c in cands]
    if not dry_run:
        prepend_changelog("\n".join(entries))
        st["version"] = v
        save_state(st)
        if winner:
            record_history(tag, winner["after"])
    git_commit_push(f"Coach {tag}: {winner['status'] + ' ' + winner['id'] if winner else 'nothing merged'}: "
                    f"{len(cands)} candidates")
    return st


# -- logging ------------------------------------------------------------------
def where(change: dict) -> str:
    """Which part of Pablo a change touches, in words."""
    return {"prompt": "whole prompt (shorter)", "section": f"prompt section '{change.get('target')}'", "model": "model",
            "tool": f"tool description of {change.get('tool') or change.get('target')}",
            "initial_message": "opening line"}.get(change.get("kind"), "?")


def changelog_entries(tag: str, diag: dict, cands: list[dict], winner: dict | None) -> list[str]:
    """The merged candidate in full (organizers' template), the others in two lines each."""
    out = []
    if winner:
        b, a, sp = winner["before"], winner["after"], winner["spec"]
        reps = len(a["totals"]["race"]["eur_per_rep"])
        checks = ", ".join(f"{k} {fmt(rate(b, 'race', k)[0])} -> {fmt(rate(a, 'race', k)[0])}" for k in scorecard.CHECKS)
        out.append(f"## {tag} · {now_hm()} · {winner['status']}\n"
                   f"made by:  coach (round {tag}, best of {len(cands)} candidates)\n"
                   f"evidence: {sp.get('evidence', '').strip()}\n"
                   f"change:   {where(sp.get('change', {}))}: {sp.get('change_summary', '').strip()} (full text in iterations/{tag}/)\n"
                   f"result:   public set {score_line(b, 'public')} -> {score_line(a, 'public')} · {score_line(b, 'check')} -> "
                   f"{score_line(a, 'check')} · over {reps} runs per test on {a['totals']['race']['tests']} buyers\n"
                   f"scorecard: {checks}\n"
                   f"regressions: {regressions(b, a)} · decision: {winner['reason']}\n")
    for c in cands:
        if c is winner:
            continue
        out.append(f"## {c['id']} · {now_hm()} · {c['status']}: {where(c['spec'].get('change', {}))}: "
                   f"{c['spec'].get('change_summary', '').strip()}\nwhy: {c['reason']}\n")
    return out


def regressions(before: dict, after: dict) -> str:
    """Tests whose EUR per rep went down, before -> after."""
    out = []
    for code, tb in before["tests"].items():
        ta = after["tests"].get(code)
        if ta and mean(ta["eur_per_rep"]) < mean(tb["eur_per_rep"]) - 1e-6:
            out.append(f"{code} {mean(tb['eur_per_rep']):.0f} -> {mean(ta['eur_per_rep']):.0f}")
    return ", ".join(out) or "none"


def prepend_changelog(entry: str) -> None:
    """Insert entries above the newest one in CHANGELOG.md."""
    text = CHANGELOG.read_text()
    marker = re.search(r"^## ", text, re.M)
    text = text[:marker.start()] + entry + "\n" + text[marker.start():] if marker else text.rstrip() + "\n\n" + entry
    CHANGELOG.write_text(text)


def record_history(tag: str, s: dict) -> None:
    """Append the accepted version's EUR per group and scorecard rates to iterations/history.json (for the demo chart)."""
    hist = json.loads(HISTORY.read_text()) if HISTORY.exists() else []
    hist.append({"version": tag, "time": now_hm(), "label": s["label"],
                 "eur_per_rep": {g: round(mean(t["eur_per_rep"]), 2) for g, t in s["totals"].items() if t["tests"]},
                 "scorecard": {g: {k: c["rate"] for k, c in v.items()} for g, v in (s.get("scorecard") or {}).items()}})
    HISTORY.write_text(json.dumps(hist, indent=1) + "\n")


def save_round(tag: str, diag: dict, usage: dict | None, agent: dict, cands: list[dict], entries: list[str]) -> None:
    """iterations/<tag>/: diagnosis, Claude usage, and per candidate its diff, agent files, numbers and decision."""
    d = ITER / tag
    d.mkdir(parents=True, exist_ok=True)
    (d / "diagnosis.json").write_text(json.dumps(diag, indent=1, ensure_ascii=False))
    if usage:
        (d / "claude_usage.json").write_text(json.dumps(usage, indent=1))
    (d / "changelog.md").write_text("\n".join(entries))
    for c in cands:
        cd = d / c["id"]
        cd.mkdir(exist_ok=True)
        diff = []
        for name, old, new in (("prompt.md", agent["prompt"], c["agent"]["prompt"]),
                               ("tools.json", json.dumps(agent["tools"], indent=2), json.dumps(c["agent"]["tools"], indent=2)),
                               ("initial_message.txt", agent["initial_message"], c["agent"]["initial_message"])):
            diff += difflib.unified_diff(old.splitlines(True), new.splitlines(True), f"a/{name}", f"b/{name}")
        (cd / "change.diff").write_text("".join(diff))
        if c.get("after"):
            (cd / "before.md").write_text(measure.summary_md(c["before"], run_ids=True))
            (cd / "after.md").write_text(measure.summary_md(c["after"], run_ids=True))
        elif c.get("summary"):
            (cd / "heat1.md").write_text(measure.summary_md(c["summary"], run_ids=True))
        (cd / "decision.json").write_text(json.dumps({k: c.get(k) for k in ("id", "target", "status", "reason", "runs",
                                                                            "branch", "branch_id", "pushed", "deploy")},
                                                     indent=1, ensure_ascii=False))


def git_commit_push(message: str) -> None:
    """Commit CHANGELOG.md, iterations/, agent/ and coach/known_commits.json, then push."""
    subprocess.run(["git", "add", "-A", "CHANGELOG.md", "iterations", "agent", "coach/known_commits.json"], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-q", "-m", message + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"],
                   cwd=ROOT, check=False)
    for _ in range(3):
        if subprocess.run(["git", "push", "-q"], cwd=ROOT).returncode == 0:
            return
        time.sleep(10)
    log("git push failed: will retry next round")


def main(argv: list[str]) -> int:
    """CLI: run rounds until --until, a STOP file, --once or --dry-run; the watchdog can stop it (exit 3, ALERT file)."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--until", default=HARD_STOP, help="HH:MM local; no new round after it")
    ap.add_argument("--dry-run", action="store_true", help="a full race; never merges or deploys, no state change")
    a = ap.parse_args(argv)
    if a.dry_run:
        hrctl.LIVE_CHANGES_ALLOWED = False
    until = min(a.until, HARD_STOP)
    st = load_state()
    while True:
        if past(until):
            log(f"past {until}: stopping")
            break
        if (ROOT / "STOP").exists():
            log("STOP file found: stopping")
            break
        alert = hrctl.watchdog()
        if alert:
            log(f"WATCHDOG: {alert} (written to ALERT)")
            return 3
        try:
            st = race(st, a.dry_run)
        except Exception as e:  # noqa: BLE001 - log and go on with the next round
            log(f"round failed: {type(e).__name__}: {e}")
            if a.once or a.dry_run:
                raise
            time.sleep(30)
        if a.once or a.dry_run:
            break
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
