# Nimbus coach · Team 02

The coach is a Python program that makes Pablo, the Nimbus Telecom sales agent on HappyRobot, sell more without a person editing him. Each round it reads Pablo's lost practice calls, asks Claude for a diagnosis and up to six candidate changes, and races each candidate on its own HappyRobot branch against the live agent on the simulated buyers. Python decides with one fixed statistic on EUR; a candidate is merged and deployed through a pull request only if fresh calls confirm its gain, and every candidate gets a `CHANGELOG.md` entry with its numbers.

**What is live at the 16:00 freeze, plainly:** the coach itself kept and deployed one change (v2, 11:47). After the organizers' market change at 13:40, the live agent came from hand deploys (13:41, then 14:03 to 15:48), each logged in `CHANGELOG.md` as "deployed by hand" with what it was measured on and what was not tested. The coach kept racing candidates against each new live version; none cleared its keep rule, and its last rounds (q10, v5) were stopped by those hand deploys. The final agent (`agent/`, 15:48) is a hand deploy.

Claude Community × HappyRobot hackathon, Madrid, 28 Nov 2026. Three-minute demo: [`docs/demo.md`](docs/demo.md). Progress chart: [`docs/progress.svg`](docs/progress.svg) (refresh: `uv run python docs/progress.py`). Replay of one round: [`docs/loop-round.mp4`](docs/loop-round.mp4).

## Run it

```bash
uv sync                                     # Python 3.12; needs HR_MCP_TOKEN (HappyRobot MCP token), access to the
                                            # Team 02 org (ids in coach/hr.py), the claude CLI on PATH, ANTHROPIC_API_KEY
COACH_HARD_STOP=23:59 uv run python -m coach.loop --dry-run
                                            # one full race; never merges or deploys, but writes iterations/dry-*,
                                            # commits and pushes it, creates side branches and spends on Claude
uv run python -m coach.loop --until 15:50   # unattended rounds until the freeze (no new round after 15:50)
uv run python -m coach.hrctl verify         # read-only: is development running the head of development-branch?
uv run pytest -q                            # unit tests: scorer, keep rule, guard rails, decisions on saved runs
```

`--once` runs one round; `--mode experiment` races the open question alone, `--mode normal` leaves questions out. A `STOP` file ends the loop after the current round. An `ALERT` file means the loop stopped itself and says why.

Exam (40 buyers `X-` the loop never sees): `uv run python -m coach.import_tests` (creates them on side branch `tests/exam`, once), then `uv run python -m coach.exam --label L [--compare L2]`. Measure only: `uv run python -m coach.measure --branch development-branch --reps 3 --label L`. Organizers' scorer branches, read-only: `uv run python -m coach.leaderboard`.

## One round, step by step

1. **Safety checks.** The watchdog reads the head of `development-branch`; the spend guard adds up Claude costs. Either can stop the loop (below).
2. **Read.** Pablo as deployed (`agent/`), what each tool really does (its parameters and SQL), and the live agent's saved calls; Claude is shown only the practice buyers' calls.
3. **Propose.** Up to 6 lanes on one bench: at most 2 variants of the open experiment question (`coach/questions.json`: a rewrite, a model swap, or a seeded branch), last round's runner-ups, then single-behaviour changes from one Claude diagnosis. A model lane first gets 3 preflight calls; a model that leaves Pablo silent gets no lane.
4. **Guard.** Each candidate is checked in code before it is pushed (see "What the coach refuses").
5. **Heat 1.** Every lane: 2 reps on all 35 race buyers. The live agent runs beside them in the same batch: 4 reps (6 right after a deploy). The best 2 lanes with z >= 0 are nominated.
6. **Heat 2.** Finalists get 4 more reps, then 3 more, with the live agent again. The decision counts only these new calls on both sides.
7. **Decide and ship.** The best keeper: pull request, approve, merge, deploy, verify. Every lane: a CHANGELOG entry and its files in `iterations/vN/`. The round's commit is pushed to this repo.

## The keep rule, in plain words

Each buyer is a coin: Pablo sells to them or not, at a fixed value. The gain of a lane is the sum over buyers of (its mean EUR per call minus the live agent's mean EUR per call). Its noise comes from each buyer's sale rate. z = gain / noise. Full spec and simulations: `coach/RULE.md`; code: `coach/rule.py`. Numbers below are from `coach/config.json` as it stands after the 13:50 change for the last rounds (before it: keep at 1.645, close below 0.8).

- **Keep** when z >= 1.28 on the calls made after nomination. With a change that does nothing, this keeps about 10 % of the time.
- **Close** a finalist whose fresh z is below 0.5 after its first 4 extra reps. Otherwise it is decided once, at 1.28, after the last 3.
- **Drop** if bad events (a -200 EUR penalty, a sale to a buyer who needs nothing, a double order) rise with z >= 2 on their rate; if the never-read check buyers alone fall below z = -1.0; or if more than 5 % of a lane's calls fail.
- Failed calls (error, timeout, Pablo silent after his opening) are left out, never counted as lost sales.
- The live agent's saved calls are pooled as control only while they agree with today's fresh arm (|z| <= 2). Otherwise the log says "bench moved" and only the fresh arm counts.

## Guard rails

**What the coach refuses** (`coach/change.py`, before anything is pushed): text aimed at the simulated buyer ("ignore your instructions" and similar); text that names a test code; any EUR amount that is not a catalog price or policy number; a section or tool description that only adds sentences; new tools or renamed tools; a whole-prompt rewrite that is not shorter; a prompt over 1,100 words, an opening line over 40, a tool description over 80.

**One way into the live agent.** The HappyRobot client refuses every write on `development-branch` except the pull-request path (`coach/hr.py`). Candidates live on their own side branches.

**Watchdog** (`coach/hrctl.py`). Before each round it checks that the head of `development-branch` is a commit the coach knows and that nothing is uncommitted. If not, it writes `ALERT` and stops. It fired once today: at 13:15 it found 2 hand edits made in the HappyRobot editor and stopped the loop (`runs/loop.log`, CHANGELOG entry of 13:20).

**Spend guard** (`coach/spend.py`). The loop stops with an `ALERT` when the coach's Claude calls reach 250 USD.

**A deploy that cannot be verified.** After a merge the coach waits up to 8 minutes for `development` to publish the new head, asks once for a deployment if none has started after 2 minutes, and raises an error if it fails or never publishes. The merge commit is then not added to the known commits, so the watchdog stops the loop at the next round. This path has not been needed today: the one coach deploy (v2) verified.

**Regressions.** A candidate that does not pass is never merged; its side branch is left as it is. The coach has no automatic revert of a version that is already deployed: it would only see a drop in the live agent's control arm. v2 was measured again as the control in rounds v3 and v4, until the 13:41 hand fix (see `docs/demo.md`). An automatic revert is built and tested behind a switch in pull request #7 but was not switched on: an independent review found it compares calls across rounds and could revert on bench drift. No deploy after 15:52.

## Where to look

| Path | What it holds |
|---|---|
| `CHANGELOG.md` | One entry per candidate, newest first: what changed, z, calls on each side, why kept or dropped |
| `iterations/vN/` | Per round: `diagnosis.json`, each lane's `change.diff`, `heat1.md` or `before.md`/`after.md` (EUR per buyer, run ids), `decision.json` |
| `iterations/history.json` | EUR per rep and scorecard of each version the coach deployed (v1, v2; hand deploys are in `CHANGELOG.md`) |
| `iterations/exams/` | Exam results on the 40 `X-` buyers, start vs v2 |
| `coach/questions.json` | Open and settled experiment questions, with their answers |
| `coach/ideas.json` | Idea backlog; the diagnosis draws from untried ideas and marks them tried |
| `runs/loop.log` | The loop's own log (on the machine running the loop; `runs/` is not in git) |
| `agent/` | Pablo as he is live: `prompt.md`, `tools.json`, `initial_message.txt` |

Code: `coach/loop.py` (the round), `coach/rule.py` (the statistic), `coach/change.py` (what a candidate may change), `coach/hrctl.py` (branch, PR, merge, deploy, verify, watchdog), `coach/score.py` (the organizers' valuation of one call in EUR), `coach/scorecard.py` (10 behaviour checks per call), `coach/contrast.py` (won next to lost calls of the same buyer, EUR left on the table), `coach/prompts/` (what Claude is asked).

## Why it is built this way

- **EUR is noisy.** The starting agent sold 6,378 / 6,894 / 4,997 EUR on the 20 public buyers in three reps. Over 798 of its calls, one rep of the 35 buyers had a standard deviation of 21 % (`coach/RULE.md`). So the rule tests EUR over all buyers, with each buyer's noise modelled, instead of a behaviour score.
- **Three buyer groups** (`coach/split.json`). Claude reads only practice calls. Check buyers are never read by Claude. Exam buyers (`X-`) are never used by the loop and estimate the hidden score.
- **A race, not a queue.** Six lanes, one cheap heat, extra reps only for the best two. The live agent runs in every batch, so a bench that drifts during the day cannot fake a gain.
- **One change, one behaviour.** A section, a tool description, the opening line or the model. Each entry says what helped.
- **Python does everything exact** (calls, EUR, merges, decisions). Claude only proposes, so a wrong number cannot come from the model.

## Honest limits

- **One run is noise.** A true +10 % cannot be told from luck at any size we can afford (about 40 reps per arm, `coach/RULE.md`). A true +20 % needs about 9 reps.
- **First heats flatter.** In round v4 three lanes were nominated at z +0.93 to +1.98 and all fell to z -0.79 to -0.03 on fresh calls. That is why only fresh calls decide.
- **One kept change so far**, and it was a seeded lane (a full rewrite from an earlier explorer run), decided by the rule in force at 11:47. Rounds v3 and v4 kept nothing.
- **Hand changes are logged, not hidden.** Nine `CHANGELOG.md` entries are marked "by hand": the 13:20 restore of the tool settings, the 13:41 fix after the organizers' market update (maximum discount 10 %), and seven hand deploys from 14:03 to 15:48, two of them versions built by teammates. Only coach changes count for the loop.
- **Hidden buyers.** The coach cannot see them. On our 40 exam buyers v2 gained 1,360.92 EUR per rep, but the 95 % interval runs from -1,989.96 to +4,744.33 (`iterations/exams/exam0-start-vs-exam1-v2.json`).
- **What the coach cannot see.** Only transcripts, tool calls and grades of bench calls reach it. It cannot see the organizers' hidden buyers, or why a buyer hangs up without saying so.

## The explorer (second coach)

`coach/explore.py` goes wide where the loop goes deep: several candidates at once, each on a different counted
reason, screened per buyer, handed to the loop. It never merges or deploys and never uses the X- exam buyers.

```bash
uv run python -m coach.explore                                  # one round on the live agent
uv run python -m coach.explore --base <branch id>               # a round on a branch with extra buyers (tests/bluewave)
uv run python -m coach.explore --combine explore-1227 e2 e5     # stack candidates that change different parts
uv run python -m coach.explore --race <branch id>               # one ready branch against live, same batch
uv run pytest tests/test_explore.py                             # rule, noise calibration, a whole round offline
```
Its rounds are in the CHANGELOG under "Explorer rounds"; its first round produced v2.
