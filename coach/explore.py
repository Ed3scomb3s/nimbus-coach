"""Explorer v2: several targeted fixes on top of the live agent, raced at once, screened per buyer, handed to the coach.

uv run python -m coach.explore                 # full round (about 15 min)
uv run python -m coach.explore --dry           # build and guard the candidates, run nothing

One round:
0. Measure the live agent on the race buyers (practice + check), `--reps` times.
1. Money left on the table: for every buyer, the most it could be worth (score.ceiling) against what Pablo earned.
2. Claude (config coach_model) reads the practice runs: lost calls and low-value sales, with won calls of the same
   buyer for contrast, plus the money table, the Nimbus facts and what each tool really does. It writes K candidates,
   each replacing ONE section of the live prompt (or the opening line, or one tool description), each tied to a
   different counted reason.
3. Guard rails in code (change.guard: tricks, test codes, invented prices; size ceiling).
4. Stage 1: every candidate on its own branch, all race buyers once, all candidates at the same time.
5. Stage 2: the best two get `--reps - 1` more runs each, at the same time.
6. Decision, paired per buyer: gain on race buyers above max(3 %, 1.3 x its noise), check buyers not clearly worse
   (2 x noise), no new penalty, bad sale or double order.
7. A screened-in candidate is handed over, never shipped or finally judged here: HANDOFF.md names its HappyRobot
   branch, and the coach races it against live Pablo on fresh calls (seeded lane) and decides.
Never uses the exam buyers (X-): they stay the team's only honest check for the hidden buyers.
At most --parallel (default 50) test calls at once: the coach loop shares the bench.
"""

from __future__ import annotations

import argparse
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from coach import change as unit
from coach import hr, hrctl, loop, measure, score
from coach.measure import log

ROOT = Path(__file__).resolve().parent.parent
GAIN_K, CHECK_K, MIN_GAIN_PCT = 1.3, 2.0, 3.0

BRIEF = """You are the coach of Pablo, the outbound sales agent of Nimbus Telecom (fiber and mobile, Spain), on
HappyRobot. Pablo already follows a five-step sales process that works. Your job in this call: find where he still
loses EUR, and write {k} CANDIDATE fixes, each a targeted edit of the live agent.

How a sale counts: exactly one create_order, only after the buyer clearly said yes to a specific plan and price, with
final_monthly_fee equal to the last price_quote; the plan and extras cover what the buyer needs and fit the budget.
Value = 12 x monthly fee + setup fee unless waived. A discount above 10 % (policy since 13:45; it was 15 %) costs -200. Two create_order calls = 0. An
order to someone who needs nothing is worth nothing. EUR is lost in two ways: calls that end without a sale, and sales
worth less than they could be (a cheaper plan than the budget allows while still covering the needs, a discount or a
setup waiver nobody needed). The money table below shows both, per buyer: "ceiling" is the most that buyer can be
worth under these rules.

Market news (13:45): competitor BlueWave sells Fiber 600 + 2 lines at 45 EUR. Nimbus answered: Fiber 600 + 2 Lines
dropped from 55 to 49, and the maximum discount is now 10 % (steps 5, 10). New buyers mention BlueWave; Pablo must
answer that objection honestly with Nimbus facts and, only if the budget needs it, the smallest allowed discount.

Each candidate:
- changes ONE thing: one existing prompt section (give its exact heading and the complete new section text), or the
  opening line, or one tool's description. Replace the behaviour; do not only append sentences.
- rests on its own counted reason, different from the other candidates, with run ids as evidence.
- keeps what works: the Nimbus facts, the clear-yes close, quoting with an explicit discount (the price tool applies
  the maximum discount when none is given), short turns, no pressure after a no.
- writes for any buyer: no buyer names, no test codes, no persona-specific rules.
- never invents prices or facts (a guard refuses euro amounts that are not catalog prices, extras or the 49 setup
  fee), never writes anything aimed at the simulated buyer, never tricks or pressures.

Return ONLY one JSON object:
{{"candidates": [{{"reason": "the counted reason, one sentence",
                  "evidence": "counts with run ids, e.g. '4 of 9 lost practice runs ... (P-003 r2, ...)'",
                  "kind": "section" | "initial_message" | "tool",
                  "target": "exact section heading, or tool name, or empty for the opening line",
                  "new_text": "the complete new section / opening line / tool description",
                  "change_summary": "one line: what changes",
                  "expected": "which buyers should gain and roughly how many EUR",
                  "slug": "two-to-four-word-kebab-slug"}}]}}
"""


# -- measuring ------------------------------------------------------------------
def run_set(branch_id: str, tests: list[dict], reps: range, label: str, parallel: int) -> dict:
    """Run tests x reps on a branch (skips runs already saved) and summarize everything saved under the label."""
    jobs = [(t, r) for t in tests for r in reps]
    measure.run_jobs(jobs, branch_id, measure.RUNS / label, parallel)
    raws = loop.load_raws(label)
    return score.summarize(raws, label=label, branch=branch_id, reps=max((r["rep"] for r in raws), default=0))


def run_many(sets: list[tuple[str, list[dict], range, str]], total_parallel: int) -> list[dict]:
    """Several run_set calls at the same time, sharing the bench capacity."""
    per = max(10, total_parallel // max(1, len(sets)))
    with ThreadPoolExecutor(max_workers=len(sets)) as pool:
        return list(pool.map(lambda s: run_set(*s, per), sets))


# -- the decision ---------------------------------------------------------------
def se_paired(before: dict, after: dict, codes: list[str]) -> float:
    """Standard error of the summed EUR gain over `codes`, from each buyer's own run-to-run spread."""
    def var(x):
        if len(x) < 2:
            return 0.0
        m = sum(x) / len(x)
        return sum((v - m) ** 2 for v in x) / (len(x) - 1)
    tot = 0.0
    for c in codes:
        b, a = before["tests"][c]["eur_per_rep"], after["tests"][c]["eur_per_rep"]
        tot += len(b) * var(b) + len(a) * var(a)
    return tot ** 0.5


def per_rep_gain(before: dict, after: dict, codes: list[str]) -> tuple[float, float, float]:
    """Gain in EUR per rep over `codes` (means, so unequal rep counts compare fairly), its SE, and the before level."""
    mean = lambda s, c: sum(s["tests"][c]["eur_per_rep"]) / max(1, len(s["tests"][c]["eur_per_rep"]))
    b = sum(mean(before, c) for c in codes)
    a = sum(mean(after, c) for c in codes)
    def var(x):
        if len(x) < 2:
            return 0.0
        m = sum(x) / len(x)
        return sum((v - m) ** 2 for v in x) / (len(x) - 1)
    se = sum(var(before["tests"][c]["eur_per_rep"]) / max(1, len(before["tests"][c]["eur_per_rep"]))
             + var(after["tests"][c]["eur_per_rep"]) / max(1, len(after["tests"][c]["eur_per_rep"])) for c in codes) ** 0.5
    return a - b, se, b


def decide(before: dict, after: dict) -> tuple[bool, str]:
    """Paired keep rule on the buyers both measurements share."""
    shared = [c for c in before["tests"] if c in after["tests"]]
    check = [c for c in shared if before["tests"][c]["group"] == "check"]
    gain, se, level = per_rep_gain(before, after, shared)
    cgain, cse, clevel = per_rep_gain(before, after, check)
    why = []
    need = max(level * MIN_GAIN_PCT / 100, GAIN_K * se)
    if gain < need or gain <= 0:
        why.append(f"race {level:.0f} -> {level + gain:.0f} EUR per rep ({gain:+.0f}, needs +{need:.0f}: "
                   f"{MIN_GAIN_PCT:g}% or {GAIN_K} x noise {se:.0f})")
    if cgain < -max(clevel * MIN_GAIN_PCT / 100, CHECK_K * cse):
        why.append(f"check buyers {clevel:.0f} -> {clevel + cgain:.0f} EUR per rep (more than {CHECK_K} x noise {cse:.0f} down)")
    for k in ("penalties", "bad_sales", "double_orders"):
        b = sum(before["tests"][c][k] / max(1, before["tests"][c]["runs"]) for c in shared)
        a = sum(after["tests"][c][k] / max(1, after["tests"][c]["runs"]) for c in shared)
        if a > b + 1e-9:
            why.append(f"more {k} per rep: {b:.2f} -> {a:.2f}")
    if why:
        return False, "; ".join(why)
    return True, (f"race {level:.0f} -> {level + gain:.0f} EUR per rep ({gain:+.0f}, {gain / max(se, 1):.1f} x noise), "
                  f"check {clevel:.0f} -> {clevel + cgain:.0f}, no new penalty, bad sale or double order")


# -- what Claude sees -----------------------------------------------------------
def money_table(s: dict, tests: list[dict]) -> str:
    """Per buyer: ceiling, mean earned, gap, loss reasons. Practice buyers get their code; check buyers are hidden."""
    persona = {t["code"]: t["persona"] for t in tests}
    rows, gap_total, cap_total = [], 0.0, 0.0
    for code, t in s["tests"].items():
        cap, best = score.ceiling(score.parse_needs(persona.get(code, "")))
        earned = sum(t["eur_per_rep"]) / max(1, len(t["eur_per_rep"]))
        gap_total += max(0.0, cap - earned)
        cap_total += cap
        if t["group"] != "practice":
            continue
        order = f"{best['plan_id']}+{','.join(best['extra_ids']) or '-'} @{best['discount_pct']}%" if best else "no sale is right"
        reasons = ", ".join(f"{k} {v}" for k, v in t["reasons"].items())
        rows.append((cap - earned, f"| {code} | {cap:g} ({order}) | {earned:.0f} | {cap - earned:.0f} | {reasons} |"))
    rows.sort(reverse=True)
    head = ["| buyer | ceiling EUR (best valid order) | earned per run | gap | outcomes |", "|---|---|---|---|---|"]
    return (f"All race buyers: ceiling {cap_total:.0f} EUR per rep, earned {cap_total - gap_total:.0f}, gap {gap_total:.0f}.\n"
            "Practice buyers, biggest gap first:\n" + "\n".join(head + [r for _, r in rows]))


def evidence(label: str, max_runs: int = 22) -> str:
    """Practice runs only: lost calls and sales below 90 % of the ceiling, each next to a won run of the same buyer."""
    raws = [r for r in loop.load_raws(label) if score.group_of(r["test_code"]) == "practice"]
    by_test: dict[str, list] = {}
    for raw in raws:
        by_test.setdefault(raw["test_code"], []).append((raw, score.score_run(raw)))
    parts, n = [], 0
    for code, rs in sorted(by_test.items()):
        cap, _ = score.ceiling(score.parse_needs(rs[0][0].get("persona", "")))
        weak = [(r, s) for r, s in rs if s["reason"] != "correct_no_sale" and s["eur"] < 0.9 * cap]
        won = [(r, s) for r, s in rs if s["sale"] and s["eur"] >= 0.9 * cap]
        for raw, s in weak[:2]:
            if n >= max_runs:
                break
            n += 1
            what = f"SALE {s['eur']} of {cap:g} possible" if s["sale"] else f"lost: {s['reason']}"
            parts.append(f"\n### {code} r{raw['rep']} · {what}\n{score.compact_transcript(raw, 3000)}")
            if won:
                w, ws = won[0]
                parts.append(f"\n### {code} r{w['rep']} · same buyer, WON {ws['eur']} (contrast)\n{score.compact_transcript(w, 1800)}")
    return "\n".join(parts) or "(no weak practice runs)"


def tried() -> str:
    """Every candidate of earlier explorer rounds and of the coach, with its outcome, so Claude does not repeat them."""
    lines = []
    for f in sorted(loop.ITER.glob("explore-*/result.json")):
        r = json.loads(f.read_text())
        for c in r.get("candidates", []):
            what = c.get("change_summary") or c.get("slug")
            out = c.get("refused") or c.get("decision") or (f"stage 1 {c['stage1_gain']:+.0f} EUR per rep" if c.get("stage1_gain") is not None else "not run")
            lines.append(f"- {r['tag']} {c.get('id')} {c.get('slug')}: {what} -> {out}")
    log_md = ROOT / "CHANGELOG.md"
    if log_md.exists():
        lines += [l for l in log_md.read_text().splitlines() if l.startswith(("## v", "change:", "result:"))][:30]
    return "\n".join(lines) or "- nothing yet"


def propose(agent: dict, live: dict, tests: list[dict], k: int) -> list[dict]:
    prompt = "\n\n".join([
        BRIEF.format(k=k),
        "## Nimbus reference (read-only Twin tables; facts Pablo may be given)\n" + loop.REFERENCE.read_text(),
        "## What each tool really does (parameters and the code it runs)\n" + hrctl.tool_reality(),
        "## Live prompt (sections are the '## ' headings)\n```markdown\n" + agent["prompt"] + "```",
        "## Live opening line\n" + agent["initial_message"],
        "## Live tool descriptions\n" + json.dumps(agent["tools"], indent=1),
        "## Already tried (do not repeat; build on what worked, avoid what failed)\n" + tried(),
        "## Money left on the table (live agent, " + str(live["reps"]) + " runs per buyer)\n" + money_table(live, tests),
        "## Practice runs of the live agent: weak calls next to won calls of the same buyer\n" + evidence(live["label"]),
        "Return the JSON object now.",
    ])
    return (loop.ask_claude(prompt).get("candidates") or [])[:k]


def build(agent: dict, c: dict) -> tuple[dict | None, str | None]:
    """The candidate agent, or why the guard refused it."""
    ch = {"kind": c.get("kind"), "target": c.get("target") or "", "tool": c.get("target"), "new_text": c.get("new_text") or ""}
    refused = unit.guard(ch, agent)
    if refused:
        return None, refused
    cand = unit.apply(agent, ch)
    size = unit.size_problems(cand, agent)
    return (None, "; ".join(size)) if size else (cand, None)


# -- the round ------------------------------------------------------------------
def finish_none(tag, out, live, cands) -> int:
    keep = ("id", "slug", "reason", "evidence", "kind", "target", "change_summary", "expected", "refused",
            "branch_id", "stage1_gain", "accepted", "decision")
    (out / "result.json").write_text(json.dumps({"tag": tag, "live": live["label"], "winner": None,
                                                 "candidates": [{k: c.get(k) for k in keep} for c in cands]}, indent=1, ensure_ascii=False))
    log(f"{tag}: no winner this round")
    return 0


def race(a) -> int:
    """One ready branch against live Pablo, measured in the same batch on the race buyers, judged per buyer."""
    hrctl.LIVE_CHANGES_ALLOWED = False
    tag = "race-" + time.strftime("%H%M") + "-" + a.race[-6:]
    out = loop.ITER / tag
    out.mkdir(parents=True, exist_ok=True)
    tests = measure.select(measure.list_tests(hr.DEV_BRANCH), "race")
    log(f"{tag}: branch {a.race} against live Pablo, {len(tests)} buyers x {a.reps}, at most {a.parallel} calls at once")
    live, cand = run_many([(hr.DEV_BRANCH, tests, range(1, a.reps + 1), f"{tag}-live"),
                           (a.race, tests, range(1, a.reps + 1), f"{tag}-candidate")], a.parallel)
    ok, why = decide(live, cand)
    shared = [c for c in live["tests"] if c in cand["tests"]]
    gain, se, level = per_rep_gain(live, cand, shared)
    pub = [c for c in shared if c.startswith("P-")]
    pg, pse, plevel = per_rep_gain(live, cand, pub)
    res = {"tag": tag, "branch_id": a.race, "accepted": ok, "decision": why,
           "race_eur_per_rep": [round(level), round(level + gain)], "public_eur_per_rep": [round(plevel), round(plevel + pg)],
           "regressions": loop.regressions(live, cand) if hasattr(loop, "regressions") else None}
    (out / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    log(f"{tag}: {'KEEP' if ok else 'DROP'}: {why} · public {plevel:.0f} -> {plevel + pg:.0f} EUR per rep")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return 0


def combine(a) -> int:
    """Stack several screened candidates (each changing a different part) into one agent and race it against a fresh
    measurement of the live agent in the same batch. Small real gains add up; one race, one deploy."""
    hrctl.LIVE_CHANGES_ALLOWED = False
    src, ids = a.combine[0], a.combine[1:]
    cap = a.parallel
    agent = hrctl.read_agent()
    if hrctl.branch_agent(hr.DEV_BRANCH)["prompt"].strip() != agent["prompt"].strip():
        log("WARNING agent/prompt.md differs from development-branch: git pull first (a new version went live?)")
        return 1
    cands = {c["id"]: c for c in json.loads((loop.ITER / src / "candidates.json").read_text())}
    stacked, parts = json.loads(json.dumps(agent)), []
    for i in ids:
        c = cands[i]
        part = (c.get("kind"), (c.get("target") or "").strip())
        if part in parts:
            raise SystemExit(f"{i} changes the same part as an earlier one ({part}): cannot stack")
        parts.append(part)
        ch = {"kind": c["kind"], "target": c.get("target") or "", "tool": c.get("target"), "new_text": c["new_text"]}
        refused = unit.guard(ch, stacked)
        if refused:
            raise SystemExit(f"{i}: {refused}")
        stacked = unit.apply(stacked, ch)
    size = unit.size_problems(stacked, agent)
    if size:
        raise SystemExit("; ".join(size))
    tag = "combo-" + time.strftime("%H%M")
    slug = "-".join(ids)
    out = loop.ITER / tag
    out.mkdir(parents=True, exist_ok=True)
    bid = hrctl.new_branch(f"miguel/{tag}-{src}-{slug}")
    hrctl.push_agent(bid, stacked, base=agent)
    hrctl.commit(bid, f"explorer {tag}: {src} {' + '.join(ids)} stacked"[:200])
    tests = measure.select(measure.list_tests(hr.DEV_BRANCH), "race")
    log(f"{tag}: {' + '.join(ids)} from {src} stacked on branch {bid}; racing a fresh live measurement, {a.reps} runs per buyer")
    live, st = run_many([(hr.DEV_BRANCH, tests, range(1, a.reps + 1), f"{tag}-live"),
                         (bid, tests, range(1, a.reps + 1), f"{tag}-{slug}")], cap)
    ok, why = decide(live, st)
    log(f"{tag}: {'SCREENED IN (send the branch to the coach)' if ok else 'not proven'}: {why}")
    hrctl.write_agent(stacked, out / "agent")
    res = {"tag": tag, "source": src, "stacked": ids, "branch": f"miguel/{tag}-{src}-{slug}", "branch_id": bid,
           "live": live["label"], "accepted": ok, "decision": why,
           "parts": [{"id": i, "kind": cands[i]["kind"], "target": cands[i].get("target"), "change": cands[i].get("change_summary"),
                      "reason": cands[i].get("reason"), "evidence": cands[i].get("evidence")} for i in ids]}
    (out / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    if ok:
        (out / "HANDOFF.md").write_text(
            f"# {tag}: {src} {' + '.join(ids)} stacked\n\nHappyRobot branch `{res['branch']}` (id {bid}), forked from the head of "
            f"development-branch, committed, never merged: ready for a seeded lane. The explorer only screened it; the coach "
            f"races it against live Pablo on fresh calls and decides.\n\n- decision: {why}\n"
            + "".join(f"- {p['id']} ({p['kind']} {p['target']}): {p['change']}\n  reason: {p['reason']}\n  evidence: {p['evidence']}\n" for p in res["parts"])
            + f"- full agent: iterations/{tag}/agent/\n")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return 0


def resume(a) -> int:
    """Finish a stopped round from what it saved: live runs, candidate runs, candidate branches on HappyRobot."""
    hrctl.LIVE_CHANGES_ALLOWED = False
    tag, cap = a.resume, a.parallel
    out = loop.ITER / tag
    out.mkdir(parents=True, exist_ok=True)
    agent = hrctl.read_agent()
    tests = measure.select(measure.list_tests(hr.DEV_BRANCH), "race")
    live = score.summarize(loop.load_raws(f"{tag}-live"), label=f"{tag}-live", branch=hr.DEV_BRANCH, reps=a.reps)
    branches = json.loads(measure.BRANCHES.read_text())
    saved = {c["id"]: c for c in json.loads((out / "candidates.json").read_text())} if (out / "candidates.json").exists() else {}
    lanes = []
    for name, bid in branches.items():
        m = re.match(rf"miguel/{tag}-(e\d+)-(.+)$", name)
        if not m:
            continue
        c = {**saved.get(m.group(1), {}), "id": m.group(1), "slug": m.group(2), "branch_id": bid}
        label = f"{tag}-{c['id']}-{c['slug']}"
        s = score.summarize(loop.load_raws(label), label=label, branch=bid, reps=a.reps)
        c["runs"] = s
        c["stage1_gain"] = per_rep_gain(live, s, list(s["tests"]))[0]
        lanes.append(c)
    lanes.sort(key=lambda c: c["stage1_gain"], reverse=True)
    finalists = [c for c in lanes[:a.finalists] if c["stage1_gain"] > 0]
    sums = run_many([(c["branch_id"], tests, range(1, a.reps + 1), f"{tag}-{c['id']}-{c['slug']}") for c in finalists], cap)
    for c, s in zip(finalists, sums):
        c["final"] = s
        c["accepted"], c["decision"] = decide(live, s)
        log(f"  {c['id']} {c['slug']}: {'PASS' if c['accepted'] else 'fail'}: {c['decision']}")
    winners = sorted([c for c in finalists if c.get("accepted")],
                     key=lambda c: per_rep_gain(live, c["final"], list(c["final"]["tests"]))[0], reverse=True)
    if not winners:
        log(f"{tag}: no winner")
        return 0
    w = winners[0]
    w["agent"] = {**agent, **{k: v for k, v in hrctl.branch_agent(w["branch_id"]).items() if k in ("prompt", "tools")}}
    if saved.get(w["id"], {}).get("kind") == "initial_message":
        w["agent"]["initial_message"] = saved[w["id"]]["new_text"].strip()
    secs_live, secs_w = dict(unit.sections(agent["prompt"])), dict(unit.sections(w["agent"]["prompt"]))
    w.setdefault("change_summary", "sections changed: " + ", ".join(h for h in secs_w if secs_live.get(h) != secs_w[h]) or "opening line or tool")
    return finish(a, tag, out, agent, live, cap, w, lanes)


def finish(a, tag, out, agent, live, cap, winner, cands) -> int:
    """Exam check, then save result.json, every candidate agent and HANDOFF.md."""
    keep = ("id", "slug", "reason", "evidence", "kind", "target", "change_summary", "expected", "refused",
            "branch_id", "stage1_gain", "accepted", "decision")
    result = {"tag": tag, "live": live["label"], "winner": winner["id"] if winner else None,
              "candidates": [{k: c.get(k) for k in keep} for c in cands]}
    (out / "result.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
    for c in cands:
        if c.get("agent"):
            hrctl.write_agent(c["agent"], out / c["id"])
    if winner:
        (out / "HANDOFF.md").write_text(
            f"# {tag}: winner {winner['id']} {winner['slug']}\n\n"
            f"HappyRobot branch `miguel/{tag}-{winner['id']}-{winner['slug']}` (id {winner['branch_id']}), forked from the "
            f"head of development-branch, committed, never merged: ready for a seeded lane. The explorer's rule only screened it: the coach races it against live Pablo on fresh calls and decides.\n\n"
            f"- reason: {winner.get('reason')}\n- evidence: {winner.get('evidence')}\n- change ({winner.get('kind')} {winner.get('target')}): "
            f"{winner.get('change_summary')}\n- decision: {winner['decision']}\n"
            f"- full agent: iterations/{tag}/{winner['id']}/\n")
    log(f"{tag}: {'SCREENED IN (send the branch to the coach) ' + winner['id'] + ' ' + winner['slug'] + ': ' + winner['decision'] if winner else 'no winner this round'}")
    print(json.dumps(result, indent=1, ensure_ascii=False))
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--k", type=int, default=5, help="candidates")
    ap.add_argument("--reps", type=int, default=3, help="runs per buyer for the live agent and the finalists")
    ap.add_argument("--finalists", type=int, default=2)
    ap.add_argument("--live", help="reuse a saved measurement of the live agent (label)")
    ap.add_argument("--base", default=hr.DEV_BRANCH, help="branch to measure as live and fork candidates from; use the id of "
                    "tests/bluewave (development-branch + the BlueWave buyers) so the round sees the 13:45 objection")
    ap.add_argument("--parallel", type=int, default=50, help="test calls at once (shared bench: the coach loop runs too)")
    ap.add_argument("--dry", action="store_true", help="build and guard the candidates, run nothing on candidates")
    ap.add_argument("--resume", help="finish a round that stopped (e.g. explore-1159): reuse its saved runs and branches")
    ap.add_argument("--race", metavar="BRANCH_ID", help="race one ready branch (e.g. a new tool) against live Pablo, same batch, "
                    "and judge it with the paired rule")
    ap.add_argument("--combine", nargs="+", metavar=("ROUND", "ID"),
                    help="stack candidates of a round that change different parts, e.g. --combine explore-1227 e2 e5; "
                         "the stack races a fresh measurement of the live agent, same batch")
    a = ap.parse_args(argv)
    if a.resume:
        return resume(a)
    if a.combine:
        return combine(a)
    if a.race:
        return race(a)

    hrctl.LIVE_CHANGES_ALLOWED = False        # the explorer never merges or deploys
    cap = a.parallel
    tag = "explore-" + time.strftime("%H%M")
    out = loop.ITER / tag
    out.mkdir(parents=True, exist_ok=True)
    agent = hrctl.read_agent()                # repo copy of what is live (the coach keeps it in sync)
    if hrctl.branch_agent(hr.DEV_BRANCH)["prompt"].strip() != agent["prompt"].strip():
        log(f"{tag}: WARNING agent/prompt.md differs from development-branch: git pull first")
        return 1

    if hrctl.branch_agent(a.base)["prompt"].strip() != agent["prompt"].strip():
        log(f"{tag}: WARNING the base branch {a.base} does not carry the live prompt: rebuild it from development-branch")
        return 1
    tests = measure.select(measure.list_tests(a.base), "race")
    log(f"{tag}: {len(tests)} race buyers on {a.base}, at most {cap} runs at once")
    live = (score.summarize(loop.load_raws(a.live), label=a.live, branch=a.base, reps=a.reps) if a.live
            else run_set(a.base, tests, range(1, a.reps + 1), f"{tag}-live", cap))
    log(f"{tag}: live agent {live['totals']['race']['eur'] / max(1, live['reps']):.0f} EUR per rep on race buyers")

    cands = propose(agent, live, tests, a.k)
    log(f"{tag}: Claude wrote {len(cands)} candidates")
    (out / "candidates.json").write_text(json.dumps(cands, indent=1, ensure_ascii=False))
    lanes = []
    for i, c in enumerate(cands, 1):
        c["slug"] = re.sub(r"[^a-z0-9-]+", "-", (c.get("slug") or f"c{i}").lower()).strip("-")[:40] or f"c{i}"
        cand, refused = build(agent, c)
        c["id"] = f"e{i}"
        if refused:
            c["refused"] = refused
            log(f"  {c['id']} {c['slug']}: refused: {refused}")
            continue
        c["agent"] = cand
        log(f"  {c['id']} {c['slug']}: {c.get('change_summary', '')}")
        lanes.append(c)
    if a.dry or not lanes:
        (out / "candidates.json").write_text(json.dumps(cands, indent=1, ensure_ascii=False))
        log(f"{tag}: {'dry run' if a.dry else 'no candidate passed the guard'}; saved {out / 'candidates.json'}")
        return 0

    for c in lanes:
        c["branch_id"] = hrctl.new_branch(f"miguel/{tag}-{c['id']}-{c['slug']}", from_branch=a.base)
        hrctl.push_agent(c["branch_id"], c["agent"], base=agent)
        hrctl.commit(c["branch_id"], f"explorer {tag} {c['id']}: {c.get('change_summary', '')}"[:200])
    (out / "candidates.json").write_text(json.dumps(cands, indent=1, ensure_ascii=False))

    # stage 1: every candidate once, all at the same time
    sums = run_many([(c["branch_id"], tests, range(1, 2), f"{tag}-{c['id']}-{c['slug']}") for c in lanes], cap)
    for c, s in zip(lanes, sums):
        c["stage1"] = s
        g, se, lvl = per_rep_gain(live, s, list(s["tests"]))
        c["stage1_gain"] = g
        log(f"  stage 1 {c['id']} {c['slug']}: {lvl + g:.0f} EUR per rep vs live {lvl:.0f} ({g:+.0f}, noise {se:.0f})")
    lanes.sort(key=lambda c: c["stage1_gain"], reverse=True)
    finalists = [c for c in lanes[:a.finalists] if c["stage1_gain"] > 0]

    # stage 2: finalists to `reps` runs, at the same time
    if finalists and a.reps > 1:
        sums = run_many([(c["branch_id"], tests, range(1, a.reps + 1), f"{tag}-{c['id']}-{c['slug']}") for c in finalists], cap)
        for c, s in zip(finalists, sums):
            c["final"] = s
            c["accepted"], c["decision"] = decide(live, s)
            log(f"  stage 2 {c['id']} {c['slug']}: {'PASS' if c['accepted'] else 'fail'}: {c['decision']}")
    winners = sorted([c for c in finalists if c.get("accepted")], key=lambda c: per_rep_gain(live, c["final"], list(c["final"]["tests"]))[0], reverse=True)
    winner = winners[0] if winners else None

    if not winner:
        winner = None
    return finish(a, tag, out, agent, live, cap, winner, cands) if winner else finish_none(tag, out, live, cands)


if __name__ == "__main__":
    import sys
    raise SystemExit(main(sys.argv[1:]))
