# Nimbus coach · Team 02

A coach that makes Pablo, the Nimbus Telecom sales agent on HappyRobot, sell more without a human editing him. Each iteration it runs the buyer tests, reads the lost calls, asks Claude for one change, tries that change on its own branch, measures again and deploys it only if a fixed rule says it sold more. Claude Community × HappyRobot hackathon, Madrid, 28 Nov 2026.

## The loop

```
  measure deployed agent ──► Claude: diagnose lost training calls, propose ONE change
          ▲                                   │
          │                                   ▼
  log CHANGELOG + iterations/vN       new branch coach/vN-<slug>, push, commit
          ▲                                   │
          │                                   ▼
  accept: PR, approve, merge, verify ◄── decide (coach/config.json) ◄── measure candidate
  reject: leave the branch                                              (training + holdout)
```

## Run it

```bash
uv sync                                    # Python 3.12, httpx; sign in to the happyrobot MCP in Claude Code once; set ANTHROPIC_API_KEY
uv run python -m coach.loop --dry-run      # one iteration up to the decision, never merges or deploys
uv run python -m coach.loop --until 15:50  # unattended until the freeze
```

Also: `uv run pytest` (scorer and decision rule on real saved runs), `uv run python -m coach.measure --branch development-branch --reps 3 --label baseline` (measure only), `uv run python -m coach.hrctl verify` (is `development` running the head of `development-branch`?). `--reps N` sets runs per test; `COACH_MODEL` picks the diagnosis model (default `opus`); each iteration logs the Claude cost in `iterations/vN/claude_usage.json`; a `STOP` file in the repo root ends the loop after the current iteration.

## Layout

| Path | What it is |
|---|---|
| `agent/` | Pablo as he is live: `prompt.md`, `tools.json` (tool descriptions), `initial_message.txt` |
| `coach/hr.py` | HappyRobot MCP client (HTTP JSON-RPC, retry) |
| `coach/measure.py` | Runs tests × reps in parallel, waits for the Northstar grade, saves raw runs to `runs/` (not in git) |
| `coach/score.py` | The organizers' valuation of one run, summaries per test, per rep, per set |
| `coach/hrctl.py` | Branch, push, commit, PR, approve, merge, verify the deploy |
| `coach/loop.py` | The loop, the guard rails and the accept rule |
| `coach/config.json` | Reps and the accept-rule thresholds |
| `coach/split.json` | The 20 public buyers split into 14 training and 6 holdout |
| `coach/prompts/diagnose.md` | The brief Claude gets for each diagnosis |
| `iterations/vN/` | Per change: diagnosis, diff, before/after tables with HappyRobot run ids, decision |
| `tests/` | Unit tests on real saved runs (`tests/fixtures/`) |
| `CHANGELOG.md` | One entry per deployed or rolled-back change, written by the coach |
| `CLAUDE.md` | The coach's standing instructions |

## Why it is built this way

- Python does everything that must be exact (running tests, scoring in EUR, branches, merges); Claude does only the diagnosis, in one call per iteration with no tools. A wrong number cannot come from the model.
- A Northstar "passed" is not a sale: `score.py` counts EUR the way the organizers do, so the coach optimizes the real target.
- One run per test is noise: in the baseline the same agent made 6,378 / 6,894 / 4,997 EUR in three reps. Every measurement uses several reps and the summaries keep per-rep totals.
- Claude reads only the training buyers; the holdout buyers (6 public plus our own `H-*`) must not get worse. That is our proxy for the unseen buyers that carry 35 % of the score.
- One change per iteration, so each CHANGELOG entry says what helped and what did not; rejected ideas go back to Claude so it does not repeat them.
- Guard rails in code refuse any text aimed at the simulated buyer, euro amounts that are not catalog prices, and test codes.
- The repo files in `agent/` are the source of truth and are pushed whole; tool names and parameters are never touched.
