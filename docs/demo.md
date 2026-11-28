# Demo script · three minutes

> Note for readers after 16:00: this script was written around v2, the one change the coach kept and deployed (11:47). Since 14:03 the live agent comes from hand deploys logged in `CHANGELOG.md` (final: 15:48); it was not measured on the race bench.

The organizers ask for three things: the loop working, a live call with Pablo, and what the coach learned. One minute each. Numbers are from `CHANGELOG.md`, `iterations/` and `runs/loop.log`; the table at the end is rewritten by `uv run python docs/progress.py`.

## 1. The loop working (0:00 to 1:00)

Show `docs/loop-round.mp4` (the loop's own log of round v4, replayed at 20 times speed), or `runs/loop.log` scrolled to round v4. The video pins the key lines at the top while every call result scrolls below; it was made from the log with `uv run --with pillow python docs/replay.py --log runs/loop.log --round v4 --speed 20` (needs ffmpeg; any later complete round works too). Point at these lines, in this order.

| Log line (shortened) | What to say |
|---|---|
| `12:19:22 v4: deployed seed-miguel-full-sales-process: race: 55/105 sales, 11505 EUR per rep ... experiment q8: Which other GPT model should play Pablo` | A round starts on its own. It knows which agent is live and which open question it is testing. |
| `12:22:25 v4: ... diagnosis: About 3,400 of the 5,000 EUR left per rep is lost when a buyer asks for something Pablo cannot confirm ...` | Claude read the lost practice calls and named where the money goes. |
| `12:22:31 branch coach/v4c-fact-then-ask-decision = ...` then `pushed ... ['prompt']`, `committed ...` | Each of the 6 candidates gets its own HappyRobot branch. The live agent is never touched here. |
| `12:23:43 v4a preflight: 3 of 3 calls answered` | A model swap first proves it can play Pablo at all. |
| `12:24:09 measure v4-control: 35 tests x 4 reps on 01a21e99-f916-...` (that id is `development-branch`) | The live agent runs in the same batch as the candidates: a fair race. |
| `12:35:00 bench moved: fresh control vs saved z -2.32; fresh arm only` | The bench sold less than earlier today. The coach noticed and compared only against today's calls. |
| `12:35:00 v4c heat 1: z +1.98 (gain +2446 EUR per rep, SE 1233; 70 calls vs 140 control calls ...)` | Heat 1: 2 reps per lane. The best two go on. |
| `12:54:55 v4c at 6 reps: nominated at z +1.98 ... fresh: z -0.39 (gain -391 EUR per rep ...)` | On fresh calls the leader's gain was gone. Closed, not merged. |
| `## v4c · 12:54 · dropped: ...` (the CHANGELOG entries printed by the loop) | Every candidate gets a CHANGELOG entry with its z and calls on each side. |
| `13:15:36 WATCHDOG: 13:15 coach stopped: development-branch has 2 uncommitted change(s): someone edits it by hand` | A guard rail working: someone edited the live branch by hand, and the coach refused to build on it. |

Then show `docs/progress.svg`: one mark per round, the blue mark is the one kept change.

## 2. A live call with Pablo (1:00 to 2:00)

Call Pablo on the `development` deployment. Say these three things. Each one shows a behaviour that changed in v2, the one change the coach merged (`CHANGELOG.md`, v2 · 11:47).

| Say | Starting agent (v1) | v2, the coach's kept change | Measured |
|---|---|---|---|
| Nothing: let him open. | Opening line: "We're a young operator with 100% fiber and installation in 48 hours. I'm calling because you left your number...". The prompt told him to present the best plan straight away, without questions. | Opening line ends with a question: "What do you need at home: fiber, mobile lines, or both?" He asks about needs before he offers a plan. | Needs asked first: 4 % -> 100 % of calls |
| "Is there a commitment? Any other fees?" | No Nimbus terms in his prompt. Of 21 lost practice calls, 9 ended on commitment, fee or price-guarantee questions. | Answers from the facts in Step 3: no commitment on base plans; 12 months only with a discount; no other fees; the setup fee is only on the 1 Gb plans and can be waived. | Terms stated as fact: 68 % -> 90 % |
| "That's too expensive." | "Do whatever it takes": a 10 % discount was his first answer to price pushback in three practice calls. | Asks what you pay today or your budget, looks for a cheaper plan that covers your needs, then the setup fee, and only then 5 %, then 10 %, with the 12-month commitment said out loud. Since the 13:41 hand fix he never goes above 10 %. | Discount handled by the rule: 65 % -> 87 % |

If there is time, say "Just to confirm, is that the final price?" after his quote. The starting agent placed an order on questions like this in 3 practice calls, and those orders failed the platform's grade. Now he answers and asks again for a clear yes. Clean order: 87 % -> 97 %.

## 3. What the coach learned (2:00 to 3:00)

**Three lessons.**

1. **A sales process beats a pitch.** The five-step prompt (needs, one plan, facts, price ladder, clear yes) took the live agent from 8,973.6 to 11,504.7 EUR per rep on the 35 race buyers, at +2.6 standard errors. Measured again at 12:11 over 10 reps, beside other candidates: 12,192.5. On our 40 exam buyers, which the loop never sees, it went from 3,629.01 to 5,031.87 EUR per rep.
2. **A different model does not sell more.** Two questions, 7 models raced against the live one. The best, claude-opus-5-5, was at z +0.28 over 210 calls against 350; gpt-5.6-terra was at z -0.03 on fresh calls. claude-haiku-5-5 lost money (z -2.02). Two models failed most of their calls (70 of 70, 56 of 70); the coach counted those as failures, not lost sales.
3. **Always race against the live agent in the same batch.** The 10:43 measurement of the starting agent was 1.7 standard deviations above five later batches of the same agent (`coach/RULE.md`). At 12:35 the live agent's fresh calls disagreed with its saved calls (z -2.32), so the coach compared against fresh calls only.

**Two honest failures.**

1. **First heats flatter.** In round v4, three lanes were nominated after heat 1 at z +1.98, +1.22 and +0.93. On fresh calls they fell to z -0.39, -0.03 and -0.79. Nothing was merged. The keep counts only calls made after nomination, and that caught all three.
2. **A hand edit stopped the loop.** At 13:15 the watchdog found 2 uncommitted edits on `development-branch`, made in the HappyRobot editor: they made `plan_id` and `discount_pct` optional on `create_order`. The coach stopped and wrote an `ALERT`. The team restored the tools by hand at 13:20 and logged it in the CHANGELOG. The round that was running was stopped after its first heat and is not recorded; its lanes race again later.

Honest limits: one kept change so far, and it came from a seeded lane. The exam gain has a 95 % interval from -1,989.96 to +4,744.33 EUR per rep, so it is not proven on unseen buyers.

## The numbers

Refresh: `uv run python docs/progress.py` (also redraws `docs/progress.svg`). "Now" is the lowest full measurement of the agent deployed now, the conservative choice. The starting agent's 10:43 batch was a lucky one: over 798 of its calls it averaged 7,424 EUR per rep on the 35 race buyers and 5,230 on the 20 public ones (`coach/RULE.md`). The table keeps the higher 10:43 numbers, so the gain it shows is the smaller one. At 13:40 the organizers changed the market (Fiber 600 + 2 lines from 55 to 49 EUR, maximum discount from 15 % to 10 %), and the team set the maximum discount in Pablo's prompt to 10 % by hand at 13:41 (`CHANGELOG.md`). Measurements after 13:40 are on the new market and do not compare directly with the ones before.

<!-- numbers:start (docs/progress.py writes this block) -->
Every measurement of the live agent in the repo (a rep = every buyer called once):

| Live agent measured | Time | Reps | Race buyers | EUR per rep, race | Public buyers | EUR per rep, public | Source |
|---|---|---|---|---|---|---|---|
| starting agent | 10:43 | 3 | 35 of 35 | 8,973.6 | 20 of 20 | 6,089.87 | `iterations/v2/v2a/before.md` |
| v2 kept | 11:47 | 3 | 35 of 35 | 11,504.7 | 20 of 20 | 7,420 | `iterations/v2/v2a/after.md` |
| v3: 5 tried, 0 kept | 12:11 | 10 | 35 of 35 | 12,192.5 | 20 of 20 | 6,916.18 | `iterations/v3/v3b/before.md` |
| v4: 6 tried, 0 kept | 12:54 | 8 | 33 of 35 | 11,331.8 | 18 of 20 | 6,428.65 | `iterations/v4/v4a/before.md` |

| | Starting agent | v2 (the coach's kept change): lowest full measurement |
|---|---|---|
| EUR per rep, 35 race buyers | 8,973.6 (10:43, 3 reps) | 11,504.7 (v2 kept, 11:47, 3 reps, range 11,504.7 to 12,192.5 over 2 full measurements) |
| EUR per rep, 20 public buyers | 6,089.87 (10:43, 3 reps) | 6,916.18 (v3, 12:11, 10 reps, range 6,916.18 to 7,420 over 2 full measurements) |
| Rounds run (recorded) | - | 3: v2, v3, v4 |
| Candidates tried | - | 12 |
| Kept (deployed) | - | 1 |
| Dropped | - | 11: 5 dropped, 2 dropped: calls failed, 4 out in heat 1 |
<!-- numbers:end -->
