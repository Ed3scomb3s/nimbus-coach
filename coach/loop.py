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
from coach import hr, hrctl, measure, score, scorecard, spend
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
        "## Practice runs\n" + evidence(deployed["label"]),
    ])


def open_ideas() -> str:
    """Untried ideas about Pablo from coach/ideas.json, one per line (coach and measurement ideas are for us)."""
    ideas = json.loads(IDEAS.read_text()) if IDEAS.exists() else []
    return "\n".join(f"- {i['id']} ({i.get('kind', '')}): {i['idea']} · test: {i.get('test', '')}"
                     for i in ideas if i.get("status", "open") == "open" and i.get("kind") == "pablo") or "- none"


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
        if q["status"] == "open" and q["variants"] and CONFIG.get(q.get("requires", ""), True) and allow:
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


# -- decisions ----------------------------------------------------------------------
def heat1(before: dict, after: dict, target: str | None) -> tuple[bool, str]:
    """Practice, 2 reps: out only if the target check did not move up, or another check fell by heat1_max_other_drop
    or more with at least heat1_min_answered applicable runs on each side. target None = experiment lane."""
    rb, _ = rate(before, "practice", target) if target else (None, 0)
    ra, na = rate(after, "practice", target) if target else (None, 0)
    if target and (ra is None or rb is None or ra <= rb):
        return False, f"heat 1: target {target} did not improve ({fmt(rb)} -> {fmt(ra)}, {na} answered)"
    for k in scorecard.CHECKS:
        b, nb = rate(before, "practice", k)
        a, n = rate(after, "practice", k)
        if (k != target and a is not None and b is not None and min(n, nb) >= RACE["heat1_min_answered"]
                and b - a >= RACE["heat1_max_other_drop"]):
            return False, f"heat 1: {k} fell {fmt(b)} -> {fmt(a)}"
    return True, (f"heat 1: {target} {fmt(rb)} -> {fmt(ra)}" if target else f"heat 1: {score_line(after, 'practice')}")


def fallen_checks(before: dict, after: dict, target: str | None) -> tuple[list[str], list[str]]:
    """Non-target checks on practice + check that fell by more than 2 SE of the difference (block) or 1 to 2 SE (unclear)."""
    block, unsure = [], []
    for k in scorecard.CHECKS:
        rb, nb = rate(before, "race", k)
        ra, na = rate(after, "race", k)
        if k == target or ra is None or rb is None or min(na, nb) < RACE["heat1_min_answered"] or ra >= rb:
            continue
        se = (rb * (1 - rb) / nb + ra * (1 - ra) / na) ** 0.5 or 1e-9
        txt = f"{k} fell {fmt(rb)} -> {fmt(ra)} ({(rb - ra) / se:.1f} SE)"
        if rb - ra > 2 * se:
            block.append(txt)
        elif rb - ra > se:
            unsure.append(txt)
    return block, unsure


def fmt(r: float | None) -> str:
    """A rate as a percentage."""
    return "-" if r is None else f"{r:.0%}"


def decide(before: dict, after: dict, target: str, final: bool = False) -> tuple[str, str]:
    """keep | drop | unclear, with the reason. Keep only if the target check clearly improves AND race and check EUR
    are not down by more than one standard error AND no other check fell by more than 2 SE AND no new penalty, double
    order or bad sale. Unclear (more reps) when the rule would keep but EUR is down, another check fell by 1 to 2 SE,
    or the target improved but not clearly; at the last rep count, keep only what is clear."""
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
    block, unsure = fallen_checks(before, after, target)
    if block:
        return "drop", "; ".join(why + block)
    if clear and (not down or final) and not unsure:
        return "keep", "; ".join(why)
    if final:
        return "drop", "; ".join(why + unsure) + ": not clear at the last rep count"
    return "unclear", "; ".join(why + unsure) + (f": EUR down within noise ({', '.join(down)})" if down else
                                                  "" if unsure else ": target gain not clear yet")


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


def decide_experiment(before: dict, after: dict, final: bool = False) -> tuple[str, str]:
    """keep | drop | unclear for an experiment lane: race EUR up by more than one SE, check EUR not down,
    no new penalty, double order or bad sale. Unclear (more reps) while EUR is up but within one SE."""
    why, ok = [], True
    rb, ra = before["totals"]["race"]["eur_per_rep"], after["totals"]["race"]["eur_per_rep"]
    cb, ca = before["totals"]["check"]["eur_per_rep"], after["totals"]["check"]["eur_per_rep"]
    d, se = mean(ra) - mean(rb), sem_diff(rb, ra)
    why.append(f"race EUR per rep {mean(rb):.0f} -> {mean(ra):.0f} (SE {se:.0f}), check {mean(cb):.0f} -> {mean(ca):.0f}")
    for k in ("penalties", "double_orders", "bad_sales"):
        if per_rep(after, "race", k) > per_rep(before, "race", k) + 1e-9:
            return "drop", why[0] + f": new {k.replace('_', ' ')}"
    if d <= 0:
        return "drop", why[0] + ": EUR not up"
    block, unsure = fallen_checks(before, after, None)
    if block:
        return "drop", "; ".join(why + block)
    if unsure:
        ok = False
        why += unsure
    if mean(ca) < mean(cb):
        ok = False
        if mean(cb) - mean(ca) > sem_diff(cb, ca) or final:
            return "drop", why[0] + ": check EUR down"
    if d > se and ok:
        return "keep", why[0]
    return ("drop", "; ".join(why) + ": not clear at the last rep count") if final else ("unclear", "; ".join(why) + ": within noise")


def close_question(q: dict, cands: list[dict], winner: dict | None, dry_run: bool) -> str:
    """Settle the question with its numbers, update targets when it applies; returns the one-line answer."""
    lines = []
    for c in cands:
        s = c.get("after") or c.get("summary")
        num = score_line(s, "race" if c.get("after") else "practice") if s else "not measured"
        t = (s or {}).get("timing") or {}
        lines.append(f"{c['variant']['value']}: {c['status']}, {num}"
                     + (f", answer median {t['reply_s_median']} s (p90 {t['reply_s_p90']} s)" if t.get("reply_s_median") else ""))
    answer = f"{winner['variant']['value']}" if winner else "no variant beat the current agent"
    evidence = "; ".join(lines)
    if dry_run:
        return f"{q['id']} would be settled: {answer} ({evidence})"
    qs = json.loads(QUESTIONS.read_text())
    for x in qs:
        if x["id"] == q["id"]:
            x.update(status="settled", answer=answer, evidence=evidence)
    QUESTIONS.write_text(json.dumps(qs, indent=1, ensure_ascii=False) + "\n")
    if winner:
        cfg = json.loads(CONFIG_FILE.read_text())
        cfg["targets"][q["target"]] = winner["variant"]["value"]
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


def drop_failed(c: dict) -> bool:
    """A lane whose calls errored or timed out too often (e.g. a model the platform cannot run) is dropped, not scored."""
    s = c["summary"]
    n, bad = s.get("runs_total", 0), s.get("failed_runs", 0)
    if n and bad / n > RACE["max_failed_share"]:
        c.update(status="dropped: calls failed", reason=f"{bad} of {n} calls errored or timed out; not counted as lost sales")
        log(f"{c['id']}: {c['reason']}")
        return True
    return False


def heat1_gain(before: dict, c: dict) -> float:
    """Heat 1 ranking: target-check gain on practice, or practice EUR per rep for an experiment lane."""
    if not c["target"]:
        return mean(c["summary"]["totals"]["practice"]["eur_per_rep"])
    return (rate(c["summary"], "practice", c["target"])[0] or 0) - (rate(before, "practice", c["target"])[0] or 0)


def n_candidates() -> int:
    """candidates_per_round, or as many as heat 1 (practice once each) fits in one batch, at most max_candidates."""
    if RACE["candidates_per_round"]:
        return RACE["candidates_per_round"]
    return max(1, min(RACE["max_candidates"], measure.MAX_PARALLEL // (RACE["heat1_reps"] * len(score.SPLIT["practice"]))))


def propose(st: dict, agent: dict, before: dict, question: dict | None, tag: str) -> tuple[dict, list[dict]]:
    """Candidates for this round: last round's runner-ups rebuilt on the live agent (no diagnosis), one full agent per
    experiment variant (written in parallel), or single behaviours from one diagnosis."""
    cands = []
    if st.get("runner_ups") and not question:
        diag = {"diagnosis": "runner-ups of the last round, rebuilt on the new live agent", "candidates": st["runner_ups"]}
    else:
        ctx = context(st, agent, before, hrctl.tool_reality())
    if question:
        if question["target"] == "model":  # same agent, one lane per model: no Claude call
            specs = [{"prompt": agent["prompt"], "tools": agent["tools"], "initial_message": agent["initial_message"],
                      "model": var["value"], "change_summary": f"model {var['value']}, same prompt"} for var in question["variants"]]
        else:
            with ThreadPoolExecutor(max_workers=len(question["variants"])) as pool:
                specs = list(pool.map(lambda var: write_variant(ctx, question, var), question["variants"]))
        diag = {"diagnosis": f"experiment {question['id']}: {question['question']}", "candidates": []}
        for i, (var, spec) in enumerate(zip(question["variants"], specs)):
            cand = {"prompt": (spec.get("prompt") or "").strip() + "\n", "tools": spec.get("tools") or {},
                    "initial_message": (spec.get("initial_message") or "").strip()}
            if spec.get("model"):
                cand["model"] = spec["model"]
            slug = re.sub(r"[^a-z0-9]+", "-", f"{question['id']}-{var['value']}".lower()).strip("-")[:32]
            c = {"id": f"{tag}{'abcdef'[i]}", "slug": slug, "variant": var, "target": None, "label": f"{tag}{'abcdef'[i]}-{slug}",
                 "status": "", "reason": "", "runs": 0, "agent": cand,
                 "spec": {"change": {"kind": "experiment"}, "change_summary": f"{question['id']} = {var['value']}: "
                          + (spec.get("change_summary") or ""), "evidence": spec.get("evidence", "")}}
            refused = unit.guard_full(cand, agent) or "; ".join(unit.size_problems(cand, agent)) or None
            if refused:
                c.update(status="refused", reason=f"refused in code: {refused}", agent=agent)
            diag["candidates"].append(c["spec"])
            cands.append(c)
        for seed in question.get("seeded") or []:
            c = seeded_lane(seed, agent, f"{tag}{'abcdefgh'[len(cands)]}", question)
            diag["candidates"].append(c["spec"])
            cands.append(c)
        return diag, cands
    if not st.get("runner_ups"):
        diag = diagnose(ctx, n_candidates())
    for i, spec in enumerate((diag.get("candidates") or [])[:n_candidates()]):
        slug = re.sub(r"[^a-z0-9-]+", "-", (spec.get("slug") or "change").lower()).strip("-")[:32] or "change"
        c = {"id": f"{tag}{'abcdef'[i]}", "slug": slug, "spec": spec, "target": spec.get("target_check"),
             "label": f"{tag}{'abcdef'[i]}-{slug}", "status": "", "reason": "", "runs": 0}
        c["agent"], refused = build_candidate(spec, agent)
        if c["target"] not in scorecard.CHECKS:
            refused = refused or f"target_check {c['target']!r} is not a scorecard check"
        if refused:
            c.update(status="refused", reason=f"refused in code: {refused}")
        cands.append(c)
    return diag, cands


def race(st: dict, dry_run: bool, mode: str = "auto") -> dict:
    """One round: propose, heat 1, heat 2 with reps added where unclear, decide, merge the best keeper, log.
    mode auto: an experiment round every second round while a question is open; 'experiment' or 'normal' forces it."""
    v = st["version"] + 1
    tag = f"dry-{time.strftime('%H%M')}" if dry_run else f"v{v}"
    question = open_question()
    if mode == "normal" or (mode == "auto" and (st.get("rounds", 0) % 2 == 1 or st.get("runner_ups"))):
        question = None
    if mode == "experiment":
        st = {**st, "runner_ups": []}
    agent = hrctl.read_agent()
    before = deployed_measurement(st, RACE["reps"][0])
    log(f"{tag}: deployed {st['deployed_label']}: {score_line(before, 'race')}"
        + (f" · experiment {question['id']}: {question['question']}" if question else ""))
    diag, cands = propose(st, agent, before, question, tag)
    log(f"{tag}: {diag.get('diagnosis')}")
    for c in cands:
        if c["status"]:
            log(f"{c['id']}: {c['reason']}")
    live = [c for c in cands if not c["status"]]
    for c in [c for c in live if not c.get("seeded")]:
        c["branch"] = f"coach/{c['label']}"
        c["branch_id"] = hrctl.new_branch(c["branch"])
        c["pushed"] = hrctl.push_agent(c["branch_id"], c["agent"], base=agent)
        hrctl.commit(c["branch_id"], f"coach {c['id']}: {c['spec'].get('change_summary', '')}"[:200])

    rc = {**RACE, **((question or {}).get("race") or {})}  # a question may widen the race (q7: all survivors, 5 reps)
    ctrl = {"id": f"{tag}0", "label": f"{tag}-control", "branch_id": hr.DEV_BRANCH, "control": True} if rc.get("control") else None
    if live:  # heat 1: practice, heat1_reps; the best heat2_max go on (with the control arm in the same batch)
        measure_all(live + ([ctrl] if ctrl else []), rc["heat1_reps"], "practice")
        before = ctrl["summary"] if ctrl else before
        for c in live:
            if drop_failed(c):
                continue
            ok, c["reason"] = heat1(before, c["summary"], c["target"])
            if not ok:
                c["status"] = "out in heat 1"
            log(f"{c['id']}: {c['reason']}")
        ranked = sorted([c for c in live if not c["status"]], key=lambda c: -heat1_gain(before, c))
        for c in ranked[rc["heat2_max"]:]:
            c.update(status="out in heat 1", reason=c["reason"] + f": not in the best {rc['heat2_max']}")
    reps_steps = rc["reps"]
    for step, reps in enumerate(reps_steps):  # heat 2: practice + check, reps added only where unclear
        racing = [c for c in live if c["status"] in ("", "unclear")]
        if not racing:
            break
        if ctrl:
            measure_all(racing + [ctrl], reps, "race")
            before = ctrl["summary"]
        else:
            before = deployed_measurement(st, reps)
            measure_all(racing, reps, "race")
        for c in racing:
            if drop_failed(c):
                continue
            b, a = comparable(before, c["summary"])
            c["before"], c["after"] = b, a
            final = step == len(reps_steps) - 1
            c["status"], c["reason"] = decide_experiment(b, a, final) if question else decide(b, a, c["target"], final)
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
    settled = close_question(question, cands, winner, dry_run) if question else None
    entries = changelog_entries(tag, diag, cands, winner, settled)
    if not dry_run:
        mark_ideas(cands, tag)
    save_round(tag, diag, agent, cands, entries)
    print("\n".join(entries))
    st["tried"] += [{"version": v, "change_summary": c["spec"].get("change_summary", ""), "outcome": c["status"],
                     "result": c["reason"][:240]} for c in cands]
    runner_round = bool(st.get("runner_ups")) and not question
    st["runner_ups"] = [c["spec"] for c in cands if c["status"] == "not merged" and not question and winner
                        and winner["status"] == "deployed"]
    if not dry_run:
        prepend_changelog("\n".join(entries))
        st["version"] = v
        st["rounds"] = st.get("rounds", 0) + (0 if runner_round else 1)
        save_state(st)
        if winner:
            record_history(tag, winner["after"])
    git_commit_push(f"Coach {tag}: {winner['status'] + ' ' + winner['id'] if winner else 'nothing merged'}: "
                    f"{len(cands)} candidates" + (f", experiment {question['id']}" if question else ""))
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


def git_commit_push(message: str) -> None:
    """Commit what the coach writes (CHANGELOG, iterations, agent, known commits, questions, targets), then push."""
    subprocess.run(["git", "add", "-A", "CHANGELOG.md", "iterations", "agent", "coach/known_commits.json",
                    "coach/questions.json", "coach/config.json", "coach/ideas.json"], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-q", "-m", message + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"],
                   cwd=ROOT, check=False)
    for _ in range(3):
        if subprocess.run(["git", "push", "-q"], cwd=ROOT).returncode == 0:
            return
        time.sleep(10)
    log("git push failed: will retry next round")


def main(argv: list[str]) -> int:
    """CLI: run rounds until --until, a STOP file, --once or --dry-run; the watchdog or the spend guard can stop it (exit 3, ALERT file)."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--until", default=HARD_STOP, help="HH:MM local; no new round after it")
    ap.add_argument("--dry-run", action="store_true", help="a full race; never merges or deploys, no state change")
    ap.add_argument("--mode", choices=["auto", "experiment", "normal"], default="auto",
                    help="auto: experiment round every second round while a question is open")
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
