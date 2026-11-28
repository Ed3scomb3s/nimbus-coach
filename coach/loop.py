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
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from coach import change as unit
from coach import contrast, hr, hrctl, measure, rule, score, scorecard, spend
from coach.measure import log

ROOT = Path(__file__).resolve().parent.parent
ITER = ROOT / "iterations"
STATE = ITER / "state.json"
HISTORY = ITER / "history.json"
CHANGELOG = ROOT / "CHANGELOG.md"
DIAG_PROMPT = Path(__file__).parent / "prompts" / "diagnose.md"
VARIANT_PROMPT = Path(__file__).parent / "prompts" / "variant.md"
QUESTIONS = Path(__file__).parent / "questions.json"
IDEAS = Path(__file__).parent / "ideas.json"  # backlog the diagnosis also draws from; each marked tried with its round
CONFIG_FILE = Path(__file__).parent / "config.json"
REFERENCE = Path(__file__).parent / "nimbus_reference.json"  # snapshot of the read-only Twin tables

CONFIG = json.loads(CONFIG_FILE.read_text())
RACE = CONFIG["race"]
MODEL = os.environ.get("COACH_MODEL", CONFIG["coach_model"])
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


def load_raws(label: str, after: int = 0) -> list[dict]:
    """Saved calls of a label; with `after`, only reps above it (the calls made after a lane was nominated)."""
    raws = [json.loads(p.read_text()) for p in sorted((measure.RUNS / label).glob("*_r*.json"))]
    return [r for r in raws if int(r.get("rep") or 0) > after] if after else raws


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
    # No tools, no MCP servers, no personal or project settings: the answer depends on the prompt alone, and a
    # call does not carry (or pay for) the settings of whoever runs the coach.
    cmd = ["claude", "-p", "--output-format", "json", "--model", MODEL, "--max-turns", "1", "--tools", "",
           "--strict-mcp-config", "--safe-mode", "--no-session-persistence",
           "--system-prompt", "You answer with one JSON object and nothing else. You have no tools."]
    for attempt in range(3):
        proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=ROOT, timeout=900)
        try:
            out = json.loads(proc.stdout)
            text = out.get("result") or ""
            m = re.search(r"\{.*\}", text, re.S)
            if out.get("is_error") or not m:
                raise ValueError(f"no JSON in answer ({out.get('subtype')}): {text[:300]}")
            ans = json.loads(m.group(0))
            spend.add(out.get("total_cost_usd") or 0, f"claude -p {MODEL}")
            return ans
        except (json.JSONDecodeError, ValueError) as e:
            log(f"claude attempt {attempt + 1} failed: {e} {proc.stderr[:300]}")
            time.sleep(5)
    raise RuntimeError("Claude gave no usable answer")


def context(st: dict, agent: dict, deployed: dict, reality: str) -> str:
    """What Claude sees every time: Nimbus facts, the agent, what each tool really does, targets, tries, practice runs."""
    tried = "\n".join(f"- {t['change_summary']} -> {t['outcome']}: {t['result']}" for t in st["tried"][-15:]) or "- nothing yet"
    settled = [q for q in json.loads(QUESTIONS.read_text()) if q["status"] == "settled"]
    sc = deployed.get("scorecard", {}).get("practice", {})
    return "\n\n".join([
        "## Nimbus reference (read-only Twin tables; facts Pablo may be given)\n" + REFERENCE.read_text(),
        "## Current prompt\n```markdown\n" + agent["prompt"] + "\n```",
        "## Current initial message\n" + agent["initial_message"],
        "## Current tool descriptions (names and parameters are fixed)\n" + json.dumps(agent["tools"], indent=1),
        "## What each tool really does (read from the workflow now)\n" + reality,
        "## Targets (sizes in words, and what experiments settled)\n" + json.dumps(CONFIG["targets"], ensure_ascii=False) +
        "".join(f"\n- {q['question']} {q['answer']} ({q['evidence']})" for q in settled),
        "## Tried before\n" + tried,
        "## Ideas backlog (untried ideas from research; name the id in idea_id if a candidate uses one)\n" + open_ideas(),
        "## Practice group now\n" + score_line(deployed, "practice") + "\nScorecard: " +
        ", ".join(f"{k} {v['rate']:.0%}" for k, v in sc.items() if v["rate"] is not None),
        contrast.for_diagnosis([st["deployed_label"], *st.get("control_labels", [])]),  # the live agent's practice calls
        "## Practice runs\n" + evidence(deployed["label"]),
    ])


MODEL_ONLY = {"R7": "claude"}  # an idea written for one family of models is offered only while that family plays Pablo


def open_ideas() -> str:
    """Untried ideas about Pablo from coach/ideas.json, one per line (coach and measurement ideas are for us)."""
    ideas = json.loads(IDEAS.read_text()) if IDEAS.exists() else []
    live_model = CONFIG["targets"].get("model") or ""  # set when a model race is won; the starting model is not Claude
    return "\n".join(f"- {i['id']} ({i.get('kind', '')}): {i['idea']} · test: {i.get('test', '')}"
                     for i in ideas if i.get("status", "open") == "open" and i.get("kind") == "pablo"
                     and live_model.startswith(MODEL_ONLY.get(i["id"], ""))) or "- none"


def mark_ideas(cands: list[dict], tag: str) -> None:
    """Mark every idea a candidate used as tried in this round, with its outcome."""
    used = {c["spec"].get("idea_id"): c for c in cands if c["spec"].get("idea_id")}
    if not used or not IDEAS.exists():
        return
    ideas = json.loads(IDEAS.read_text())
    for i in ideas:
        if i["id"] in used:
            i["status"] = f"tried {tag}: {used[i['id']]['status']}"
    IDEAS.write_text(json.dumps(ideas, indent=1, ensure_ascii=False) + "\n")


def diagnose(ctx: str, n: int) -> dict:
    """Ask Claude for up to n single-behaviour candidates."""
    return ask_claude(DIAG_PROMPT.read_text().replace("{n}", str(n)) + "\n\n" + ctx + "\n\nReturn the JSON object now.")


def write_variant(ctx: str, question: dict, variant: dict) -> dict:
    """Ask Claude for one full candidate agent following one experiment variant."""
    brief = VARIANT_PROMPT.read_text().replace("{question}", question["question"]).replace("{instruction}", variant["instruction"])
    for k, v in (("prompt_max", "prompt_words"), ("tool_max", "tool_description_words"), ("opening_max", "initial_message_words")):
        brief = brief.replace("{" + k + "}", str(unit.LIMITS[v]))
    return ask_claude(brief + "\n\n" + ctx + "\n\nReturn the JSON object now.")


def open_question(allow: bool = True) -> dict | None:
    """The first open experiment question that can run (q7 needs allow_model_change)."""
    for q in json.loads(QUESTIONS.read_text()):
        if q["status"] == "open" and (q["variants"] or q.get("seeded")) and CONFIG.get(q.get("requires", ""), True) and allow:
            return q
    return None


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
    rb, ra = load_raws(before["label"]), load_raws(after["label"])
    broken = {r["test_code"] for r in rb + ra if measure.failed(r)}  # failed calls are not lost sales: leave the buyer out
    shared = (set(before["tests"]) & set(after["tests"])) - broken
    b = [r for r in rb if r["test_code"] in shared]
    a = [r for r in ra if r["test_code"] in shared]
    return (measure.summarize(b, before["label"], before["branch"], before["reps"]),
            measure.summarize(a, after["label"], after["branch"], after["reps"]))


def fmt(r: float | None) -> str:
    """A rate as a percentage."""
    return "-" if r is None else f"{r:.0%}"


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


def measure_all(cands: list[dict], reps: int, which: str, cut: "measure.Cut | None" = None) -> None:
    """Measure every lane at once (each to its own c['reps'] if set, from its c['first_rep']); each gets an equal share
    of parallel_runs. A Cut (heat 1 only) lets the batch stop waiting for its slowest calls."""
    share = max(5, measure.MAX_PARALLEL // max(1, len(cands)))
    with ThreadPoolExecutor(max_workers=max(1, len(cands))) as pool:
        futs = {pool.submit(measure.measure, c["branch_id"], c.get("reps") or reps, c["label"], which, share,
                            c.get("first_rep", 1), cut): c for c in cands}
        for f, c in futs.items():
            c["summary"] = f.result()


def control_calls(st: dict, ctrl: dict) -> tuple[dict, str]:
    """The current agent's calls: this round's fresh arm plus its saved arms since it was deployed, pooled only if
    they agree (|z| <= bench_gate_z); otherwise the fresh arm alone and 'bench moved'."""
    fresh = rule.calls(load_raws(ctrl["label"]))
    saved = rule.merge(*[rule.calls(load_raws(lb)) for lb in st.get("control_labels", []) if lb != ctrl["label"]])
    nf = sum(map(len, fresh.values()))
    if not saved:
        return fresh, f"control: {nf} fresh calls"
    _, _, z = rule.gain_z(fresh, saved)
    ns = sum(map(len, saved.values()))
    if abs(z) > RACE["bench_gate_z"]:
        log(f"bench moved: fresh control vs saved z {z:+.2f}; fresh arm only")
        return fresh, f"control: {nf} fresh calls (bench moved, z {z:+.2f} against {ns} saved)"
    return rule.merge(fresh, saved), f"control: {nf} fresh + {ns} saved calls (agree, z {z:+.2f})"


def judge_lane(c: dict, control: dict, ctrl_note: str, after: int = 0, prefix: str = "") -> None:
    """z of the lane against the control (coach/RULE.md), the bad-event guard and the check-group guard; with `after`,
    only the lane's calls above that rep (the control given must then be the same batches' calls)."""
    raws = load_raws(c["label"], after)
    cand = rule.calls(raws)
    g, se, z = rule.gain_z(cand, control)
    na, nb = sum(map(len, cand.values())), sum(len(control[b]) for b in cand if b in control)
    c.update(z=z, gain=g, se=se, calls=na, control_calls=nb)
    ung = measure.orders_note(raws)
    c["reason"] = prefix + (f"z {z:+.2f} (gain {g:+.0f} EUR per rep, SE {se:.0f}; {na} calls vs {nb} control calls; {ctrl_note}"
                            + (f"; lane: {ung}" if ung else "") + ")")
    bz = rule.bad_z(cand, control)
    if bz >= RACE["bad_z"]:
        c.update(status="drop", reason=c["reason"] + f": bad events up, z {bz:+.2f}")
        return
    check = {b for b in cand if score.group_of(b) == "check"}
    _, _, zc = rule.gain_z(cand, control, check)
    if check and zc < RACE["check_guard_z"]:
        c.update(status="drop", reason=c["reason"] + f": check buyers down, z {zc:+.2f}")


def remember_replaced(st: dict, v: int, winner: dict, agent: dict, ctrl: dict) -> None:
    """race.rollback_check: before a keep is shipped, save what it replaces (texts, commit, label, control calls)."""
    try:
        if winner["agent"].get("model"):
            raise ValueError("a model change is not reverted by texts; not checked")
        st["rollback"] = {"version": v, "summary": winner["spec"].get("change_summary", ""), "agent": agent,
                          "commit": hrctl.dev_head(), "old_label": st["deployed_label"], "control_label": ctrl["label"],
                          "new_label": winner["label"]}
    except Exception as e:  # noqa: BLE001 - never stops the keep
        log(f"rollback check failed: {type(e).__name__}: {str(e)[:200]}")


def market_between(old_raws: list[dict], new_raws: list[dict]) -> bool:
    """True when score.MARKET_CHANGE lies between the old agent's calls and the new agent's (they are not comparable)."""
    return any(map(score.before_market_change, old_raws)) and not all(map(score.before_market_change, new_raws))


def check_kept(st: dict, ctrl: dict, tag: str, agent: dict) -> tuple[str | None, bool]:
    """coach/RULE.md, 'Reverting a kept change': the new agent's heat-1 control calls against the saved control calls of
    the agent it replaced. z <= -rollback_z: the old texts go back through hrctl.ship(). Runs once per kept change; any
    error is one log line and counts as 'stays'. Returns (CHANGELOG entry or None, reverted)."""
    rb = st.pop("rollback")
    try:
        old_raws, new_raws = load_raws(rb["control_label"]), load_raws(ctrl["label"])
        moved = st["deployed_label"] != rb["new_label"]
        if moved or market_between(old_raws, new_raws):
            line = f"kept change of v{rb['version']} not checked: " + (
                "the live agent changed since" if moved else "the market changed between its calls and these")
            log(f"{tag}: {line}")
            return f"## {tag} · {now_hm()} · {line}\n", False
        old, new = rule.calls(old_raws), rule.calls(new_raws)
        g, _, z = rule.gain_z(new, old)
        shared = set(old) & set(new)
        na, nb = sum(len(new[b]) for b in shared), sum(len(old[b]) for b in shared)
        if z > -RACE["rollback_z"] or past(NO_DEPLOY_AFTER):
            line = f"kept change of v{rb['version']} checked on {na} fresh calls: z {z:+.2f}, " + (
                "stays" if z > -RACE["rollback_z"] else f"sells less, but past {NO_DEPLOY_AFTER}: no deploy")
            log(f"{tag}: {line}")
            return f"## {tag} · {now_hm()} · {line}\n", False
        eur_old = sum(mean([x["eur"] for x in old[b]]) for b in shared)
        why = (f"{eur_old:.0f} -> {eur_old + g:.0f} EUR per rep on {len(shared)} buyers ({nb} calls of the old agent in "
               f"v{rb['version']}, {na} calls of the new one in {tag}), z {z:+.2f} <= -{RACE['rollback_z']}")
        log(f"{tag}: kept change of v{rb['version']} sells less: {why}: rolling back")
        name, bid = hrctl.fresh_branch(f"coach/{tag}-rollback")
        pushed = hrctl.push_agent(bid, rb["agent"], base=agent)
        hrctl.commit(bid, f"coach {tag}: roll back {rb['summary']}"[:200])
        info = hrctl.ship(bid, f"coach {tag}: roll back v{rb['version']}", f"Rolled back: {rb['summary']}\n\nResult: {why}")
        ok, live = hrctl.verify_deployed()
        hrctl.write_agent(rb["agent"])
        st.update(deployed_label=rb["old_label"], control_labels=[])
        st["tried"].append({"version": rb["version"], "change_summary": rb["summary"],
                            "outcome": "rolled back after deploy", "result": why[:240]})
        return (f"## {tag} · {now_hm()} · rolled back: {rb['summary']}\n"
                f"why: the new agent sold less than the one it replaced: {why}\n"
                f"how: branch {name} ({', '.join(pushed) or 'nothing'}) with the texts of the agent before v{rb['version']} "
                f"(commit {rb['commit']}), pull request {info.get('pull_request_id')}, live commit {live.get('live_commit')} "
                f"({'deployment checked' if ok else 'deployment NOT confirmed: ' + json.dumps(live)})\n"), True
    except Exception as e:  # noqa: BLE001 - the round goes on as if the check said 'stays'
        log(f"rollback check failed: {type(e).__name__}: {str(e)[:200]}")
        return None, False


def close_question(q: dict, cands: list[dict], winner: dict | None, dry_run: bool) -> str:
    """Settle the question with its numbers, update targets when it applies; returns the one-line answer."""
    lines = []
    for c in cands:
        s = c.get("after") or c.get("summary")
        num = score_line(s, "race" if c.get("after") else "practice") if s else "not measured"
        t = (s or {}).get("timing") or {}
        lines.append(f"{c['variant']['value']}: {c['status']}, {num}"
                     + (f", answer median {t['reply_s_median']} s (p90 {t['reply_s_p90']} s)" if t.get("reply_s_median") else ""))
    evidence = "; ".join(lines)
    won = winner if winner in cands else None
    if not won and any(c["status"] == "not merged" for c in cands):  # a variant passed but another lane won
        return f"{q['id']} stays open: a variant passed but another lane was merged; raced again on the new agent ({evidence})"
    raced = {c["variant"]["value"]: f"{c['id']}: {line}" for c, line in zip(cands, lines)}
    left = [v["value"] for v in list(q["variants"]) + list(q.get("seeded") or [])
            if not v.get("raced") and v["value"] not in raced]
    answer = f"{won['variant']['value']}" if won else "no variant beat the current agent"
    if dry_run:
        return f"{q['id']} would be " + (f"settled: {answer}" if won or not left else f"continued (left: {', '.join(left)})") + f" ({evidence})"
    qs = json.loads(QUESTIONS.read_text())
    for x in qs:
        if x["id"] == q["id"]:
            for v in list(x["variants"]) + list(x.get("seeded") or []):
                if v["value"] in raced:
                    v["raced"] = raced[v["value"]]
            if won or not left:
                x.update(status="settled", answer=answer,
                         evidence="; ".join(v["raced"] for v in list(x["variants"]) + list(x.get("seeded") or []) if v.get("raced")))
    QUESTIONS.write_text(json.dumps(qs, indent=1, ensure_ascii=False) + "\n")
    if not won and left:
        return f"{q['id']} continues: none of these beat the current agent ({evidence}); left for later rounds: {', '.join(left)}"
    if won:
        cfg = json.loads(CONFIG_FILE.read_text())
        cfg["targets"][q["target"]] = won["variant"]["value"]
        CONFIG_FILE.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
        CONFIG["targets"] = cfg["targets"]
    return f"{q['id']} settled: {answer} ({evidence})"


def seeded_lane(seed: dict, agent: dict, cid: str, question: dict) -> dict:
    """A candidate that already sits on a HappyRobot branch (listed under a question in questions.json): raced as it is,
    after the same guard rails, if it changes nothing but prompt, opening line and tool descriptions."""
    slug = re.sub(r"[^a-z0-9]+", "-", f"seed-{seed.get('value')}".lower()).strip("-")[:32]
    c = {"id": cid, "slug": slug, "variant": seed, "target": None, "label": f"{cid}-{slug}", "status": "", "reason": "",
         "runs": 0, "seeded": True, "branch": seed["branch_id"], "branch_id": seed["branch_id"], "pushed": ["as it is"],
         "spec": {"change": {"kind": "experiment"}, "evidence": seed.get("evidence", ""),
                  "change_summary": f"{question['id']} = {seed.get('value')}: seeded lane from {seed['source']}"}}
    try:
        refused = hrctl.seed_problems(seed["branch_id"])
        cand = {**hrctl.branch_agent(seed["branch_id"]), "initial_message": seed.get("initial_message") or agent["initial_message"]}
        cand.pop("model", None)
        refused = refused or unit.guard_full(cand, agent) or "; ".join(unit.size_problems(cand, agent)) or None
        c["agent"] = cand
    except (hr.HRError, KeyError) as e:
        refused = f"could not read the branch: {e}"
    if refused:
        c.update(status="refused", reason=f"refused in code: {refused}", agent=agent)
    return c


def our_load(ctrl: dict) -> bool:
    """The live agent's own calls failed above the usual share in this batch: that is the platform under our load,
    not the lanes. Fewer calls at once for the rest of the round, and no lane is dropped for failed calls this heat
    (failed calls are left out of every statistic anyway)."""
    s = ctrl.get("summary") or {}
    n, bad = s.get("runs_total", 0), s.get("failed_runs", 0)
    if n and bad / n > RACE["max_failed_share"]:
        log(f"control: {bad} of {n} calls failed: platform load; no lane dropped for failed calls in this heat")
        measure.overloaded()
        return True
    return False


def control_orders(ctrl: dict, after: int = 0) -> str:
    ung = measure.orders_note(load_raws(ctrl["label"], after))
    return f"; control: {ung}" if ung else ""


def drop_failed(c: dict) -> bool:
    """A lane whose calls failed too often (error, timeout, or Pablo silent after his opening) (e.g. a model the platform cannot run) is dropped, not scored."""
    s = c["summary"]
    n, bad = s.get("runs_total", 0), s.get("failed_runs", 0)
    if n and bad / n > RACE["max_failed_share"]:
        c.update(status="dropped: calls failed", reason=f"{bad} of {n} calls failed (error, timeout, or Pablo silent after his opening); not counted as lost sales")
        log(f"{c['id']}: {c['reason']}")
        return True
    return False


def n_candidates() -> int:
    """candidates_per_round, else max_candidates (the rule's schedule is built for 6)."""
    return RACE["candidates_per_round"] or RACE["max_candidates"]


LETTERS = "abcdefghijkl"


def question_lanes(question: dict, agent: dict, ctx: str | None, tag: str) -> list[dict]:
    """One lane per variant of the open question (model variants need no Claude call), plus its seeded lanes."""
    cap = RACE.get("max_question_lanes") or 99  # the rest of the question races in later rounds, `cap` lanes at a time
    seeds = [x for x in question.get("seeded") or [] if not x.get("raced")][:cap]  # a measured candidate goes first
    variants = [v for v in question["variants"] if not v.get("raced")][:cap - len(seeds)]
    if question["target"] == "model":  # same agent, one lane per model
        specs = [{"prompt": agent["prompt"], "tools": agent["tools"], "initial_message": agent["initial_message"],
                  "model": var["value"], "change_summary": f"model {var['value']}, same prompt"} for var in variants]
    elif variants:
        with ThreadPoolExecutor(max_workers=len(variants)) as pool:
            specs = list(pool.map(lambda var: write_variant(ctx, question, var), variants))
    else:
        specs = []
    out = []
    for var, spec in zip(variants, specs):
        cand = {"prompt": (spec.get("prompt") or "").strip() + "\n", "tools": spec.get("tools") or {},
                "initial_message": (spec.get("initial_message") or "").strip()}
        if spec.get("model"):
            cand["model"] = spec["model"]
        slug = re.sub(r"[^a-z0-9]+", "-", f"{question['id']}-{var['value']}".lower()).strip("-")[:32]
        cid = f"{tag}{LETTERS[len(out)]}"
        c = {"id": cid, "slug": slug, "variant": var, "target": None, "label": f"{cid}-{slug}", "question": True,
             "status": "", "reason": "", "runs": 0, "agent": cand,
             "spec": {"change": {"kind": "experiment"}, "change_summary": f"{question['id']} = {var['value']}: "
                      + (spec.get("change_summary") or ""), "evidence": spec.get("evidence", "")}}
        refused = unit.guard_full(cand, agent) or "; ".join(unit.size_problems(cand, agent)) or None
        if refused:
            c.update(status="refused", reason=f"refused in code: {refused}", agent=agent)
        out.append(c)
    for seed in seeds:
        c = seeded_lane(seed, agent, f"{tag}{LETTERS[len(out)]}", question)
        c["question"] = True
        out.append(c)
    return out


def spec_lane(spec: dict, agent: dict, cid: str, runner_up: bool = False) -> dict:
    """A lane from one diagnosis (or runner-up) spec: a single behaviour change on the live agent."""
    slug = re.sub(r"[^a-z0-9-]+", "-", (spec.get("slug") or "change").lower()).strip("-")[:32] or "change"
    c = {"id": cid, "slug": slug, "spec": spec, "target": spec.get("target_check"), "label": f"{cid}-{slug}",
         "status": "", "reason": "", "runs": 0, "runner_up": runner_up}
    c["agent"], refused = build_candidate(spec, agent)
    if c["target"] not in scorecard.CHECKS:
        refused = refused or f"target_check {c['target']!r} is not a scorecard check"
    if refused:
        c.update(status="refused", reason=f"refused in code: {refused}")
    return c


def early_file() -> Path:
    measure.RUNS.mkdir(parents=True, exist_ok=True)
    return measure.RUNS / "early_diagnosis.json"


def start_early_diagnosis(st: dict, agent: dict, before: dict, cands: list[dict], tag: str) -> threading.Thread:
    """While the deciding heat is measured, ask the next round's diagnosis now (same brief, same context, with this
    round's lanes listed as tried with their status so far). Saved with the live commit; any error is one log line."""
    def work():
        try:
            head = hrctl.dev_head()
            now = [{"change_summary": c["spec"].get("change_summary", ""), "outcome": c["status"] or "racing now",
                    "result": f"round {tag}, not finished when this was written"} for c in cands]
            ctx = context({**st, "tried": st["tried"] + now}, agent, before, hrctl.tool_reality())
            d = diagnose(ctx, n_candidates())
            early_file().write_text(json.dumps({"at": time.time(), "head": head, "round": tag, "diag": d}, ensure_ascii=False))
            log(f"{tag}: early diagnosis for the next round saved ({len(d.get('candidates') or [])} candidates)")
        except Exception as e:  # noqa: BLE001 - never touches the running round
            log(f"{tag}: early diagnosis failed, the next round diagnoses as usual: {type(e).__name__}: {str(e)[:200]}")
    t = threading.Thread(target=work, daemon=True, name="early-diagnosis")
    t.start()
    return t


def take_early() -> dict | None:
    """The early diagnosis saved by the last round, if it is younger than the limit and the live commit is unchanged;
    used once. Otherwise None and one log line saying why."""
    path = early_file()
    if not path.exists():
        log("no early diagnosis saved: diagnosing now")
        return None
    try:
        e = json.loads(path.read_text())
        path.rename(path.with_name("early_diagnosis.used.json"))
        age = time.time() - e["at"]
        if age > RACE["early_diagnosis"]["max_age_s"]:
            log(f"early diagnosis from {e['round']} not used: {age / 60:.0f} min old: diagnosing now")
            return None
        head = hrctl.dev_head()
        if head != e["head"]:
            log(f"early diagnosis from {e['round']} not used: the live agent changed ({e['head']} -> {head}): diagnosing now")
            return None
    except Exception as err:  # noqa: BLE001
        log(f"early diagnosis not used: {type(err).__name__}: {str(err)[:200]}: diagnosing now")
        return None
    log(f"using the early diagnosis written during {e['round']} ({age / 60:.0f} min old, same live commit)")
    return e["diag"]


def propose(st: dict, agent: dict, before: dict, question: dict | None, tag: str, fill: bool = True,
            early: bool = False) -> tuple[dict, list[dict]]:
    """Fill the bench (up to n_candidates lanes) in this order: the open question's lanes (all of them, or the
    question waits), last round's runner-ups rebuilt on the live agent, then candidates from one diagnosis."""
    slots = ((question or {}).get("race") or {}).get("candidates_per_round") or n_candidates()  # a focused round
    ctx = context(st, agent, before, hrctl.tool_reality())
    cands: list[dict] = []
    parts = []
    if question:
        q = question_lanes(question, agent, ctx, tag)
        if len(q) <= slots:
            cands += q
            parts.append(f"experiment {question['id']}: {question['question']}")
        else:
            log(f"{question['id']} has {len(q)} lanes, more than the {slots} the bench takes: it waits")
    for spec in (st.get("runner_ups") or [])[:max(0, slots - len(cands))] if fill else []:
        cands.append(spec_lane(spec, agent, f"{tag}{LETTERS[len(cands)]}", runner_up=True))
    if any(c.get("runner_up") for c in cands):
        parts.append(f"{sum(bool(c.get('runner_up')) for c in cands)} runner-ups of the last round, rebuilt on the live agent")
    diag = {"diagnosis": "", "candidates": [c["spec"] for c in cands]}
    room = slots - len(cands)
    if fill and room > 0:
        d = (take_early() if early else None) or diagnose(ctx, room)
        for spec in (d.get("candidates") or [])[:room]:
            cands.append(spec_lane(spec, agent, f"{tag}{LETTERS[len(cands)]}"))
            diag["candidates"].append(spec)
        parts.append(f"diagnosis: {d.get('diagnosis', '')}")
    diag["diagnosis"] = " · ".join(parts)
    return diag, cands


def preflight(lanes: list[dict]) -> None:
    """A few calls per model lane on its own side branch before it takes a place on the bench. Seen in round v3:
    gpt-6.1-sol never replied, gemini-3.8-flash-low called get_catalog and then said nothing in 28 of 35 calls."""
    if not lanes:
        return
    pf = RACE["preflight"]
    tests = {t["code"]: t for t in measure.list_tests(hr.DEV_BRANCH)}
    picks = [tests[code] for code in pf["tests"] if code in tests]

    def one(c):
        raws = measure.run_jobs([(t, 1) for t in picks], c["branch_id"], measure.RUNS / f"{c['label']}-preflight", len(picks))
        return c, sum(measure.failed(r) for r in raws) + len(picks) - len(raws)
    with ThreadPoolExecutor(max_workers=len(lanes)) as pool:
        for c, bad in pool.map(one, lanes):
            if bad > pf["max_failed"]:
                c.update(status="no lane: model failed preflight",
                         reason=f"preflight: in {bad} of {len(picks)} calls on its side branch Pablo did not speak after the "
                                f"opening (or the call failed); {c['agent']['model']} gets no lane")
            else:
                log(f"{c['id']} preflight: {len(picks) - bad} of {len(picks)} calls answered")
            if c["status"]:
                log(f"{c['id']}: {c['reason']}")


def clear_leftovers(tag: str) -> list[str]:
    """A round that died midway left runs/<tag>?-*/ (saved calls that run_one would reuse as if new) and maybe
    iterations/<tag>/. Move them to runs/.stale/ with the time appended; nothing is deleted."""
    stale = measure.RUNS / ".stale"
    moved = []
    pat = re.compile(rf"^{re.escape(tag)}[a-z]?-")
    found = [d for d in measure.RUNS.glob("*") if d.is_dir() and pat.match(d.name)] if measure.RUNS.exists() else []
    if (ITER / tag).is_dir():
        found.append(ITER / tag)
    for d in found:
        stale.mkdir(parents=True, exist_ok=True)
        dest = stale / f"{'iterations-' if d.parent == ITER else ''}{d.name}-{time.strftime('%H%M%S')}"
        d.rename(dest)
        moved.append(d.name)
    if moved:
        log(f"{tag}: moved leftovers of a round that died to runs/.stale/: {', '.join(sorted(moved))}")
    return moved


def race(st: dict, dry_run: bool, mode: str = "auto") -> dict:
    """One round: propose, heat 1, heat 2 with reps added where unclear, decide, merge the best keeper, log.
    mode auto: one bench of the open question's lanes, runner-ups and diagnosis candidates; 'experiment': the question
    alone; 'normal': no question."""
    v = st["version"] + 1
    tag = f"dry-{time.strftime('%H%M')}" if dry_run else f"v{v}"
    measure.MAX_PARALLEL = measure.CONFIG.get("parallel_runs", measure.MAX_PARALLEL)  # a fallback lasts one round
    clear_leftovers(tag)
    question = None if mode == "normal" else open_question()  # auto: a mixed round; experiment: the question alone
    agent = hrctl.read_agent()
    before = deployed_measurement(st, 1)  # practice runs for the diagnosis
    log(f"{tag}: deployed {st['deployed_label']}: {score_line(before, 'race')}"
        + (f" · experiment {question['id']}: {question['question']}" if question else ""))
    diag, cands = propose(st, agent, before, question, tag, fill=mode != "experiment" or not question, early=not dry_run)
    log(f"{tag}: {diag.get('diagnosis')}")
    for c in cands:
        if c["status"]:
            log(f"{c['id']}: {c['reason']}")
    live = [c for c in cands if not c["status"]]
    for c in [c for c in live if not c.get("seeded")]:
        c["branch"] = f"coach/{c['label']}"
        c["branch"], c["branch_id"] = hrctl.fresh_branch(c["branch"])
        c["pushed"] = hrctl.push_agent(c["branch_id"], c["agent"], base=agent)
        hrctl.commit(c["branch_id"], f"coach {c['id']}: {c['spec'].get('change_summary', '')}"[:200])
    preflight([c for c in live if c["agent"].get("model")])  # a model Pablo cannot play gets no lane
    live = [c for c in live if not c["status"]]

    q_race = (question or {}).get("race") or {}  # a question may set its own repetitions (same thresholds, more calls)
    rc = {**RACE, **{k: v for k, v in q_race.items() if k in ("heat1_reps", "add_reps", "control_reps")}}
    q_finalists = {**RACE, **q_race}["finalists"]  # q7: every model lane with z >= 0
    threshold = rc["z_keep"]  # on fresh calls only
    ctrl = {"id": f"{tag}0", "label": f"{tag}-control", "branch_id": hr.DEV_BRANCH, "control": True,
            "reps": rc["control_reps"] if st.get("control_labels") else rc["control_reps_after_keep"]}
    winner = early = kept_note = None
    reverted = False
    if live:  # heat 1: every lane 2 reps on all 35 buyers, the current agent beside them in the same batch
        for c in live:
            c["reps"] = rc["heat1_reps"]
        hc = rc["heat1_cut"]
        cut = measure.Cut(hc["share"], hc["grace_s"], hc["lane_min_share"])
        measure_all(live + [ctrl], 0, "race", cut)
        control, note = control_calls(st, ctrl)
        note += control_orders(ctrl)
        load = our_load(ctrl)
        if cut.left:
            note += f"; heat 1 closed with {cut.total - sum(cut.left.values())} of {cut.total} calls"
            log(f"{tag}: heat 1 closed with {cut.total - sum(cut.left.values())} of {cut.total} calls back; the rest left out")
        for c in live:
            if load or not drop_failed(c):
                judge_lane(c, control, note)
                log(f"{c['id']} heat 1: {c['reason']}")
        if st.get("rollback") and RACE.get("rollback_check") and not dry_run:  # the control arm is the new agent
            kept_note, reverted = check_kept(st, ctrl, tag, agent)
        for c in live if reverted else []:  # its lanes were built on the agent just reverted
            if not c["status"]:
                c.update(status="stopped: live agent rolled back", reason=c["reason"] + ": round ended by the rollback")
        ranked = sorted([c for c in live if not c["status"] and c["z"] >= 0], key=lambda c: -c["z"])
        finalists = ([c for c in ranked if c.get("question")][:q_finalists]
                     + [c for c in ranked if not c.get("question")][:rc["finalists"]])
        for c in live:
            if not c["status"] and c not in finalists:
                c.update(status="out in heat 1", reason=c["reason"] + (": z below 0" if c["z"] < 0 else f": not in the best {rc['finalists']}"))
        # the keep decision counts only calls made after nomination, against the control calls of those same batches
        for c in finalists:
            c["nominated_at"], c["nomination"] = c["reps"], f"nominated at z {c['z']:+.2f} ({c['calls']} vs {c['control_calls']} calls)"
        ctrl_at = ctrl["reps"]
        for step, add in enumerate(rc["add_reps"]):  # heat 2a (+4), heat 2b (+3)
            if not finalists:
                break
            if step == 0 and not dry_run:
                early = start_early_diagnosis(st, agent, before, cands, tag)
            for c in finalists + [ctrl]:  # only the new reps run; heat-1 calls left out are not asked again
                c["first_rep"] = c["reps"] + 1
                c["reps"] += add
            measure_all(finalists + [ctrl], 0, "race")
            control = rule.calls(load_raws(ctrl["label"], ctrl_at))
            load = our_load(ctrl)
            last = step == len(rc["add_reps"]) - 1
            for c in finalists:
                if load or not drop_failed(c):
                    judge_lane(c, control, "fresh calls only, control from the same batches" + control_orders(ctrl, ctrl_at),
                               after=c["nominated_at"],
                               prefix=f"{c['nomination']} · fresh: ")
                c["runs"] = c["reps"]
                log(f"{c['id']} at {c['reps']} reps: {c['reason']}")
            passed = sorted([c for c in finalists if not c["status"] and c["z"] >= threshold], key=lambda c: -c["z"])
            if passed:
                winner = passed[0]
                winner.update(status="keep", reason=winner["reason"] + f": fresh z >= {threshold}")
                for c in passed[1:]:
                    c.update(status="not merged", reason=c["reason"] + f": passed z >= {threshold}, but {winner['id']} is higher")
                for c in finalists:
                    if not c["status"]:
                        c.update(status="rolled back", reason=c["reason"] + f": {winner['id']} passed first")
                break
            for c in finalists:
                if not c["status"] and (last or c["z"] < rc["z_drop"]):
                    c.update(status="drop", reason=c["reason"] + (f": below {threshold} after {c['reps']} reps, closed" if last
                                                                  else f": below {rc['z_drop']}, closed"))
            finalists = [c for c in finalists if not c["status"]]
        ctrl_summary = measure.load_summary(ctrl["label"])
        for c in live:
            if c.get("summary") and ctrl_summary and c["reps"] > rc["heat1_reps"]:
                c["before"], c["after"] = comparable(ctrl_summary, c["summary"])

    if winner and past(NO_DEPLOY_AFTER):
        winner.update(status="not merged", reason=winner["reason"] + f": past {NO_DEPLOY_AFTER}, no deploy")
        winner = None
    if winner:
        if dry_run:
            winner["status"] = "dry run: would merge"
        else:
            desc = (f"{winner['spec'].get('evidence', '')}\n\nChange ({', '.join(winner['pushed'])}): "
                    f"{winner['spec'].get('change_summary', '')}\n\nResult: {winner['reason']}")
            if RACE.get("rollback_check"):
                remember_replaced(st, v, winner, agent, ctrl)
            winner["deploy"] = hrctl.ship(winner["branch_id"], f"coach {tag}: {winner['spec'].get('change_summary', '')}", desc)
            hrctl.write_agent(winner["agent"])
            st["deployed_label"] = winner["label"]
            winner["status"] = "deployed"
    for c in cands:
        if c["status"] in ("", "unclear", "drop"):
            c["status"] = "rolled back" if c["status"] != "drop" else "dropped"
    if live and not dry_run:  # the control arm becomes saved control, unless the agent changed
        st["control_labels"] = [] if reverted or winner and winner["status"] == "deployed" else st.get("control_labels", []) + [ctrl["label"]]
    q_cands = [c for c in cands if c.get("question")]
    settled = close_question(question, q_cands, winner, dry_run) if q_cands and not reverted else None
    entries = ([kept_note] if kept_note else []) + changelog_entries(tag, diag, cands, winner, settled)
    if not dry_run and not reverted:  # lanes stopped by a rollback race again later
        mark_ideas(cands, tag)
    save_round(tag, diag, agent, cands, entries)
    print("\n".join(entries))
    st["tried"] += [{"version": v, "change_summary": c["spec"].get("change_summary", ""), "outcome": c["status"],
                     "result": c["reason"][:240]} for c in cands]
    st["runner_ups"] = [c["spec"] for c in cands if c["status"] == "not merged" and not c.get("question") and winner
                        and winner["status"] == "deployed"]
    if not dry_run:
        prepend_changelog("\n".join(entries))
        st["version"] = v
        st["rounds"] = st.get("rounds", 0) + 1
        save_state(st)
        if winner:
            record_history(tag, winner["after"])
    git_commit_push(f"Coach {tag}: {winner['status'] + ' ' + winner['id'] if winner else 'kept change rolled back' if reverted else 'nothing merged'}: "
                    f"{len(cands)} candidates" + (f", experiment {question['id']}" if q_cands else ""))
    if early is not None and early.is_alive() and not (winner and winner["status"] == "deployed"):
        early.join(RACE["early_diagnosis"]["wait_at_end_s"])  # after the record is pushed; the next round runs in a new process
    return st


# -- logging ------------------------------------------------------------------
def where(change: dict) -> str:
    """Which part of Pablo a change touches, in words."""
    return {"prompt": "whole prompt (shorter)", "section": f"prompt section '{change.get('target')}'", "model": "model",
            "experiment": "full agent (experiment)",
            "tool": f"tool description of {change.get('tool') or change.get('target')}",
            "initial_message": "opening line"}.get(change.get("kind"), "?")


def changelog_entries(tag: str, diag: dict, cands: list[dict], winner: dict | None, settled: str | None = None) -> list[str]:
    """The merged candidate in full (organizers' template), the others in two lines each; experiments say so."""
    out = []
    if settled:
        out.append(f"## {tag} · {now_hm()} · experiment: {diag.get('diagnosis', '')}\nanswer: {settled}\n")
    if winner:
        b, a, sp = winner["before"], winner["after"], winner["spec"]
        reps = len(a["totals"]["race"]["eur_per_rep"])
        checks = ", ".join(f"{k} {fmt(rate(b, 'race', k)[0])} -> {fmt(rate(a, 'race', k)[0])}" for k in scorecard.CHECKS)
        out.append(f"## {tag} · {now_hm()} · {winner['status']}\n"
                   f"made by:  {'seeded lane from ' + winner['variant']['source'] if winner.get('seeded') else 'coach'}"
                   f" (round {tag}, best of {len(cands)} candidates)\n"
                   f"evidence: {sp.get('evidence', '').strip()}\n"
                   f"change:   {where(sp.get('change', {}))}: {sp.get('change_summary', '').strip()} (full text in iterations/{tag}/)\n"
                   f"result:   {score_line(b, 'public')} -> {score_line(a, 'public')} · {score_line(b, 'check')} -> "
                   f"{score_line(a, 'check')} · over {reps} runs per test on {a['totals']['race']['tests']} buyers\n"
                   f"scorecard: {checks}\n"
                   f"regressions: {regressions(b, a)} · decision: {winner['reason']}\n"
                   f"answer time: median {(b.get('timing') or {}).get('reply_s_median')} s -> {(a.get('timing') or {}).get('reply_s_median')} s\n")
    for c in cands:
        if c is winner:
            continue
        t = (c.get("after") or c.get("summary") or {}).get("timing") or {}
        out.append(f"## {c['id']} · {now_hm()} · {c['status']}: {where(c['spec'].get('change', {}))}: "
                   f"{c['spec'].get('change_summary', '').strip()}\nwhy: {c['reason']}\n"
                   + (f"answer time: median {t['reply_s_median']} s, p90 {t['reply_s_p90']} s\n" if t.get("reply_s_median") else ""))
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


def save_round(tag: str, diag: dict, agent: dict, cands: list[dict], entries: list[str]) -> None:
    """iterations/<tag>/: diagnosis, and per candidate its diff, numbers and decision (Claude spend: runs/spend.jsonl)."""
    d = ITER / tag
    d.mkdir(parents=True, exist_ok=True)
    (d / "diagnosis.json").write_text(json.dumps(diag, indent=1, ensure_ascii=False))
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


def _git(root: Path, *args: str, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, **kw)


def merge_conflict(path: str, upstream: str, mine: str) -> str:
    """One file the round wrote that conflicts with the moved remote: keep both sides where they mean different things.
    questions.json: the remote list (new questions and variants kept) with this round's status/answer/evidence and the
    variants it raced; config.json: the remote file with this round's targets; ideas.json: the remote ideas with this
    round's statuses; else this round's."""
    try:
        up, me = json.loads(upstream), json.loads(mine)
    except ValueError:
        return mine
    if path.endswith("questions.json"):
        mq = {q["id"]: q for q in me}
        for q in up:
            if q["id"] not in mq:
                continue
            if mq[q["id"]].get("status") != "open":
                q.update({k: mq[q["id"]].get(k) for k in ("status", "answer", "evidence")})
            lanes = lambda x: list(x.get("variants") or []) + list(x.get("seeded") or [])
            raced = {v["value"]: v["raced"] for v in lanes(mq[q["id"]]) if v.get("raced")}
            for v in lanes(q):  # a question that stays open must not race the same variant twice
                if v["value"] in raced:
                    v["raced"] = raced[v["value"]]
        up += [q for q in me if q["id"] not in {x["id"] for x in up}]
        return json.dumps(up, indent=1, ensure_ascii=False) + "\n"
    if path.endswith("config.json"):
        up["targets"] = {**up.get("targets", {}), **me.get("targets", {})}
        return json.dumps(up, indent=2, ensure_ascii=False) + "\n"
    if path.endswith("ideas.json"):
        st = {i["id"]: i.get("status") for i in me}
        for i in up:
            if st.get(i["id"]) not in (None, "open"):
                i["status"] = st[i["id"]]
        return json.dumps(up, indent=1, ensure_ascii=False) + "\n"
    return mine


def rebase_on_remote(root: Path) -> bool:
    """Fetch and replay the round's commit on the moved remote; conflicts in the coach's files resolved by merge_conflict.
    False (and the rebase undone, the commit kept locally) if it cannot."""
    if _git(root, "fetch", "-q").returncode:
        return False
    if _git(root, "rebase", "-q", "@{u}").returncode == 0:
        return True
    for _ in range(20):  # one round is one commit; a few steps at most
        conflicted = [f for f in _git(root, "diff", "--name-only", "--diff-filter=U").stdout.split() if f]
        for f in conflicted:
            up = _git(root, "show", f":2:{f}").stdout  # during a rebase, stage 2 is the remote, stage 3 this round
            me = _git(root, "show", f":3:{f}").stdout
            (root / f).write_text(merge_conflict(f, up, me))
            _git(root, "add", f)
        done = _git(root, "-c", "core.editor=true", "rebase", "--continue")
        if done.returncode == 0:
            return True
        if not _git(root, "diff", "--name-only", "--diff-filter=U").stdout.strip():
            break
    _git(root, "rebase", "--abort")
    return False


def git_commit_push(message: str, root: Path | None = None) -> None:
    """Commit what the coach writes (CHANGELOG, iterations, agent, known commits, questions, targets), then push;
    if the remote moved meanwhile (another builder, the runner), fetch, rebase and push again: the round's record is kept."""
    root = root or ROOT
    subprocess.run(["git", "add", "-A", "CHANGELOG.md", "iterations", "agent", "coach/known_commits.json",
                    "coach/questions.json", "coach/config.json", "coach/ideas.json"], cwd=root, check=True)
    subprocess.run(["git", "commit", "-q", "-m", message + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"],
                   cwd=root, check=False)
    for attempt in range(4):
        if _git(root, "push", "-q").returncode == 0:
            return
        if not rebase_on_remote(root):
            log("git rebase on the moved remote failed: the round's commit stays local, retried next round")
            return
        log("remote moved: rebased the round's commit on it, pushing again")
    log("git push failed: will retry next round")


def main(argv: list[str]) -> int:
    """CLI: run rounds until --until, a STOP file, --once or --dry-run; the watchdog or the spend guard can stop it (exit 3, ALERT file)."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--until", default=HARD_STOP, help="HH:MM local; no new round after it")
    ap.add_argument("--dry-run", action="store_true", help="a full race; never merges or deploys, no state change")
    ap.add_argument("--mode", choices=["auto", "experiment", "normal"], default="auto",
                    help="auto: question lanes, runner-ups and diagnosis in one bench; experiment: question only; normal: no question")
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
        alert = hrctl.watchdog() or spend.over_budget()
        if alert:
            log(f"WATCHDOG: {alert} (written to ALERT)")
            return 3
        try:
            st = race(st, a.dry_run, a.mode)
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
