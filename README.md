# Nimbus coach · Team 02

A coach that makes Pablo, the Nimbus Telecom sales agent on HappyRobot, sell more without a human editing him. Each round Claude proposes several changes, each one races on its own HappyRobot branch against the live agent, a fixed rule in code decides, and the best change that passes is merged through a pull request. Claude Community × HappyRobot hackathon, Madrid, 28 Nov 2026.

## A round

```
 watchdog + spend guard ──► read Pablo, the tools' real code, the practice calls
                                      │
   one bench of up to 6 lanes: the open question's variants (Claude-written, a model swap, or a seeded branch),
   last round's runner-ups, then single-behaviour changes from one diagnosis to fill the rest;
   a model lane first gets 3 preflight calls on its side branch, and a model Pablo cannot play gets no lane
                                      │
 heat 1: every lane 2 reps on all 35 buyers, the live agent 4 reps (6 after a deploy) in the same batch
         z = gain in EUR per rep summed over buyers / its noise (coach/RULE.md); best 2 with z >= 0 go on
                                      │
 heat 2: +4 reps, then +3 for finalists and the live agent; the keep counts only these new calls on both sides:
         keep at z >= 1.645, closed below 0.8; more bad events (penalty, needless sale, double order) drop only at z >= 2 on their rate
                                      │
 decide (coach/config.json, coach/rule.py) ──► best keeper: PR, approve, merge, deploy, verify · every lane: CHANGELOG with z and calls on each side
```

## Run it

```bash
uv sync                                    # Python 3.12; sign in to the happyrobot MCP in Claude Code once; set ANTHROPIC_API_KEY
uv run python -m coach.loop --dry-run      # one full round, never merges or deploys
uv run python -m coach.loop --until 15:50  # unattended until the freeze
```

Exam (buyers the loop never sees): `uv run python -m coach.import_tests` (creates the `X-` buyers on side branch `tests/exam`, once), `uv run python -m coach.exam --label L [--compare L2]` (runs them 3 times, saves `iterations/exams/L.json`; with `--compare`: the EUR gain by buyer family, without the best buyer, and a seeded bootstrap interval, saved as `L2-vs-L.json`), `uv run python -m coach.leaderboard` (reads the organizers' scorer branches into `iterations/leaderboard.json`, read-only).

Also: `uv run pytest` (scorer, scorecard, guard rails and decisions on real saved runs); `--mode experiment` races the open question alone, `--mode normal` leaves questions out; `uv run python -m coach.measure --branch development-branch --reps 3 --label L` (measure only); `uv run python -m coach.hrctl verify` (is `development` running the head of `development-branch`?); `uv run python -m coach.probe 40 60 100` (how many runs at once). A `STOP` file ends the loop after the current round; an `ALERT` file means the loop stopped itself and says why.

## Layout

| Path | What it is |
|---|---|
| `agent/` | Pablo as he is live: `prompt.md`, `tools.json` (tool descriptions), `initial_message.txt` |
| `coach/loop.py` | The round: fill the bench, heats, merge, CHANGELOG |
| `coach/rule.py` | The keep-or-drop statistic (coach/RULE.md): z on EUR over all buyers against the live agent |
| `coach/change.py` | What one candidate may change, guard rails, sanity ceilings |
| `coach/scorecard.py` | 10 behaviour checks per call: exact ones in code, the rest by a Haiku judge |
| `coach/score.py` | The organizers' valuation of one run in EUR, summaries per buyer group |
| `coach/measure.py` | Runs tests × reps in parallel on a branch, waits for the grade, saves runs to `runs/` (not in git) |
| `coach/hrctl.py` | Branch, push, commit, PR, merge, deploy, verify, watchdog, the tools' real code |
| `coach/hr.py` | HappyRobot MCP client; refuses any write on `development-branch` outside a pull request |
| `coach/spend.py` | Adds up Claude costs, stops the loop at `budget_usd` |
| `coach/config.json` | Every threshold, ceiling, target, model and the batch size |
| `coach/questions.json` | Open and settled experiment questions (q7 models first), seeded branches, their numbers |
| `coach/contrast.py` | What the diagnosis also gets from the live agent's practice calls: EUR left on the table per buyer against what the stated budget allows, the platform auditor's correction and reason for orders that did not count, and won next to lost calls of the same buyer at the same offer |
| `coach/ideas.json` | Research backlog; the diagnosis draws on the untried `pablo` ideas and marks them tried |
| `coach/exam.py`, `coach/import_tests.py`, `coach/leaderboard.py` | Exam buyers and the organizers' scorer branches (see Run it) |
| `coach/split.json` | Buyer groups: practice, check (exam = every `X-` test) |
| `coach/prompts/` | The briefs Claude gets: `diagnose.md` (normal round), `variant.md` (experiment round) |
| `iterations/` | Per round: diagnosis, each candidate's diff, before/after tables with run ids, decision; `history.json` per accepted version; `batch_probe.json` |
| `tests/` | Unit tests on real saved runs (`tests/fixtures/`) |

## Why it is built this way

- EUR is what counts but is noisy: the same agent sold 6,378 / 6,894 / 4,997 EUR in three reps. So the keep rule is one statistic on EUR over all 35 buyers, with each buyer's noise modelled as a coin (sale or not) and penalties inside; in simulation on 798 real calls it keeps about 5 % of changes that do nothing and keeps a real +40 % gain at 9 reps. The behaviour scorecard (asked needs first? price from the quote tool? one clean order?) feeds the diagnosis and the CHANGELOG and blocks nothing.
- The live agent runs beside the lanes in every batch (the control arm); its saved arms since its deploy are pooled only while they agree with the fresh one (|z| <= 2), so a bench that drifts during the day cannot fake a gain.
- Three buyer groups: Claude reads only practice calls; check buyers (public plus our own `H-`) are never read by Claude; exam buyers (`X-`) are never used by the loop and estimate the hidden score.
- A race, not a queue: up to 6 lanes per round on the real test bench, cut after one cheap heat, reps added only to the best two. Runs go out 300 at once (measured in `iterations/batch_probe.json`).
- One change = one behaviour (a prompt section, a tool description, the opening line): each CHANGELOG entry says what helped. Patches that only add sentences are refused; in rehearsal both added-text changes sold less.
- Sizes are not dogma: code keeps only sanity ceilings; the sizes and choices Claude aims for are `targets`, set by experiment rounds that race full rewrites (150 / 300 / 600 words, rules in the prompt or in the tool) and record the answer.
- Runner-ups are not thrown away: a candidate that passed but was not merged races first next round on the new agent. Calls that error, time out or where Pablo never speaks after his opening are left out, never counted as lost sales; a lane with more than 5 % of them is dropped. A round that dies leaves nothing that counts: its branch names are not reused and its saved calls move to `runs/.stale/`.
- Claude reads what each tool really does (its parameters and SQL), not only its description, so it can find traps itself.
- Python does everything exact (running tests, EUR, merges, decisions); Claude only proposes. A wrong number cannot come from the model.
- Pull requests are the only way into `development-branch`: the client refuses other writes to it, and a watchdog stops the loop if its head is not a commit the coach knows.
