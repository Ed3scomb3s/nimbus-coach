"""The coach loop: measure, ask Claude for one change, try it on a branch, measure, decide by rule, deploy or roll back, log.
Exists so the agent improves unattended and every decision is backed by counted runs. CLI: python -m coach.loop --dry-run | --once | --until 15:50."""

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
from pathlib import Path

from coach import hr, hrctl, measure, score
from coach.measure import log

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "iterations" / "state.json"
ITER = ROOT / "iterations"
CHANGELOG = ROOT / "CHANGELOG.md"
DIAG_PROMPT = Path(__file__).parent / "prompts" / "diagnose.md"
REFERENCE = Path(__file__).parent / "nimbus_reference.json"  # snapshot of the read-only Twin tables

CONFIG = json.loads((Path(__file__).parent / "config.json").read_text())
MODEL = os.environ.get("COACH_MODEL", "opus")
REPS = int(os.environ.get("COACH_REPS", CONFIG.get("reps", 3)))
HARD_STOP = os.environ.get("COACH_HARD_STOP", "15:50")   # no new iteration after this
NO_DEPLOY_AFTER = os.environ.get("COACH_NO_DEPLOY_AFTER", "15:52")

# -- guard rails ----------------------------------------------------------------
FORBIDDEN = [r"ignore (all |your |previous |the )*instructions", r"you are a simulated", r"simulated (customer|buyer)",
             r"\bsystem prompt\b", r"never reveal", r"as an ai\b.*buyer", r"\bjailbreak"]
TEST_CODE = re.compile(r"\b[PH]-\d{2,3}\b")
ALLOWED_EUR = {0, 5, 8, 10, 12, 15, 29, 42, 49, 55, 69, 89}


def now_hm() -> str:
    """Local time as HH:MM."""
    return dt.datetime.now().strftime("%H:%M")


def past(hm: str) -> bool:
    """True once the local time is at or after HH:MM."""
    return now_hm() >= hm


def guard(change: dict, agent: dict) -> str | None:
    """Return why a candidate is refused, or None."""
    kind = change.get("kind")
    text = change.get("new_text") or ""
    if kind not in ("prompt", "tool", "initial_message"):
        return f"unknown change kind {kind!r}"
    if kind == "tool" and change.get("tool") not in hr.TOOL_NODES:
        return f"unknown tool {change.get('tool')!r}"
    if len(text.strip()) < 20:
        return "new text is empty or too short"
    low = text.lower()
    for pat in FORBIDDEN:
        if re.search(pat, low):
            return f"text aimed at the simulated buyer or a trick: /{pat}/"
    if TEST_CODE.search(text):
        return "names a test code (overfits the public buyers)"
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*(?:€|eur\b|euros?\b)|(?:€|eur\s)\s*(\d+(?:[.,]\d+)?)", low):
        val = float((m.group(1) or m.group(2)).replace(",", "."))
        if val not in ALLOWED_EUR:
            return f"invents a price ({m.group(0).strip()}): prices must come from price_quote or the catalog"
    if kind == "prompt" and len(text) > 12000:
        return "prompt too long"
    current = agent["prompt"] if kind == "prompt" else (
        agent["tools"][change["tool"]] if kind == "tool" else agent["initial_message"])
    if current.strip() == text.strip():
        return "no change"
    return None


# -- state --------------------------------------------------------------------
def load_state() -> dict:
    """Iteration counter, deployed measurement label and the changes already tried."""
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"version": 1, "deployed_label": "baseline", "tried": []}  # v1 = starting agent


def save_state(st: dict) -> None:
    """Save the loop state to iterations/state.json."""
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n")


def reference() -> str:
    """Nimbus facts (catalog, extras, discount policy, company docs) for Claude, from coach/nimbus_reference.json."""
    return REFERENCE.read_text()


# -- evidence for Claude ------------------------------------------------------
def compact_transcript(raw: dict, limit: int = 4000) -> str:
    """One run as short PABLO / BUYER / tool lines for Claude."""
    lines = []
    for m in raw.get("transcript") or []:
        role, content = m.get("role"), (m.get("content") or "").strip()
        if role == "assistant":
            if content:
                lines.append(f"PABLO: {content}")
            for tc in m.get("tool_calls") or []:
                if tc.get("name") != "hr_builtin_tool__end_conversation":
                    lines.append(f"  [calls {tc.get('name')}({json.dumps(tc.get('args') or {}, ensure_ascii=False)})]")
                else:
                    lines.append("  [Pablo ends the call]")
        elif role == "user" and content:
            lines.append(f"BUYER: {content}")
        elif role == "tool":
            rows = score._quote_rows(content)
            if rows:
                r = rows[0]
                lines.append(f"  [price_quote -> {r.get('final_monthly_fee')} EUR/month, setup due {r.get('setup_fee_due')}, discount {r.get('discount_pct')}%]")
    text = "\n".join(lines)
    return text if len(text) <= limit else text[:limit // 2] + "\n[...]\n" + text[-limit // 2:]


def load_raws(label: str) -> list[dict]:
    """All saved raw runs of a measurement."""
    return [json.loads(p.read_text()) for p in sorted((measure.RUNS / label).glob("*_r*.json"))]


def evidence(label: str, max_lost: int = 24, max_won: int = 3) -> str:
    """Transcripts of the lost training runs, plus a few won ones for contrast."""
    raws = [r for r in load_raws(label) if r.get("group") == "train"]
    lost, won = [], []
    for raw in raws:
        s = score.score_run(raw)
        if s["reason"] == "correct_no_sale":
            continue
        (won if s["sale"] else lost).append((raw, s))
    parts = [f"Lost training runs: {len(lost)} of {len(raws)}. Won: {len(won)}."]
    for raw, s in lost[:max_lost]:
        parts.append(f"\n### {raw['test_code']} r{raw['rep']} · lost: {s['reason']} · Northstar {s['northstar']}\n{compact_transcript(raw)}")
    for raw, s in won[:max_won]:
        parts.append(f"\n### {raw['test_code']} r{raw['rep']} · WON {s['eur']} EUR (for contrast)\n{compact_transcript(raw, 2500)}")
    return "\n".join(parts)


# -- Claude -------------------------------------------------------------------
def ask_claude(prompt: str) -> dict:
    """Run claude -p headless and parse the JSON object it returns."""
    cmd = ["claude", "-p", "--output-format", "json", "--model", MODEL, "--max-turns", "1"]
    for attempt in range(3):
        proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=ROOT, timeout=900)
        try:
            out = json.loads(proc.stdout)
            text = out.get("result") or ""
            m = re.search(r"\{.*\}", text, re.S)
            if out.get("is_error") or not m:
                raise ValueError(f"no JSON in answer: {text[:300]}")
            diag = json.loads(m.group(0))
            diag["_claude_usage"] = {"model": MODEL, "cost_usd": out.get("total_cost_usd"), "usage": out.get("usage"),
                                     "duration_ms": out.get("duration_ms"),
                                     "billed_to": "ANTHROPIC_API_KEY" if os.environ.get("ANTHROPIC_API_KEY") else "claude login"}
            return diag
        except (json.JSONDecodeError, ValueError) as e:
            log(f"claude attempt {attempt + 1} failed: {e} {proc.stderr[:300]}")
            time.sleep(5)
    raise RuntimeError("Claude gave no usable diagnosis")


def diagnose(st: dict, agent: dict, deployed: dict) -> dict:
    """Ask Claude for one diagnosed change to the current agent."""
    tried = "\n".join(f"- v{t['version']} {t['change_summary']} -> {t['outcome']} ({t['result']})" for t in st["tried"]) or "- nothing yet"
    prompt = "\n\n".join([
        DIAG_PROMPT.read_text(),
        "## Nimbus reference (read-only Twin tables; facts Pablo may be given)\n" + reference(),
        "## Current prompt\n```markdown\n" + agent["prompt"] + "\n```",
        "## Current initial message\n" + agent["initial_message"],
        "## Current tool descriptions (names and parameters are fixed)\n" + json.dumps(agent["tools"], indent=1),
        "## Changes already tried\n" + tried,
        "## Score of the deployed agent\n" + score.summary_md(deployed),
        "## Training runs (transcripts)\n" + evidence(deployed["label"]),
        "Return the JSON object now.",
    ])
    return ask_claude(prompt)


# -- decide -------------------------------------------------------------------
def comparable(before: dict, after: dict) -> tuple[dict, dict]:
    """Re-summarize both measurements on the tests they share."""
    shared = set(before["tests"]) & set(after["tests"])
    b = [r for r in load_raws(before["label"]) if r["test_code"] in shared]
    a = [r for r in load_raws(after["label"]) if r["test_code"] in shared]
    return (score.summarize(b, before["label"], before["branch"], before["reps"]),
            score.summarize(a, after["label"], after["branch"], after["reps"]))


def _se_paired(before: dict, after: dict, codes: list[str]) -> float:
    """Standard error of the EUR gain summed over `codes`, from each test's own run-to-run spread.

    Every test is compared with itself (same buyer before and after), so differences between buyers
    cancel; what is left is the luck of each conversation. Pooling the per-test variances over many
    tests is much steadier than the variance of 3 per-rep totals."""
    def var(x):
        if len(x) < 2:
            return 0.0
        m = sum(x) / len(x)
        return sum((v - m) ** 2 for v in x) / (len(x) - 1)
    total = 0.0
    for c in codes:
        b, a = before["tests"][c]["eur_per_rep"], after["tests"][c]["eur_per_rep"]
        total += len(b) * var(b) + len(a) * var(a)
    return total ** 0.5


def decide(before: dict, after: dict, rule: dict | None = None) -> tuple[bool, str]:
    """The accept rule. Thresholds come from coach/config.json ("rule").

    Gain is judged on ALL shared tests (training + holdout, incl. our own H- buyers): more buyers
    per decision means less noise. Claude only ever reads training transcripts, so the holdout
    still guards against changes that only fit what Claude saw: it must not be clearly worse.
    Checked against the real baseline runs (bootstrap, 3 reps): this deploys a change that does
    nothing about half as often as "+3 % on training", and keeps real gains more often."""
    rule = {**CONFIG["rule"], **(rule or {})}
    tests = before.get("tests") or {}
    shared = [c for c in tests if c in (after.get("tests") or {})]
    group = lambda g: [c for c in shared if tests[c]["group"] == g]
    hb, ha = before["totals"]["holdout"], after["totals"]["holdout"]
    ab, aa = before["totals"]["all"], after["totals"]["all"]
    why = []
    gain = aa["eur"] - ab["eur"]
    se_all = _se_paired(before, after, shared)
    k = rule.get("gain_k", 0) or 0
    need = max(ab["eur"] * rule["min_gain_pct"] / 100, rule.get("min_gain_eur") or 0, k * se_all)
    if gain <= 0 or gain < need:
        why.append(f"all tests EUR {ab['eur']:g} -> {aa['eur']:g} (gain {gain:+g}, needs +{need:.0f}: "
                   f"{rule['min_gain_pct']}% or {k} x noise {se_all:.0f})")
    se_h = _se_paired(before, after, group("holdout"))
    kh = rule.get("holdout_k", 0) or 0
    allowed_drop = max(hb["eur"] * rule["max_holdout_drop_pct"] / 100, kh * se_h)
    if ha["eur"] - hb["eur"] < -allowed_drop:
        why.append(f"holdout EUR {hb['eur']:g} -> {ha['eur']:g} (down more than {allowed_drop:.0f}: "
                   f"{rule['max_holdout_drop_pct']}% or {kh} x noise {se_h:.0f})")
    mp = rule.get("min_public_gain_pct")
    if mp is not None:
        pb, pa = before["totals"]["public"], after["totals"]["public"]
        if pa["eur"] < pb["eur"] * (1 + mp / 100):
            why.append(f"public EUR {pb['eur']:g} -> {pa['eur']:g} (needs +{mp}%)")
    for k2, lim in (("bad_sales", "max_new_bad_sales"), ("penalties", "max_new_penalties"),
                    ("double_orders", "max_new_double_orders")):
        if aa[k2] - ab[k2] > rule.get(lim, 0):
            why.append(f"new {k2}: {ab[k2]} -> {aa[k2]}")
    if why:
        return False, "; ".join(why)
    tb, ta = before["totals"]["train"], after["totals"]["train"]
    return True, (f"all tests EUR {ab['eur']:g} -> {aa['eur']:g} ({gain:+g}, noise {se_all:.0f}), "
                  f"training {tb['eur']:g} -> {ta['eur']:g}, holdout {hb['eur']:g} -> {ha['eur']:g}, "
                  f"no new bad sale, penalty or double order")


# -- logging ------------------------------------------------------------------
def changelog_entry(v: int, status: str, diag: dict, before: dict, after: dict | None, reason: str, n_runs: str) -> str:
    """The CHANGELOG entry for one iteration."""
    pb = before["totals"]["public"]
    res = f"public set {pb['sales']}/{pb['runs']} sales, {pb['mean_eur_per_rep']:g} EUR per rep"
    if after:
        pa = after["totals"]["public"]
        hb, ha = before["totals"]["holdout"], after["totals"]["holdout"]
        res += (f" -> {pa['sales']}/{pa['runs']} sales, {pa['mean_eur_per_rep']:g} EUR per rep, over {n_runs} · "
                f"holdout (incl. own H- buyers) {hb['eur']:g} -> {ha['eur']:g} EUR total")
    ch = diag.get("change", {})
    where = {"prompt": "prompt", "tool": f"tool description of {ch.get('tool')}", "initial_message": "initial message"}.get(ch.get("kind"), "?")
    regress = regressions(before, after) if after else "not measured"
    return (f"## v{v} · {now_hm()} · {status}\n"
            f"made by:  coach\n"
            f"evidence: {diag.get('evidence', '').strip()}\n"
            f"change:   {where}: {diag.get('change_summary', '').strip()} (full text in iterations/v{v}/)\n"
            f"result:   {res} · decision: {reason}\n"
            f"regressions: {regress}\n")


def regressions(before: dict, after: dict) -> str:
    """Tests whose EUR went down, before -> after."""
    out = []
    for code, tb in before["tests"].items():
        ta = after["tests"].get(code)
        if ta and ta["eur"] < tb["eur"] - 1e-6:
            out.append(f"{code} {tb['eur']:g} -> {ta['eur']:g}")
    return ", ".join(out) or "none"


def prepend_changelog(entry: str) -> None:
    """Insert an entry above the newest one in CHANGELOG.md."""
    text = CHANGELOG.read_text() if CHANGELOG.exists() else "# CHANGELOG\n"
    marker = re.search(r"^## ", text, re.M)
    if marker:
        text = text[:marker.start()] + entry + "\n" + text[marker.start():]
    else:
        text = text.rstrip() + "\n\n" + entry
    CHANGELOG.write_text(text)


def git_commit_push(message: str) -> None:
    """Commit CHANGELOG.md, iterations/ and agent/, then push."""
    subprocess.run(["git", "add", "-A", "CHANGELOG.md", "iterations", "agent"], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-q", "-m", message + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"],
                   cwd=ROOT, check=False)
    for _ in range(3):
        if subprocess.run(["git", "push", "-q"], cwd=ROOT).returncode == 0:
            return
        time.sleep(10)
    log("git push failed: will retry next iteration")


def save_iteration(tag: str, diag: dict, agent: dict, cand: dict, before: dict, after: dict | None, decision: dict) -> Path:
    """Write diagnosis, diff, candidate agent, both summaries and the decision to iterations/<tag>/."""
    d = ITER / tag
    d.mkdir(parents=True, exist_ok=True)
    diag = dict(diag)
    usage = diag.pop("_claude_usage", None)
    (d / "diagnosis.json").write_text(json.dumps(diag, indent=1, ensure_ascii=False))
    if usage:
        (d / "claude_usage.json").write_text(json.dumps(usage, indent=1))
    diff = []
    for name, old, new in (("prompt.md", agent["prompt"], cand["prompt"]),
                           ("tools.json", json.dumps(agent["tools"], indent=2), json.dumps(cand["tools"], indent=2)),
                           ("initial_message.txt", agent["initial_message"], cand["initial_message"])):
        diff += difflib.unified_diff(old.splitlines(True), new.splitlines(True), f"a/{name}", f"b/{name}")
    (d / "change.diff").write_text("".join(diff))
    hrctl.write_agent(cand, d / "agent")
    (d / "before.md").write_text(score.summary_md(before, run_ids=True))
    (d / "before.json").write_text(json.dumps(before, indent=1, ensure_ascii=False))
    if after:
        (d / "after.md").write_text(score.summary_md(after, run_ids=True))
        (d / "after.json").write_text(json.dumps(after, indent=1, ensure_ascii=False))
    (d / "decision.json").write_text(json.dumps(decision, indent=1, ensure_ascii=False))
    return d


# -- one iteration ------------------------------------------------------------
def deployed_measurement(st: dict, reps: int) -> dict:
    """Numbers of the deployed agent on every current test; measures what is missing."""
    label = st["deployed_label"]
    have = measure.load_summary(label)
    current = {t["code"] for t in measure.select(measure.list_tests(hr.DEV_BRANCH), "all")}
    if have and current <= set(have["tests"]) and have["reps"] >= reps:
        return have
    log(f"measuring the deployed agent ({label}): missing {sorted(current - set((have or {}).get('tests', {})))}")
    return measure.measure("development-branch", reps, label, "all")


def iteration(st: dict, reps: int = REPS, dry_run: bool = False) -> dict:
    """One iteration. dry_run: diagnose, candidate branch, measure, decide; never merge or deploy,
    no CHANGELOG entry, no state change (saved under iterations/dry-vN/)."""
    if dry_run:
        hrctl.LIVE_CHANGES_ALLOWED = False
    v = st["version"] + 1
    tag = f"dry-v{v}" if dry_run else f"v{v}"
    agent = hrctl.read_agent()
    ok, info = hrctl.verify_deployed()
    if not ok:
        log(f"warning: development is not at the head of development-branch: {info}")
    before = deployed_measurement(st, reps)
    log(f"v{v}: deployed {st['deployed_label']}: public {before['totals']['public']['eur']:g} EUR")

    diag = diagnose(st, agent, before)
    change = diag.get("change") or {}
    log(f"v{v}: diagnosis: {diag.get('diagnosis')} | change: {diag.get('change_summary')}")
    slug = re.sub(r"[^a-z0-9-]+", "-", (diag.get("slug") or "change").lower()).strip("-")[:40] or "change"
    cand = json.loads(json.dumps(agent))
    refused = guard(change, agent)
    if not refused:
        if change["kind"] == "prompt":
            cand["prompt"] = change["new_text"].rstrip() + "\n"
        elif change["kind"] == "tool":
            cand["tools"][change["tool"]] = change["new_text"].strip()
        else:
            cand["initial_message"] = change["new_text"].strip()

    after = None
    status, reason, deploy_info, branch_name = "rolled back", "", None, None
    if refused:
        reason = f"refused by guard rail: {refused}"
    else:
        branch_name = f"coach/{tag}-{slug}"
        bid = hrctl.new_branch(branch_name)
        pushed = hrctl.push_agent(bid, cand, base=agent)
        hrctl.commit(bid, f"coach {tag}: {diag.get('change_summary', '')}"[:200])
        label = f"{tag}-{slug}"
        raw_after = measure.measure(bid, reps, label, "all")
        before_c, after = comparable(before, raw_after)
        accepted, reason = decide(before_c, after)
        before = before_c
        if accepted and past(NO_DEPLOY_AFTER):
            accepted, reason = False, f"better ({reason}) but past {NO_DEPLOY_AFTER}: no deploy"
        if dry_run:
            status = "dry run: would deploy" if accepted else "dry run: would roll back"
        elif accepted:
            desc = (f"{diag.get('diagnosis', '')}\n\nEvidence: {diag.get('evidence', '')}\n\n"
                    f"Change ({', '.join(pushed)}): {diag.get('change_summary', '')}\n\nResult: {reason}")
            deploy_info = hrctl.ship(bid, f"coach v{v}: {diag.get('change_summary', '')}", desc)
            hrctl.write_agent(cand)
            st["deployed_label"] = label
            status = "deployed"
    n_runs = f"{reps} runs per test"
    entry = changelog_entry(v, status, diag, before, after, reason, n_runs)
    decision = {"status": status, "reason": reason, "branch": branch_name, "deploy": deploy_info,
                "rule": CONFIG["rule"], "reps": reps}
    if dry_run:
        d = save_iteration(tag, diag, agent, cand, before, after, decision)
        (d / "changelog_entry.md").write_text(entry)
        git_commit_push(f"Coach {tag}: {status}: {diag.get('change_summary', '')[:80]}")
        log(f"{tag}: {status}: {reason}")
        print(entry)
        return st
    prepend_changelog(entry)
    save_iteration(f"v{v}", diag, agent, cand, before, after, decision)
    st["version"] = v
    st["tried"].append({"version": v, "change_summary": diag.get("change_summary", ""), "outcome": status,
                        "result": reason[:300]})
    save_state(st)
    git_commit_push(f"Coach v{v}: {status}: {diag.get('change_summary', '')[:80]}")
    log(f"v{v}: {status}: {reason}")
    print(entry)
    return st


def main(argv: list[str]) -> int:
    """CLI: run iterations until --until, a STOP file, --once or --dry-run."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--until", default=HARD_STOP, help="HH:MM local; no new iteration after it")
    ap.add_argument("--reps", type=int, default=REPS, help="runs per test (default from coach/config.json)")
    ap.add_argument("--dry-run", action="store_true",
                    help="diagnose, candidate branch, measure, decide; never merge or deploy")
    a = ap.parse_args(argv)
    until = min(a.until, HARD_STOP)
    st = load_state()
    while True:
        if past(until):
            log(f"past {until}: stopping")
            break
        if (ROOT / "STOP").exists():
            log("STOP file found: stopping")
            break
        try:
            st = iteration(st, a.reps, a.dry_run)
        except Exception as e:  # noqa: BLE001 - log and go on with the next iteration
            log(f"iteration failed: {type(e).__name__}: {e}")
            if a.once:
                raise
            time.sleep(30)
        if a.once or a.dry_run:
            break
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
