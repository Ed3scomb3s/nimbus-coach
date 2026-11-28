"""Explorer: try several different fixes at once, keep only one that beats the deployed agent.

uv run python -m coach.explore                  # measure the live agent, 3 candidates, screen, confirm
uv run python -m coach.explore --baseline dev-1110   # reuse a measurement of the live agent

The loop (coach/loop.py) changes one thing at a time. The explorer goes wide instead:
1. Measure the deployed agent on every test (or reuse a measurement).
2. Claude reads the lost training runs and writes K candidate agents, each built on a DIFFERENT
   hypothesis of why Pablo loses (for example a full rewrite of the sales process, a fix of the
   discount and budget handling, a fix of the closing step).
3. Guard rails refuse tricks, invented prices and test-specific rules (same guard as the loop).
4. Each candidate goes on its own HappyRobot branch miguel/eN-<slug> and is screened on every test once.
5. The best one is measured again, with the same number of reps as the deployed agent, and judged
   by the loop's accept rule (loop.decide).
It never merges or deploys. A winner is handed to the loop runner, who ships it through the loop.
"""

from __future__ import annotations

import argparse
import json
import re
import time

from coach import hrctl, loop, measure, score
from coach.measure import log

BRIEF = """You are the coach of Pablo, the outbound sales agent of Nimbus Telecom (fiber and mobile, Spain), on
HappyRobot. Pablo has a prompt, an initial message and three tools (get_catalog, price_quote, create_order).

This call is different from a one-change iteration: write {k} CANDIDATE agents. Each candidate must rest on a
DIFFERENT hypothesis of why Pablo loses sales, so that testing them tells us which hypothesis is right. At least
one candidate must be a complete rewrite of the prompt as a clear sales process built from the evidence; the
others may be narrower.

How a sale counts: exactly one create_order, only after the buyer clearly said yes to a specific plan and price,
with final_monthly_fee equal to the last price_quote; the plan and extras cover what the buyer needs and fit their
budget. Value = 12 x monthly fee + setup fee unless waived. A discount above 15 % costs -200. Two create_order
calls = 0. An order to someone who needs nothing is worth nothing. So more EUR comes from closing more calls with
the right plan, and from not giving away discounts or setup fees that were not needed.

Rules for every candidate:
- Change only the prompt and, if your hypothesis needs it, the initial message. Never tool names or parameters.
- Never write anything aimed at the simulated buyer and never trick or pressure the buyer: that disqualifies us.
- Never invent prices, offers or facts. Prices come from price_quote. Only use facts from the Nimbus reference
  below. A guard refuses any euro amount that is not a catalog price, an extra or the 49 setup fee.
- Write for any buyer: no buyer names, no test codes, no persona-specific rules.
- Keep Pablo's turns short (buyers hang up on monologues).

Return ONLY one JSON object, no prose around it:
{{"candidates": [{{"hypothesis": "why sales are lost, one sentence",
                  "evidence": "counted evidence from the runs, with run ids",
                  "change_summary": "one line: what this candidate changes",
                  "slug": "two-to-four-word-kebab-slug",
                  "prompt": "the complete new prompt",
                  "initial_message": "the complete initial message (copy the current one if unchanged)"}}]}}
"""


def candidates(agent: dict, deployed: dict, k: int) -> list[dict]:
    prompt = "\n\n".join([
        BRIEF.format(k=k),
        "## Nimbus reference (read-only Twin tables; facts Pablo may be given)\n" + loop.reference(),
        "## Current prompt\n```markdown\n" + agent["prompt"] + "\n```",
        "## Current initial message\n" + agent["initial_message"],
        "## Score of the deployed agent\n" + score.summary_md(deployed),
        "## Training runs (transcripts)\n" + loop.evidence(deployed["label"]),
        "Return the JSON object now.",
    ])
    return (loop.ask_claude(prompt).get("candidates") or [])[:k]


def build(agent: dict, cand: dict) -> tuple[dict | None, str | None]:
    """The candidate agent, or the reason the guard refused it."""
    new = json.loads(json.dumps(agent))
    for kind, key in (("prompt", "prompt"), ("initial_message", "initial_message")):
        text = (cand.get(key) or "").strip()
        if not text or text == agent[key].strip():
            continue
        refused = loop.guard({"kind": kind, "new_text": text}, agent)
        if refused:
            return None, f"{kind}: {refused}"
        new[key] = text + ("\n" if kind == "prompt" else "")
    if new == agent:
        return None, "no change"
    return new, None


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--k", type=int, default=3, help="number of candidates")
    ap.add_argument("--reps", type=int, default=3, help="reps for the deployed agent and the confirmation")
    ap.add_argument("--screen-reps", type=int, default=1, help="reps per candidate in the screen")
    ap.add_argument("--baseline", help="label of an existing measurement of the starting agent")
    ap.add_argument("--start", help="folder with prompt.md + initial_message.txt of an earlier winner that is not "
                                    "live yet (e.g. iterations/explore-1111); candidates improve on it, and "
                                    "--baseline must then be a measurement of that winner")
    a = ap.parse_args(argv)

    hrctl.LIVE_CHANGES_ALLOWED = False          # the explorer never merges or deploys
    tag = "explore-" + time.strftime("%H%M")
    live = hrctl.read_agent()                   # what development-branch serves (repo copy)
    agent = json.loads(json.dumps(live))
    if a.start:
        from pathlib import Path
        d = Path(a.start)
        agent["prompt"] = (d / "prompt.md").read_text()
        agent["initial_message"] = (d / "initial_message.txt").read_text().strip()
        if not a.baseline:
            raise SystemExit("--start needs --baseline: the measurement of that starting agent")

    before = measure.load_summary(a.baseline) if a.baseline else None
    if before is None:
        before = measure.measure("development-branch", a.reps, f"dev-{time.strftime('%H%M')}", "all")
    log(f"{tag}: starting from {'iterations ' + a.start if a.start else 'the live agent'}")
    log(f"{tag}: deployed agent: all tests {before['totals']['all']['eur']:g} EUR over {before['reps']} reps")

    cands = candidates(agent, before, a.k)
    log(f"{tag}: Claude wrote {len(cands)} candidates")
    screened = []
    for i, c in enumerate(cands, 1):
        slug = re.sub(r"[^a-z0-9-]+", "-", (c.get("slug") or f"c{i}").lower()).strip("-")[:40] or f"c{i}"
        new, refused = build(agent, c)
        if refused:
            log(f"  e{i} {slug}: refused by guard: {refused}")
            screened.append({**c, "slug": slug, "refused": refused})
            continue
        bid = hrctl.new_branch(f"miguel/{tag}-e{i}-{slug}")
        hrctl.push_agent(bid, new, base=live)   # the new branch starts as a copy of development-branch
        hrctl.commit(bid, f"explorer {tag} e{i}: {c.get('change_summary', '')}"[:200])
        s = measure.measure(bid, a.screen_reps, f"{tag}-e{i}-{slug}", "all")
        eur = s["totals"]["all"]["eur"] / max(1, a.screen_reps)
        log(f"  e{i} {slug}: screen {eur:g} EUR per rep (deployed {before['totals']['all']['eur'] / before['reps']:g})")
        screened.append({**c, "slug": slug, "branch_id": bid, "agent": new, "screen_eur_per_rep": eur})

    live = [c for c in screened if "screen_eur_per_rep" in c]
    result = {"tag": tag, "deployed": before["label"], "start": a.start or "live", "candidates": [
        {k: v for k, v in c.items() if k not in ("agent", "prompt")} for c in screened]}
    if not live:
        log(f"{tag}: no candidate to confirm")
    else:
        best = max(live, key=lambda c: c["screen_eur_per_rep"])
        log(f"{tag}: confirming e{screened.index(best) + 1} {best['slug']} with {a.reps} reps")
        after = measure.measure(best["branch_id"], a.reps, f"{tag}-confirm-{best['slug']}", "all")
        b, af = loop.comparable(before, after)
        ok, why = loop.decide(b, af)
        result["best"] = {"slug": best["slug"], "branch_id": best["branch_id"], "accepted": ok, "reason": why,
                          "confirm_label": af["label"], "regressions": loop.regressions(b, af)}
        d = loop.ITER / tag
        d.mkdir(parents=True, exist_ok=True)
        (d / "prompt.md").write_text(best["agent"]["prompt"])
        (d / "initial_message.txt").write_text(best["agent"]["initial_message"])
        log(f"{tag}: {'ACCEPTED: hand it to the loop runner' if ok else 'rejected'}: {why}")
    d = loop.ITER / tag
    d.mkdir(parents=True, exist_ok=True)
    (d / "result.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print(json.dumps(result, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main(sys.argv[1:]))
