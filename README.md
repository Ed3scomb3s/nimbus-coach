# Nimbus coach · Team 02

Our entry for the Claude Community × HappyRobot hackathon (Madrid, 28 Nov 2026).

A coach built with Claude that improves the Nimbus Telecom sales agent (Pablo) on its own: it runs the adversarial tests, reads the lost calls, finds out why they were lost, changes the agent's prompt, initial message or a tool description on a branch, measures again, and merges and deploys only what really sells more. Every step is logged in `CHANGELOG.md`.

## Design in 10 lines

1. Python does everything that must be exact; Claude only thinks.
2. `coach/hr.py` talks to the HappyRobot MCP over HTTP (JSON-RPC, bearer token, retry with backoff).
3. `coach/measure.py` runs every test × N reps in parallel (20 at once), waits until each run is finished and graded by the Northstar, saves the raw run in `runs/<label>/`.
4. `coach/score.py` values each run with the organizers' rule (one `create_order`, Northstar passed, fee = last `price_quote` = catalog, needs covered, within budget; 12 × monthly + setup; −200 above 15 % off; trap buyers count 0).
5. `coach/loop.py` sends Claude (`claude -p`, Opus) the current agent, the Nimbus facts from the Twin tables, the score table and the transcripts of the lost **training** runs; Claude returns one change as strict JSON with counted evidence.
6. Guard rails in code refuse tricks aimed at the simulated buyer, invented prices and test-specific rules.
7. The candidate goes on its own HappyRobot branch `coach/vN-<slug>`, is measured on training **and** holdout buyers (the public split in `coach/split.json` plus our own `H-*` buyers).
8. The accept rule lives in one function (`loop.decide`) with its thresholds in `coach/config.json`.
9. Accepted: PR, approve, merge (development auto-deploys), verify the live commit is the branch head. Rejected: the branch stays, nothing live changes.
10. Each iteration appends a CHANGELOG entry, saves `iterations/vN/` (diagnosis, diff, both tables) and pushes a git commit; rejected ideas are fed back to Claude.

The agent itself lives in `agent/` (`prompt.md`, `tools.json`, `initial_message.txt`): the repo is the source of truth for what is deployed.

## How to run it

```bash
uv sync
# sign in to the HappyRobot MCP once in Claude Code (/mcp -> happyrobot), or export HR_MCP_TOKEN
uv run python -m coach.hr get_connection_info              # check the org
uv run python -m coach.measure --branch development-branch --reps 3 --label baseline
uv run python -m coach.loop --dry-run                      # one iteration, never merges or deploys
uv run python -m coach.loop --once                         # one full iteration
uv run python -m coach.loop --until 15:50                  # unattended until the freeze
uv run pytest
```

Options: `--reps N` (runs per test), `COACH_MODEL` (default `opus`). A `STOP` file in the repo root ends the loop after the current iteration; the loop never starts an iteration after 15:50 and never deploys after 15:52.
