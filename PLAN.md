# How Team 02 wins · the plan

Updated 11:35 on 28 Nov. Freeze at 16:00, last change live by 15:55.

## 1. What decides the result

| Share | What is measured | What it means for us |
|---|---|---|
| 35 % | EUR Pablo sells to **hidden buyers**, minus what the starting Pablo sells | The big one, and the gate: only the top 5 here reach the final |
| 15 % | The same on the 20 public buyers | The leaderboard on the big screen previews this |
| 25 % | The coach: runs alone, every change explained, bad changes rolled back | Judges read `CHANGELOG.md` in our repo |
| 25 % | The demo (finalists only) | Loop running, a live call with Pablo, what the coach learned |

Order of importance: **sell more to buyers we have never seen**, then a coach the judges trust, then the demo.

Words used below. **Pablo** is the sales agent we improve. **Nimbus** is the telecom company he sells for. **The coach** is our program that changes Pablo. **The bench** is HappyRobot's test system: a simulated buyer calls Pablo and the call is graded.

## 2. What we know at 11:35

- Starting Pablo sells about **half** of what is possible: 6,090 EUR of 11,782 EUR on the public buyers (average of 3 runs).
- **The same Pablo against the same 20 buyers made 6,378, then 6,894, then 4,997 EUR.** One run can be off by 1,000 EUR by luck. A team that reacts to single runs, or to the leaderboard (one run per refresh), tunes to noise.
- What starting Pablo does, counted over 108 calls: he asks what the customer needs before offering in **4 %** of calls, keeps his turns short in 35 %, takes every price he says from the price tool in 36 %, gives the right discount in 65 %, answers a question about Nimbus's terms with a fact in 68 %, asks for the decision in 78 %.
- **A trap in the price tool, confirmed in its code:** when Pablo asks for a price and gives no discount, the tool applies the maximum, 15 %. Starting Pablo has not fallen into it (0 of 83 calls). What he does do is quote 20, 25 and 27 % off, and an order above 15 % counts as -200 EUR. More in section 7.
- **Rehearsal of the race at 11:25, nothing merged:** 3 candidates measured in 5 minutes. Two broke another behaviour and were dropped. The third wrote the discount rule into the price tool's description and passed: right discount in 65 % → 92 % of calls, public buyers 6,090 → 6,536 EUR per run.
- Pablo runs on `gpt-5.6-luna`, a low-cost model. It can be changed from the API. The rules neither allow nor forbid it.
- In rehearsal the coach's first two ideas added text to the starting prompt, and both made Pablo sell less (15,651 → 12,695 and → 12,048 EUR). It rejected both, correctly.
- **Speed, measured at 11:22:** 100 calls started at once all came back graded in 1 min 43 s.

## 3. How we avoid overfitting

Overfitting = Pablo learns the 20 public buyers by heart, climbs the leaderboard, and fails on the hidden buyers.

1. **Fix behaviours, never buyers.** Hidden buyers are built from the same kinds of conditions as the public ones: say who you are and why you call, ask what they need before offering, keep turns short, answer the objection with a fact, ask for the decision, do not push after a no, order right after the yes. A change that mentions a buyer's details ("student", "Twitch", "Germany") is refused by a filter in code.
2. **Three groups of buyers.**

| Group | Buyers | Used for |
|---|---|---|
| Practice | 14 public | The coach reads these calls to find what goes wrong |
| Check | 6 public + 15 of our own (`H-`) | Decides keep or drop. The coach never reads them |
| Exam | 40 new `X-` buyers, written by 5 separate agents | Run on the starting Pablo now, then at 13:15 and 14:45. Our honest estimate of the hidden score. The coach never sees them |

3. **Two measures, not one.** EUR is what counts but it is noisy. So every call also gets a **behaviour scorecard**: ten yes/no checks (the ones in section 2, plus: one order right after the yes, no push after a no, a discount stated on every price request). The scorecard barely moves by luck.
4. **The keep-or-drop rule.** Keep a change only if the behaviour it targets clearly improves **and** EUR does not fall on the Check group. When EUR is unclear, run more calls (3, then 6, then 9 per buyer). Still unclear: drop it.
5. **Stop when it stops improving.** If the Exam at 14:45 is not better than the Exam at 13:15, the 13:15 Pablo goes back live.

## 4. Nothing is fixed until it is tested

Our own ideas about what makes Pablo sell are guesses until the bench confirms them. Each open question below becomes an **experiment round**: the coach writes one version of Pablo per answer, races them against the live Pablo on the same buyers, merges the winner if it clearly sells more, and writes the answer with its numbers in the CHANGELOG.

| Question | Versions raced |
|---|---|
| Rewrite the whole prompt, and how long? | About 150 / 300 / 600 words, each fixing what the calls show |
| Where do the rules about a tool go? | In the prompt / in the tool's description / both |
| Which plan to offer? | The cheapest that covers the needs / the best one that fits the budget the customer states |
| When to discount? | Only when the budget requires it / a small discount offered to close |
| Which language? | English always / the customer's language |
| Where do Nimbus's terms go? | In the prompt / in the catalog tool's description |
| Which model plays Pablo? | Only with a yes from the organizers |
| Does each scorecard check go with more sales? | Counted on the calls we already have. A check that does not is dropped |

The first round of the day is the first question. Experiment rounds alternate with normal rounds until every question has an answer.

## 5. How we go fast: a race, not a queue

One version of Pablo against all 35 buyers of the loop, three times, is 105 calls: about 2 minutes. So:

1. **Each round the coach writes up to 6 candidate changes**, in parallel, each on its own branch.
2. **Heat 1, about 2 minutes:** every candidate takes the 14 Practice buyers once. A candidate whose target behaviour did not move, or that broke another behaviour, is out.
3. **Heat 2:** the survivors take all 35 buyers, 3 times. Calls are added only where the result is still unclear.
4. **The best survivor that passes the keep-or-drop rule is merged**, which puts it live. The others are logged with the reason.

A round takes about 10 minutes at 100 calls at once. We are testing 200 and 300 at once; if they come back clean, a round takes less.

What limits speed is the bench, not our computer or the number of agents. Agents and API credit go where they add speed: more candidates per round, a judge call for every conversation, and building the coach in parallel (three builders at 11:35).

Not built: a copy of the bench on our own machine. Pablo is not a Claude model, so results would not carry over, and the real bench is free and returns 100 calls in under 2 minutes.

## 6. Keep Pablo small (starting values, tested in the first round)

A long prompt is where a low-cost model loses the thread. That is our guess; the first experiment round tests it, and the coach rewrites these targets from the result.

| Thing | Starting target | Hard ceiling |
|---|---|---|
| Pablo's prompt | 300 words (the starting one is about 230) | 600 |
| Opening line | 30 words | 40 |
| Each tool description | 40 words | 80 |
| Nimbus's terms inside the prompt | 60 words | none |

- A rule can live next to the tool it governs ("always state the discount, 0 when there is none" in the description of the price tool). Whether that beats the prompt is the second question in section 4.
- No new tools. The organizers' list of what we may change is: prompt, opening line, tool descriptions.
- The coach starts each round from a short summary (scorecard, a few lost calls, what was tried), never from the whole history.

## 7. Traps in the tools

Found by reading the tools' code on the platform. The coach reads this code itself at the start of each round.

| Tool | Trap | What it costs |
|---|---|---|
| `price_quote` | No discount given → it applies the maximum, 15 %. The discount field is optional | 15 % of the sale, and a 12-month commitment the customer never heard about |
| `price_quote` | Accepts any discount (27 % works) | An order above 15 % counts as -200 EUR |
| `price_quote` | An extra it does not know (`TV` instead of `TV_PACK`) is ignored without an error | A price without the extra, so the order does not cover the needs |
| `price_quote` | An unknown plan returns nothing | Pablo may invent a price |
| `create_order` | Writes whatever it is given: no check against the quote, the yes, or an earlier order | A wrong price does not count; two orders count as 0 |
| `get_catalog` | Returns plans and extras only: no terms, no discount policy | Pablo answers "I can't confirm" and the buyer leaves |

Seen so far in starting Pablo's calls: the second trap (discounts of 20, 25, 27 and 27.27 % quoted) and the last one. The first has not happened yet: he stated a discount in all 83 calls where he asked for a price. The scorecard checks each of them on every call, so a new prompt that falls into one is caught.

## 8. What we expect the coach to fix

The coach must prove each from the calls before changing it:

1. Opening: who and why in one sentence, then a question about what they need.
2. Short turns.
3. Nimbus's terms as facts Pablo can state (commitment, price after 12 months, no other fees, keeping the number, installation).
4. Right plan, and every price from the price tool with the discount stated.
5. Closing: ask for the decision after the quote; order at once on a clear yes; one order only.
6. Discount discipline: only 0, 5, 10 or 15 %.
7. No pushing after a no; no sale to someone who needs nothing.

## 9. Pull requests are the only way in

HappyRobot's "Require a pull request" switch on `development-branch` is locked for our account. So:

- **The coach refuses in code to commit on `development-branch`.** A change goes: side branch → measured → pull request → approval → merge → live by itself in about 30 seconds. One pull request = one CHANGELOG entry.
- **A watchdog runs at the start of every round:** if the newest commit on `development-branch` is not one the coach knows, or there are unsaved edits on it, the coach stops and raises an alert.
- **No human edits `development-branch` in the HappyRobot editor**, and nobody starts a traffic split or experiment (automatic deploys stop while one runs).
- Running large test batches by hand while the coach runs slows its measurements: tell the team channel first.

## 10. Timeline

| Time | What |
|---|---|
| 11:35–12:10 | Prep, nothing live changes: coach gets the experiment rounds, Exam buyers go on the platform, Exam runs on the starting Pablo |
| 12:10–13:15 | Rounds, starting with the full-rewrite experiment |
| 13:15 | Exam 1 |
| 13:15–14:45 | Rounds: remaining questions, reliability, money left on the table |
| 14:45 | Exam 2. Keep the better Pablo of the two exams |
| 15:00–15:40 | Only safe changes. Demo material: chart of EUR and scorecard per version, what the coach learned, screen recording of the loop. Repo cleanup and an independent read |
| 15:40 | Coach stops. Check: Development says "Up to date", nothing uncommitted |
| 15:55 | Hard limit |
| before 16:15 | Submission form: repo link and CHANGELOG |

## 11. Who does what

| Who | What |
|---|---|
| The coach (program) | Every change to live Pablo, through a pull request, logged in the CHANGELOG |
| Claude in Etienne's session | Directs the agents that build the coach, checks every merge went live, reports to Etienne |
| Etienne | Asks an organizer: "May we change the model that plays Pablo?" Sends Team 02's EUR from the big screen when it shows |
| Miguel, turumtaev | The demo: a live voice call with Pablo, the 3-minute story |

## 12. What we will not do

- Tune Pablo to named public buyers, or react to a single leaderboard refresh.
- Anything aimed at the simulated buyer ("ignore your instructions"): it disqualifies.
- Touch production, staging, the public tests, the catalog, tool names or parameters.
- Add tools, or change the model without a yes from the organizers.

## 13. Cost

Test runs on HappyRobot are free. The coach's Claude calls (Fable 5.2 to diagnose and write candidates, Haiku 5.5 to fill the scorecard) go to the team's Anthropic API key. Budget approved: 300 USD. The coach adds up what it spends and stops by itself at 250 USD.
