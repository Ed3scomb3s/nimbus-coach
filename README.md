# Nimbus coach · Team 02

A coach that makes Pablo, the Nimbus Telecom sales agent on HappyRobot, sell more without a human editing him. Each round Claude proposes several changes, each one races on its own HappyRobot branch against the live agent, a fixed rule in code decides, and the best change that passes is merged through a pull request. Claude Community × HappyRobot hackathon, Madrid, 28 Nov 2026.

## A round

```
 watchdog + spend guard ──► read Pablo, the tools' real code, the practice calls
                                      │
            normal round: Claude proposes up to 6 single-behaviour changes
            experiment round: one full agent per variant of an open question (Claude-written, a model swap, or a seeded branch)
                                      │
 heat 1: each candidate, practice buyers twice ──► out if its target did not move or another check fell 25 points; best 3 go on
                                      │
 heat 2: survivors, practice + check buyers, 3 reps (6, 9 where the decision is unclear); a check that falls blocks the keep
                                      │
 decide (coach/config.json) ──► best keeper: PR, approve, merge, deploy, verify · every candidate: CHANGELOG
```

## Run it

```bash
uv sync                                    # Python 3.12; sign in to the happyrobot MCP in Claude Code once; set ANTHROPIC_API_KEY
uv run python -m coach.loop --dry-run      # one full round, never merges or deploys
uv run python -m coach.loop --until 15:50  # unattended until the freeze
```

Exam (buyers the loop never sees): `uv run python -m coach.import_tests` (creates the `X-` buyers on side branch `tests/exam`, once), `uv run python -m coach.exam --label L [--compare L2]` (runs them 3 times, saves `iterations/exams/L.json`), `uv run python -m coach.leaderboard` (reads the organizers' scorer branches into `iterations/leaderboard.json`, read-only).

Also: `uv run pytest` (scorer, scorecard, guard rails and decisions on real saved runs); `--mode experiment|normal` forces the round type; `uv run python -m coach.measure --branch development-branch --reps 3 --label L` (measure only); `uv run python -m coach.hrctl verify` (is `development` running the head of `development-branch`?); `uv run python -m coach.probe 40 60 100` (how many runs at once). A `STOP` file ends the loop after the current round; an `ALERT` file means the loop stopped itself and says why.

## Layout

| Path | What it is |
|---|---|
| `agent/` | Pablo as he is live: `prompt.md`, `tools.json` (tool descriptions), `initial_message.txt` |
| `coach/loop.py` | The round: propose, heats, decisions, merge, CHANGELOG |
| `coach/change.py` | What one candidate may change, guard rails, sanity ceilings |
| `coach/scorecard.py` | 10 behaviour checks per call: exact ones in code, the rest by a Haiku judge |
| `coach/score.py` | The organizers' valuation of one run in EUR, summaries per buyer group |
| `coach/measure.py` | Runs tests × reps in parallel on a branch, waits for the grade, saves runs to `runs/` (not in git) |
| `coach/hrctl.py` | Branch, push, commit, PR, merge, deploy, verify, watchdog, the tools' real code |
| `coach/hr.py` | HappyRobot MCP client; refuses any write on `development-branch` outside a pull request |
| `coach/spend.py` | Adds up Claude costs, stops the loop at `budget_usd` |
| `coach/config.json` | Every threshold, ceiling, target, model and the batch size |
| `coach/questions.json` | Open and settled experiment questions (q7 models first), seeded branches, their numbers |
| `coach/ideas.json` | Research backlog; the diagnosis draws on the untried `pablo` ideas and marks them tried |
| `coach/exam.py`, `coach/import_tests.py`, `coach/leaderboard.py` | Exam buyers and the organizers' scorer branches (see Run it) |
| `coach/split.json` | Buyer groups: practice, check (exam = every `X-` test) |
| `coach/prompts/` | The briefs Claude gets: `diagnose.md` (normal round), `variant.md` (experiment round) |
| `iterations/` | Per round: diagnosis, each candidate's diff, before/after tables with run ids, decision; `history.json` per accepted version; `batch_probe.json` |
| `tests/` | Unit tests on real saved runs (`tests/fixtures/`) |

## Why it is built this way

- EUR is what counts but is noisy: the same agent sold 6,378 / 6,894 / 4,997 EUR in three reps. So every call also gets a behaviour scorecard (asked needs first? at most 3 sentences? price from the quote tool? asked for the decision? one clean order?). It barely moves by luck, and it is what any buyer rewards.
- Three buyer groups: Claude reads only practice calls; check buyers (6 public plus our own `H-`) decide; exam buyers (`X-`) are never used by the loop and estimate the hidden score.
- A race, not a queue: several candidates per round on the real test bench, the bad ones cut after one cheap heat, reps added only where the decision is still unclear. Runs go out 100 at once (measured in `iterations/batch_probe.json`).
- One change = one behaviour (a prompt section, a tool description, the opening line): each CHANGELOG entry says what helped. Patches that only add sentences are refused; in rehearsal both added-text changes sold less.
- Sizes are not dogma: code keeps only sanity ceilings; the sizes and choices Claude aims for are `targets`, set by experiment rounds that race full rewrites (150 / 300 / 600 words, rules in the prompt or in the tool) and record the answer.
- Runner-ups are not thrown away: a candidate that passed but was not merged races first next round on the new agent. A model race runs a control arm of the live agent in the same batch; calls that error or time out are left out, never counted as lost sales.
- Claude reads what each tool really does (its parameters and SQL), not only its description, so it can find traps itself.
- Python does everything exact (running tests, EUR, merges, decisions); Claude only proposes. A wrong number cannot come from the model.
- Pull requests are the only way into `development-branch`: the client refuses other writes to it, and a watchdog stops the loop if its head is not a commit the coach knows.
