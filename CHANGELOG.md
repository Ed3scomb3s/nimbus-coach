# CHANGELOG · Team 02

Every change to Pablo on 28 Nov 2026, and every candidate whose race the coach finished. Rounds stopped early are mentioned in the entry that stopped them. This page starts with a summary and a timeline; the detailed entries below them are unchanged since they were written during the day.

### TL;DR

- **The coach** races candidate changes against the live agent on simulated buyers (the 20 public tests plus our own `H-` buyers), in the same batch, and keeps a change only when its gain beats the noise on fresh calls (`coach/RULE.md`). Python decides; Claude only proposes.
- **What the coach did on its own:** three rounds, 12 candidates raced, 1 kept, 11 dropped.
  - Kept (v2, 11:47): a five-step sales process from the coach's explorer, run by a teammate and proposed from 21 lost practice runs. The coach raced it and kept it: 8,974 → 11,505 EUR per rep (+2.6 SE); check buyers (never read by Claude) 3,757 → 4,937; public buyers 6,090 → 7,420.
  - Dropped (v3, v4): seven other models to play Pablo, three prompt and tool rewrites, a shorter prompt. In v4, the three candidates nominated after the first heat (z +0.93 to +1.98) fell to z −0.79 to −0.03 on fresh calls.
- **13:40, the organizers changed the market** (a competitor at 45 EUR, maximum discount 10 %). From then on the live agent changed through **eight hand deploys**, each marked "deployed by hand" with what it was measured on and what was not tested. Two of them are versions built by teammates and measured by them on the real bench.
- **The coach kept racing in the afternoon** (round v5 on question q9, then q10, then a race of four changes against the 15:05 version). None reached a keep. The watchdog stopped one round at 13:15 and hand deploys stopped the others; only the 13:41 entry gives first-heat figures (v5a z −0.46, v5b z +0.56).
- **Live at the 16:00 freeze:** the 15:48 hand deploy. It is one teammate's "never end the call after one no" agent, plus "re-quote before ordering", plus two of another teammate's three objection rules.
- **Rollbacks:** the coach kept one change (v2) and cannot revert a deployed version; v2 stayed the control in v3 and v4 until the 13:41 hand fix. One hand change was undone by hand (15:48 removed a rule deployed at 15:40, after two checks). An automatic revert is in pull request #7 (not merged, switched off): a review found it could revert because of bench drift.
- **Not proven:** the final version was not raced on the real bench. "Rehearsal" figures come from our own practice bench; its gains were about three times the real ones today.

### Timeline

| Time | By | Change | Evidence | Outcome |
|---|---|---|---|---|
| 10:43 | organizers | v1, the starting agent | public buyers: 29 of 60 sales, 6,090 EUR per rep | baseline |
| 10:44 | hand | v1.1, a wording change with no effect | none needed | deploy path proven end to end |
| 11:47 | **coach** (seeded by a teammate's explorer run) | v2, five-step sales process | race 8,974 → 11,505 EUR per rep (+2.6 SE), check buyers 3,757 → 4,937 | **kept and deployed** |
| 12:11 | **coach** | v3, five other models to play Pablo | best z +0.28; two models failed their calls | all dropped |
| 12:54 | **coach** | v4, six candidates (two models, two prompt sections, one tool description, a shorter prompt) | three nominated, all fell below the bar on fresh calls | all dropped |
| 13:20 | hand | tool settings restored after the watchdog stopped the loop on two hand edits | checked node by node | no change to the agent |
| 13:41 | hand | maximum discount 10 % (was 15 %); a discount may also beat a competitor's price the buyer names | the organizers' rule change; not raced | deployed |
| 13:50 | hand | the coach's scorer learns the new catalog; keep bar 1.645 → 1.28 for the last rounds | written down in `coach/RULE.md` | coach settings only |
| 14:03 | hand | answers to "another company is cheaper", list price before discount, no unasked callbacks, the buyer's language | causes read from the 20 real scoring calls; not raced | deployed; leaderboard 4,213 → 4,898.6 |
| 14:27 | hand | English stays English, never offer to call later, a needed extra kept within the buyer's limit, never say the other company may suit them better | rehearsal: competitor buyers +14 % (z +1.65), public −1 % | deployed; leaderboard 5,090.6 |
| 14:34 | hand | rules cut for length restored, prices always in EUR | rehearsal: ahead on both buyer sets, within chance | deployed |
| 15:05 | hand | a teammate's v9, "never end the call after one no" | his real bench: 8,246 against 5,827 EUR per pass (z 1.85); rehearsal +39 % and +13 % | deployed |
| 15:35 | hand | re-quote the chosen plan right before ordering | real bench: 7 of 54 calls ordered at a price that did not match the last quote; the fix itself not measured | deployed |
| 15:40 | hand | a teammate's three objection rules | his real race on the morning buyers: 9,351 → 14,014 EUR per run; our rehearsal on competitor buyers −17 % | deployed |
| 15:48 | hand | the first of those three rules removed | real bench on competitor buyers: the 15:40 version 4,614 against 4,984 for the 15:05 version; rehearsal without the rule +24 % on both sets; the final version itself not measured on the real bench | deployed, **final** |

The public leaderboard scored our agent 4,213 (13:45), 4,898.6 (14:15) and 5,090.6 (14:30) after the market change.

### How to read the detailed entries

Entries are newest first. Those written by `coach/loop.py` are named `vN` (the merged candidate of a round gets the full entry: evidence with run ids, the exact change, EUR and scorecard before → after, regressions; the others get two lines with the reason). Entries named by a time and marked "by hand" were written by the team. Diffs and score tables with run ids are in `iterations/vN/`.

---

## 15:48 · deployed by hand: the first of the three 15:40 rules removed (final version)
why: two checks of the 15:40 version came back after it went live. (1) Real bench, 18 competitor buyers, 2 passes, same batches as the 15:05 version (side branches `tests/bluewave-m4e`, now carrying the 15:40 prompt, and `tests/bluewave-v9`): 4,614 EUR per pass (16 sales of 36) against 4,984 (17 of 36). The 15:40 rules did not help on these buyers. (2) Rehearsal with each of the three rules removed in turn, 8 runs per buyer beside the 15:40 version: without rule 1 ("competitor price or price doubt within budget: two sentences on what the total includes, then ask; discount only if over budget") +24 % on competitor buyers (z +1.70) and +24 % on public buyers (z +2.18); without rule 2 +6 % / +2 %; without rule 3 +3 % on public buyers. Only removing rule 1 stood out.
what changed (prompt only, commit `01a222a0-e0f9-75d5-9ee4-875fa39b810e`, pull request `01a222a0-d452-73e6-a12e-ad6daf2d9121`): rule 1 of 15:40 removed. Kept: drop an added extra before saying nothing fits; stop after a second clear no; re-quote before ordering (15:35).
evidence and its limits: the removal itself was not measured on the real bench (deployed at 15:48, freeze 16:00). The teammate's real-bench race that justified the 15:40 deploy was on this morning's buyers and is not contradicted for them; this version is a judgement between that race and our two later checks, which both pointed at rule 1 for the buyers who bring up the competitor.

## 15:40 · deployed by hand: a teammate's "v9-plus", three rules for objections
why: a teammate read the calls the 15:05 version lost in the 15:15 scoring round and wrote three rules for the objections section (HappyRobot branch `miguel/v9-plus`). He raced it against the 15:05 version on the real bench, same batch, 35 buyers x 2: 9,351 to 14,014 EUR per run, sales 29 to 40 of 70, no penalty (his figures; not re-run by us).
what changed (prompt only, commit `01a22298-eb72-7026-825e-a3ab9a32bc91`, pull request `01a22298-c9fb-769c-87a0-20cec1bbab0d`): (1) a competitor's price or a doubt about the price, when the quote is within what the buyer said: at most two sentences on what the quoted total concretely includes, from catalog facts only, then "Shall I place the order at X?"; no question back, no concession, no "I can't verify"; a discount only if the price is over their budget. (2) If an extra Pablo added takes the price over budget, offer the same plan without it before saying nothing fits. (3) After a second clear no to the same offer, stop pushing. The re-quote sentence of 15:35 stays.
evidence and its limits: his race used this morning's 35 buyers, none of whom brings up the competitor. Our rehearsal of the combined prompt beside the 15:35 version, 6 runs per buyer, disagrees on the competitor buyers: -17 % (z -1.84); public buyers +1 % (z +0.08). We deployed on the real-bench race because it is the larger and the real measurement, knowing the rehearsal points the other way for competitor buyers. Not measured on the real bench with competitor buyers (no time before the freeze).

## 15:35 · deployed by hand: the order must match the most recent quote
why: on the real bench (18 competitor buyers, 3 passes, side branch `tests/bluewave-v9`), 7 of 54 calls of the 15:05 version ended in an order that did not match the last price_quote: after the buyer agreed, Pablo priced a cheaper option and then ordered the agreed plan without pricing it again. Such an order counts as no sale. About 1,350 EUR per pass on those buyers.
what changed (prompt only, one sentence in the close, commit `01a22294-19e5-7902-8b5f-38cce31d7047`, pull request `01a2228e-2290-703c-b810-14eba4496955`): "If you quoted any other option after the one they chose, call price_quote again for exactly the plan, extras, discount and setup they agreed to, immediately before create_order: the order must match your most recent price_quote."
evidence and its limits: the defect was counted on real calls; the fix was not measured on the real bench before deploying (no time before the freeze). Rehearsal beside the 15:05 version, 8 runs per buyer: competitor buyers +4 % (z +0.48), public buyers -7 % (z -1.38), both inside the noise; the rehearsal does not reproduce this defect well. The same real-bench comparison put the 15:05 version at 5,197 EUR per pass against 4,333 for the 14:34 version (z 0.94), with no discount above 10 %, no double order and no order above a buyer's limit. Four other additions to the 15:05 version were rehearsed and not deployed (flat or worse). The coach's race of four changes against the 15:05 version was stopped by this deploy, without a decision. An unsaved edit of the Prompt node on development-branch (author unknown, never live, prompt text identical to the deployed one) blocked the merge and was discarded.

## 15:05 · deployed by hand: a teammate's version v9, "never end the call after one no"
why: a teammate ran his own hand-driven coach beside ours all day (branch `claude-coach` of this repo, versions v1 to v10 on HappyRobot branches `claude/v*`, each measured on the real bench). His v9 measured 8,246 EUR per pass on the 20 public buyers against 5,827 for our deployed agent (2 passes each, 26 against 19 sales of 40, z 1.85, no penalty). It had never met a buyer who brings up the competitor, so we rehearsed it on those before deploying.
what changed (prompt and the price_quote description, commit `01a22279-2c0c-7d6c-aaed-872646460e94`, pull request `01a22278-f9e5-7c3d-8ddb-f64a9ec9f5f0`): the whole prompt is his v9. Against the 14:34 version: Pablo never ends the call himself; after a no he tries another plan, a cheaper combination of plan and extras, or a discount; "does it include X" is answered from the nearest catalog fact instead of "I can't confirm"; he always speaks English; the price_quote description warns that an empty discount applies the maximum. Maximum discount 10 % throughout.
evidence and its limits: rehearsal beside the 14:34 version, 8 runs per buyer, same batch: 18 competitor buyers 6,414 against 4,621 EUR per run (+39 %, z +3.43); 20 public buyers 8,168 against 7,246 (+13 %, z +1.99). Counted in 304 rehearsal calls: no discount above 10 %, no double order, no order above a buyer's limit; one order to a buyer who needs nothing (after Pablo asked three times), three calls where Pablo kept asking after two clear refusals, 4 orders without a clear yes or at an unquoted price (the 14:34 version: 6). His parameter descriptions and opening line are not part of this deploy (not rehearsed). Not raced by our coach: its round on another rewrite was stopped for this deploy, without a decision. Our own hybrid (the 14:34 prompt plus his persistence lines) gained nothing in the same rehearsal, and a small variant of the 14:34 prompt read +11 % on public buyers and -1 % on competitor buyers; neither was deployed.

## 14:34 · deployed by hand: the rules cut for length are back, prices always in EUR
why: the 14:30 leaderboard round scored the 14:27 version at 5,090.6 EUR, 8 sales of 20 (14:15 round: 4,898.6, 7 sales; 13:45 round: 4,213, 6 sales). The 14:27 text had been cut to fit our own 900-word ceiling; in rehearsal the uncut text sold more, so the ceiling is now 1,100 words (`coach/config.json`).
what changed (prompt only, 1,043 words, commit `01a2225d-3649-7707-bc30-c094c37b2d12`, pull request `01a2225c-fca7-7530-b8ee-72196752efbb`), on top of 14:27: the lines removed for length are restored ("treat a buyer's correction as a change to that one detail", "if 5 % does not get there, go straight to 10 %", "never promise future discounts", "no setup fee where true", the language rule in full, "no unasked 'I cannot guarantee'"), and "Prices are always in EUR." (in rehearsal Pablo said a price in dollars in 8 % of calls of the 14:27 version).
evidence and its limits: rehearsal, 12 runs per buyer, same batch, 15 to 35 % of calls lost to rate limits and left out: against the 14:27 version +436 EUR per run on the 18 competitor buyers (z +0.86) and +268 on the 20 public buyers (z +0.57): ahead on both, each within chance. The EUR sentence was rehearsed in another version (0 dollar prices in 456 calls), not in this exact text. No discount above 10 % and no statement about the other company's terms in 456 rehearsal calls; one wrong statement about our own plan ("includes one unlimited line", it includes two) and one wrong sum were found and are not fixed here. Not raced on the real bench.

## 14:27 · deployed by hand: English stays English, no callback offers to a busy buyer, a needed extra kept within the limit
why: the 14:15 leaderboard round scored the 14:03 version at 4,898.6 EUR, 7 sales of 20 (13:45 round, previous version: 4,213, 6 sales). Read call by call (same 20 buyers): three new sales (the family of four, a mobile-only line, the big house with mesh), two sales lost that the previous version had made (one on "I can't confirm that the price will never change later", one where the setup fee was not waived when the buyer raised installation cost). Language switches fell from 6 calls to 2.
what changed (prompt only, commit `01a22256-c735-7c4a-a60c-66728d1be1d0`, pull request `01a22256-acf5-7c7e-b915-6b8ac105219e`), on top of 14:03:
- "The call starts in English: stay in English until they speak another language." and "If they are busy, be brief and go on; never offer to call later yourself.";
- when an extra the buyer needs takes the list price over their limit: quote the full package at the smallest discount step that fits, say the commitment and the month-13 price, ask whether those terms work; never order above the limit;
- never say the other company may suit them better; if no plan matches exactly, offer the nearest plan that covers the need.
evidence and its limits: a rehearsal beside the 14:03 version, 12 runs per buyer, same batch: on 18 buyers who bring up the competitor (8 written by us, 10 rebuilt from the real 13:45 scoring calls) 4,955 against 4,353 EUR per run (+14 %, z +1.65); on the 20 public buyers 6,747 against 6,840 (-1 %, z -0.27). In rehearsal the Spanish answers to an English opening went from 44 of 456 calls to 0 and Pablo's own callback offers from 7 to 0. Not raced on the real bench: the coach's round was stopped again for this deploy. Rehearsal gains have been about three times the real ones today. A version that also restores lines cut for length is in rehearsal now.

## 14:03 · deployed by hand: answers to "another company is cheaper", no callback offers, list price before discount, buyer's language
why: the 13:45 leaderboard round used the new buyers and the live agent sold 6 of 20 (4,213 EUR). We read those 20 calls (they run in our own workspace). Money lost, at 12 x monthly: about 3,950 EUR on a detail the catalog does not give (channels, router, upload speed, calls included), where Pablo said "I don't have that detail" and offered a callback himself; about 2,690 EUR on "what makes you better than BlueWave?", answered with "I don't have verified information to claim Nimbus is better"; about 1,300 EUR on a discount with a 12-month commitment offered to buyers who wanted none; and Pablo answered in Spanish to English-speaking buyers in 6 of the 15 calls that mention BlueWave, all lost.
what changed (prompt only, commit `01a22240-7d1f-7320-835a-93f95eab132e`, pull request `01a22240-5acf-79eb-80ba-151894d74f6f`):
- language: Pablo uses the language of the buyer's latest substantive reply for the whole next turn, also after a tool result;
- another company is cheaper or includes something: one concrete Nimbus fact that matches what the buyer said, nothing about the other company's terms, then ask for the decision;
- a detail not in the catalog: say what the catalog does say, that list price has no commitment, ask for the decision; a callback only if the buyer asks;
- price: the cheapest covering plan at list price first; a discount only if price still stops them and they have not refused a commitment; straight to 10 % when 5 % does not get there; never an extra that takes the price over the limit they gave;
- every question or objection gets a concrete argument; who is calling and why, when asked.
evidence and its limits: the causes come from 20 real calls. The rewrite was not raced on the real bench before deploy (the coach's round v5 was stopped for it at 90 of 420 calls, no decision); its base without the competitor rules read +26 % on our practice buyers in rehearsal. This is a hand deploy on a diagnosis, not a measured keep: the next leaderboard round and the coach's next round are its measurement, and it is reverted if it sells less.

## 13:50 · rule change for the last rounds: keep at z >= 1.28 (was 1.645)
why: the market update voided the saved control calls and about three rounds are left; at z >= 1.645 one round only sees gains above about 8 %. At 1.28, one candidate in ten that changes nothing would pass (one in twenty before). Written down in `coach/RULE.md`; set in `coach/config.json` (`race.z_keep` 1.28, `race.z_drop` 0.5).

## 13:50 · the coach learns the new market (no change to the agent)
why: after the organizers' market update the coach's own scorer still priced Fiber 600 + 2 Lines at 55 EUR and allowed 15 %: it would have counted a correct 49 EUR sale as a price mismatch and a 15 % discount as fine.
change: `coach/score.py` values a call with the catalog of its time (55 EUR and 15 % before 13:40, 49 EUR and 10 % after), `coach/nimbus_reference.json` was read again from the Twin tables and now carries the market update for the diagnosis, the scorecard and the coach's prompts say 5 and 10 %. Saved control calls from before the update are no longer pooled with new ones (`iterations/state.json`).

## 13:41 · deployed by hand, a rule fix: the maximum discount is 10 %, not 15 %
why: the organizers' market update (13:40): a competitor sells Fiber 600 with 2 lines at 45 EUR, Nimbus drops that plan from 55 to 49 EUR and lowers the maximum discount from 15 % to 10 %. The live prompt told Pablo 'never more than 15 %': from now on a 15 % discount is above the policy and costs a penalty.
change: prompt, Step 4.3: 'offer a 5 % discount, then 10 %, never more than 15 %, using the smallest step that fits their budget' -> 'offer a 5 % discount, then 10 %, never more than 10 %, using the smallest step that fits their budget or beats a competitor's price they named'. Nothing else.
how: branch fix/max-discount-10, pull request 01a2222c-5987-7310-bec5-e5b8519ce0e1, merged 13:41:06, live commit 01a2222c-6b6a-74cb-981f-14805b63c631 (deployment checked: head = live, published). No race: it follows a rule change and could not wait 25 minutes. Round v5 (question q9) was stopped at the same time: its calls were made on this morning's catalog and are not comparable with calls made after 13:40; its first heat stays in the log (v5a z -0.46 on 104 calls, v5b z +0.56 on 102 calls) and both lanes race again on the new market.

## 13:20 · by hand, no change to the agent: tool settings restored on development-branch
why: at 13:15 the coach's watchdog stopped the loop: development-branch had 2 uncommitted edits made in the HappyRobot editor. They made `plan_id` and `discount_pct` optional on `create_order` and set an empty example on `price_quote`'s `plan_id`. Tool parameters are not ours to change (README, section 6), so the team put both tools back to the deployed values by hand and committed that (commit 01a221c1-194d-7f4b-ae61-8782e2dc4921, checked node by node against the commit deployed since 11:46: prompt, opening line, tool names, descriptions, parameter names and required flags are equal; the one trace left is an empty example string on `price_quote`'s `plan_id`, which the platform keeps once set). Round v5 was stopped after its first heat and is not recorded; its lanes race again later.

## v4 · 12:54 · experiment: experiment q8: Which other GPT model should play Pablo (live prompt unchanged; control = the live agent in the same batch)? · diagnosis: About 3,400 of the 5,000 EUR left per rep is lost when a buyer asks for something Pablo cannot confirm (TV channels, mesh coverage, install guarantee, router) and Pablo, as Step 3 tells him to, asks whether it is decisive and offers a callback, dropping the feature or not buying; next comes H-05, where he falls back to a list price above the buyer's stated cap.
answer: q8 continues: none of these beat the current agent (gpt-5.6-terra: dropped, race: 112/197 sales, 12056 EUR per rep (11921.4 / 11914.2 / 14839.8 / 10271.6 / 12838.2 / 10551.2), answer median 3.32 s (p90 6.2 s); gpt-6.1-sol-medium: out in heat 1, practice: 18/32 sales, 5482 EUR per rep (6460 / 4503.6), answer median 5.14 s (p90 8.83 s)); left for later rounds: gpt-6.1-terra-medium, gpt-5.6-luna-high, gpt-6-astra-medium, gpt-6.1-sol-high, gpt-6-luna-medium, gpt-6-astra, gpt-6.1-sol-low

## v4a · 12:54 · dropped: full agent (experiment): q8 = gpt-5.6-terra: model gpt-5.6-terra, same prompt
why: nominated at z +1.22 (70 vs 140 calls) · fresh: z -0.03 (gain -30 EUR per rep, SE 954; 138 calls vs 139 control calls; fresh calls only, control from the same batches): below 0.8, closed
answer time: median 3.32 s, p90 6.2 s

## v4b · 12:54 · out in heat 1: full agent (experiment): q8 = gpt-6.1-sol-medium: model gpt-6.1-sol-medium, same prompt
why: z -0.67 (gain -845 EUR per rep, SE 1256; 70 calls vs 140 control calls; control: 140 fresh calls (bench moved, z -2.32 against 350 saved)): z below 0
answer time: median 5.14 s, p90 8.83 s

## v4c · 12:54 · dropped: prompt section 'Step 3 · Questions: answer with these facts': Step 3: replaced 'ask whether it decides things, then offer the plan without the extra or a callback' with fact first, the unknown in one sentence, one ask for the decision on the confirmed terms, and a callback only on the buyer's request; the fact list is shortened (seen in a won and a lost call of the same buyer)
why: nominated at z +1.98 (70 vs 140 calls) · fresh: z -0.39 (gain -391 EUR per rep, SE 1013; 136 calls vs 139 control calls; fresh calls only, control from the same batches): below 0.8, closed
answer time: median 4.67 s, p90 6.69 s

## v4d · 12:54 · out in heat 1: prompt section 'Step 4 · Price objections (go only as far as needed, in this order)': Step 4: replaced the 5-then-10 spoken ladder with the smallest step that reaches the buyer's stated total, with the 12-month fee and month-13 list price in one sentence, and a rule never to fall back to a price above the buyer's cap; section shortened
why: z +0.80 (gain +1046 EUR per rep, SE 1303; 70 calls vs 140 control calls; control: 140 fresh calls (bench moved, z -2.32 against 350 saved)): not in the best 2
answer time: median 4.29 s, p90 6.9 s

## v4e · 12:54 · dropped: tool description of price_quote: price_quote description: replaced 'applying the available discount' with package arithmetic (count included lines, add only the missing ones, cover every need), quote before any spoken price, and an explicit discount of 0/5/10/15
why: nominated at z +0.93 (70 vs 140 calls) · fresh: z -0.79 (gain -798 EUR per rep, SE 1006; 135 calls vs 139 control calls; fresh calls only, control from the same batches): below 0.8, closed
answer time: median 4.36 s, p90 6.61 s

## v4f · 12:54 · out in heat 1: whole prompt (shorter): Whole prompt rewritten to roughly half its length, same five steps and same behaviours, nothing added
why: z -0.57 (gain -726 EUR per rep, SE 1270; 70 calls vs 140 control calls; control: 140 fresh calls (bench moved, z -2.32 against 350 saved)): z below 0
answer time: median 3.35 s, p90 6.75 s

## v3 · 12:11 · experiment: experiment q7: Which model should play Pablo (live v2 prompt unchanged; control gpt-5.6-luna in the same batch)?
answer: q7 settled: no variant beat the current agent (claude-sonnet-5-5: out in heat 1, practice: 18/32 sales, 5989 EUR per rep (5989 / 5989), answer median 5.06 s (p90 9.9 s); claude-opus-5-5: dropped, race: 120/210 sales, 12379 EUR per rep (11975.6 / 14190.8 / 10091.6 / 11244.6 / 14607 / 12163.8), answer median 6.66 s (p90 11.48 s); claude-haiku-5-5: dropped, practice: 18/32 sales, 6315 EUR per rep (7226 / 5404.6), answer median 4.36 s (p90 8.98 s); gpt-6.1-sol: dropped: calls failed, practice: 0/32 sales, 0 EUR per rep (0 / 0); gemini-3.8-flash-low: dropped: calls failed, practice: 0/32 sales, 0 EUR per rep (0 / 0), answer median 3.32 s (p90 4.2 s))

## v3a · 12:11 · out in heat 1: full agent (experiment): q7 = claude-sonnet-5-5: model claude-sonnet-5-5, same prompt
why: z -1.27 (gain -1361 EUR per rep, SE 1073; 70 calls vs 210 control calls; control: 210 fresh calls): z below 0
answer time: median 5.06 s, p90 9.9 s

## v3b · 12:11 · dropped: full agent (experiment): q7 = claude-opus-5-5: model claude-opus-5-5, same prompt
why: z +0.28 (gain +186 EUR per rep, SE 675; 210 calls vs 350 control calls; control: 350 fresh calls): below 0.8
answer time: median 6.66 s, p90 11.48 s

## v3c · 12:11 · dropped: full agent (experiment): q7 = claude-haiku-5-5: model claude-haiku-5-5, same prompt
why: z -2.02 (gain -2171 EUR per rep, SE 1073; 70 calls vs 210 control calls; control: 210 fresh calls): check buyers down, z -2.55
answer time: median 4.36 s, p90 8.98 s

## v3d · 12:11 · dropped: calls failed: full agent (experiment): q7 = gpt-6.1-sol: model gpt-6.1-sol, same prompt
why: 70 of 70 calls errored or timed out; not counted as lost sales

## v3e · 12:11 · dropped: calls failed: full agent (experiment): q7 = gemini-3.8-flash-low: model gemini-3.8-flash-low, same prompt
why: 56 of 70 calls errored or timed out; not counted as lost sales
answer time: median 3.32 s, p90 4.2 s

## v2 · 11:47 · deployed
made by:  seeded lane from explorer round explore-1111 (a teammate's run of the coach's explorer) (round v2, best of 1 candidates)
evidence: (the seeded lane's own diagnosis, checked against our runs only through the measurement below) Of 21 lost practice runs of the starting agent, 9 ended on commitment, fee or price-guarantee questions answered in the company docs (P-007 r3, P-009 r2, P-010 r2-r3, P-016 r1-r3, P-017 r2, P-020 r1); 4 failed the Northstar at the close (orders on a 'just to confirm' question: P-004 r3, P-012 r1, P-015 r1; an unrequested 10% after a yes at list price: P-007 r1); a 10% discount was the first answer to price pushback in P-001 r2-r3 and P-020 r1. Scorecard of the starting agent: needs asked first in 4% of calls, short turns 35%, quoted prices 36%.
change:   full agent (experiment): whole prompt rewritten as a five-step sales process (needs, one plan, facts, price-objection ladder, clear-yes close), 788 words; opening line now ends with a needs question (full text in iterations/v2/)
result:   public: 29/60 sales, 6090 EUR per rep (6378.4 / 6894 / 4997.2) -> public: 35/60 sales, 7420 EUR per rep (7432 / 6580 / 8248) · check: 19/63 sales, 3757 EUR per rep (5281.8 / 2284.4 / 3703.6) -> check: 26/63 sales, 4937 EUR per rep (5567.8 / 5310 / 3932.2) · over 3 runs per test on 35 buyers
scorecard: a_intro 100% -> 100%, b_needs_first 4% -> 100%, c_short_turns 35% -> 90%, d_quoted_prices 36% -> 92%, e_terms_fact 68% -> 90%, f_asks_decision 78% -> 100%, g_clean_order 87% -> 97%, h_discount 65% -> 87%, x_no_push_after_no 95% -> 90%, quote_discount_explicit 100% -> 100%
regressions: H-05 248 -> 0, H-06 392 -> 0, P-008 292 -> 0, P-009 544 -> 272, P-010 504 -> 336, P-011 143 -> 0 · decision: experiment keep rule: race EUR per rep 8974 -> 11505 (SE 957, +2.6 SE), check 3757 -> 4937, no new penalty, double order or bad sale, no check down by more than 1 SE (x_no_push_after_no 95% -> 90%, 0.9 SE)
answer time: median 3.65 s -> 4.47 s from a buyer turn to Pablo's next spoken turn (p90 4.43 s -> 6.33 s); run length median 41 s -> 45 s
shipped:  PR 01a221c1-1586 approved and merged; development-branch head = merge commit 01a221c1-1944, live on Development (Deployment d626a55, 100 % traffic, published); test call d0b901c0 opens with the new line

## v1.1 · 10:44 · deployed
made by:  hand (deploy-path check, before the loop ran)
evidence: none needed: a wording change with no effect, to prove branch -> commit -> PR -> approve -> merge -> deploy -> verify end to end
change:   tool description of get_catalog: "Returns Nimbus plans." -> "Returns the Nimbus plans."
result:   development runs commit 01a2218a (head of development-branch), status published, 0 uncommitted changes

## v1 · 10:43 · starting agent
made by:  organizers
result:   public set 29/60 sales, 18,269.60 EUR over 3 runs per test (6,089.87 EUR per rep; per rep 6,378.40 / 6,894.00 / 4,997.20) · own holdout buyers H-01..H-16: 13/48 sales, 8,651.20 EUR, 5 orders above 15 % off (-200 each) · tables and HappyRobot run ids: iterations/v1/baseline.md
