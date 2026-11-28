# CHANGELOG · Team <name>

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

## 15:41 · same-batch race on the public set (2 reps each, current catalog)
result:   live development-branch (v9 prompt, deployed 15:05) 8,337 EUR per pass · v11 7,879 (vs live -458, CI -2,114 .. +1,197) · v11 on gpt-5.6-luna-low (branch `claude/v11-luna-low`) 8,875, 29/40 sales (vs live +537, CI -1,313 .. +2,387, z 0.57; vs v11 on luna +996, z 1.14). Nothing significant: no deploy recommended over the live v9 on this evidence.

## claude-v11 · v9 + the team's ideas from development-branch · HappyRobot branch `claude/v11-team-ideas` (from v9; not merged, not deployed) · BEST, RECOMMENDED
made by:  Claude Code, reading Etienne's deployed prompt (coach-loop agent/prompt.md, deploys 14:27 / 14:34)
change:   opening line asks what they need (fiber, lines or both); a correction changes one detail and keeps the rest; competitor objection (BlueWave): no "cannot compare", one Nimbus fact + number; every objection = concrete argument + one number; no unasked discount, never lower an accepted price, keep a needed extra at the smallest discount step; re-quote before ordering if anything changed; a question is not a yes. Not taken: "cheapest plan that covers the needs" and "if no need, thank them and end" (both conflict with v9's lead).
result:   public 2 reps, current catalog: 8,674 EUR per pass (95 % CI 7,708 .. 9,641), 29/40 sales, 0 penalties · vs v9 +429 (CI -1,710 .. +2,568) · vs today's development-branch +2,847 (95 % CI +877 .. +4,817, z 2.83): significantly better.

## claude-v10 · first-year value · branch `claude/v10-year-value` (from v9) · not better
made by:  Claude Code (team idea: trade the 49 setup waiver for an extra worth more over 12 months)
change:   "What a sale is worth" section: 12 x monthly + setup paid; prefer higher monthly within budget; one fitting extra before the order; cheapest concession first; setup waiver for an extra on 1 Gb plans; never over budget
result:   public 2 reps: 7,560 EUR per pass (CI 6,438 .. 8,682), 26/40 sales; vs v9 -685 (CI -2,899 .. +1,528). Few extras sold (3 MESH in 26 orders). Not kept.

## Handoff check · v9 vs today's development-branch (Etienne's merges 13:03-13:34 UTC)
result:   development-branch now: 5,827 EUR per pass (CI 4,111 .. 7,543), 19/40 sales · v9: 8,246, 26/40 · v9 - dev = +2,418 (CI -148 .. +4,985, z 1.85), public only, 2 reps, same catalog. A merge conflicts on the whole Prompt, create_order and price_quote (one side wins per object).

## claude-v9 · never hang up, keep selling · HappyRobot branch `claude/v9-never-hang-up` (from v8; not merged, not deployed) · NEW BEST
made by:  Claude Code (direction from the team: pushing costs 0, only an order or the buyer hanging up end a call)
evidence: earlier versions ended calls themselves after a no or "I need nothing" (accepting outcome 4)
change:   goal section with the outcome ranking; never say goodbye / never end the call; after a no ask a follow-up and try another angle; "need nothing" -> ask what they have and pay, look for something better; if they agreed and then leave, order what they last agreed to in that turn; exactly one order
result:   public only, 2 reps, current catalog: 8,246 EUR per pass (95 % CI 6,338 .. 10,153), 26/40 sales, 0 penalties; vs v8 +1,308 (CI -877 .. +3,494, z 1.17). Trap buyers P-005 / P-019: still no order (0 bad sales). Not tested: holdout.
declined: a prompt line telling buyers "your budget + what you pay today is your total budget" (a false argument to talk the simulated buyer past its stated limit; CLAUDE.md: never trick the simulated buyer)

## claude-v8 · related product info · HappyRobot branch `claude/v8-related-info` (from v7; not merged, not deployed) · RECOMMENDED
made by:  Claude Code
evidence: v7 H-04 lost: buyer asked if the mesh reaches the garden office, agent said "I can't confirm"; v3/v4 lost TV-pack buyers the same way
change:   answer product questions from the closest catalog fact (TV pack sports/movies -> football/series yes; mesh = 2 extra points for far rooms; unlimited lines = unlimited data); no "I can't confirm"
result:   on the current catalog (FIB_600_2 49, max discount 10 %), vs v4 re-measured on the same catalog: public 6,795 -> 6,937 (+142, CI -1,613 .. +1,898), holdout 6,102 -> 6,477 (+726, CI -448 .. +1,899), 0 penalties, 2 reps

## claude-v7 · rules changed mid-hackathon · branch `claude/v7-rules-update` (from v4)
made by:  Claude Code
evidence: Twin at 14:00: discount_policy max_pct 15 -> 10 (steps 5,10); FIB_600_2 55 -> 49 ("PROMO from 13:45 ... Answer to BlueWave", changed 12:39 UTC); "no other fees" contradicted the setup-fee fact (user)
change:   discount 5 or 10 % only, never above 10 (prompt + discount_pct description: the tool does not cap it); fees fact: monthly price is full, only one-off charge is the 1 Gb setup fee (49, waivable); cheaper-combo rule without hard-coded prices
result:   vs v4 on current catalog: public -302 (CI -2,017 .. +1,413), holdout -1,595 (CI -3,737 .. +547), mostly H-04 (mesh question, fixed in v8)

## claude-v6 · order on clear yes / last turn / one order · branch `claude/v6-last-turn-related-info` (from v4) · NOT recommended
made by:  Claude Code
evidence: probe Q-01 (buyer says yes and hangs up): order in the last agent turn counts (Northstar passed); a second recap after a yes loses the sale; team rule: two create_order = 0
change:   order in the same turn on a clear yes, last turn when buyer has to go, exactly one order; v6b: a question is never a yes; v6c: no hard-coded prices
result:   probe 3/3 sales, H-07 fixed, but holdout vs v4 on current catalog -1,639 (CI -3,103 .. -175): significant regression. Kept apart.

Scoring note: score.py now prices each measurement with the catalog and discount policy saved with it (catalog.json), because prices and rules changed during the day.

## claude-v4 confirmed · branch `claude/v4-english-cheaper-combo` (not merged, not deployed)
made by:  Claude Code
evidence: confirmation runs, scored with claude_eval/score.py (sale = one create_order + Northstar passed + covers needs + within budget + catalog price)
result:   public 20 tests, 5 reps: 6,216 -> 6,911 EUR per pass (+695, 95 % CI -479 .. +1,869, z 1.16), sales 49 -> 56 /100 · own holdout H-01..H-16, 3 reps each side: 4,527 -> 5,830 (+1,303, 95 % CI -27 .. +2,632, z 1.92), sales 20 -> 26 /48 · pooled 36 tests: +1,998 per pass, 95 % CI +223 .. +3,772, z 2.21 · 0 penalties, 0 double orders · largest drops P-016 -264, P-003 -183 (within noise). Recommend v4 as the candidate to merge; decision is the team's.

## claude-v5 · plan guide · HappyRobot branch `claude/v5-plan-guide` (from v4; not merged, not deployed)
made by:  Claude Code
evidence: catalog notes / extras fits (twin_data/) match buyer personas ("couple", "remote work", "family with teenagers")
change:   prompt section 2: persona -> plan guide with list prices (confirm with price_quote), extras only when asked
result:   6,318 EUR per pass (95 % CI 4,835 .. 7,801), 23/40 sales, 2 reps; vs baseline +102 (CI -1,593 .. +1,797). More sales, lower EUR (cheaper combos). Not better than v4.

## claude-v4 · English only, cheaper combo before discount · branch `claude/v4-english-cheaper-combo` (from v3)
made by:  Claude Code
evidence: v3 transcripts: agent switched to Spanish (P-013, P-020); P-020 (budget 54) refused 5 % + 12-month commitment while FIB_600_1 + LINE_30 = 50 covers the needs; P-002/P-013 lost on TV channel details the agent "could not confirm"
change:   "Always speak English"; over budget -> quote a cheaper no-commitment combination first; unknown details -> state what the catalog says, remind no commitment on base plans, ask for the decision
result:   6,932 EUR per pass (95 % CI 5,493 .. 8,372), 22/40 sales, 2 reps; vs baseline +716 (CI -941 .. +2,373). Best point estimate so far, not yet significant.

## claude-v3 · Nimbus facts from Twin `company_docs` · branch `claude/v3-company-facts` (from v2)
made by:  Claude Code
evidence: v2 P-016 lost on "taxes / price increase?" (agent had no facts); P-014 lost at first price objection (pays 12, agent ended the call)
change:   prompt "Nimbus facts" section copied from company_docs (no other fees, commitment only with discount, month 13 list price, setup fee waivable, free portability); price objection playbook (do not give up, discount last)
result:   6,764 EUR per pass (95 % CI 5,754 .. 7,773), 21/40, 2 reps; vs baseline +547 (CI -753 .. +1,848)

## claude-v2 · prompt rewrite bundle (plan items v2-v5) · branch `claude/v2-prompt-bundle` (from v1)
made by:  Claude Code
evidence: baseline prompt: "don't ask questions", "explain all benefits in detail", "about 50 euros", contradictory pressure rules; P-015 order on a question instead of a yes (Northstar failed)
change:   full prompt rewrite: needs first, short plain turns, one plan + exact quote, objections (price, email, conditions), recap + explicit yes before create_order; create_order.final_monthly_fee description = last quote
result:   6,601 EUR per pass (95 % CI 5,661 .. 7,541), 20/40, 2 reps; vs baseline +385 (CI -863 .. +1,632)

## claude-v1 · discount_pct always sent · committed on HappyRobot branch `claude/v1-discount-zero` (not merged, not deployed)
made by:  Claude Code (hand-driven, branch `claude-coach`)
evidence: `price_quote` SQL uses `COALESCE(discount_pct, discount_policy.max_pct)`: an empty discount silently gives 15 %. Twin `orders` shows orders at 20 % and 27.27 % off (> 15 % = -200 each). Baseline 100 runs (claude_eval/data/baseline): 6,216 EUR per pass, 95 % CI 5,396 .. 7,036, 49/100 sales, 0 penalties on the public set.
change:   prompt Phase 2 line -> "Use price_quote for every price you say, always with discount_pct set: 0 by default. Offer 5, 10 or 15% only if price is the real blocker and the customer accepts a 12-month commitment. Never more than 15%."; price_quote description + discount_pct description say "always set, 0 by default, only 5/10/15 with 12-month commitment, never above 15"; create_order discount_pct description "exactly as in the last price_quote (0 if none)". No names/parameters/SQL changed.
result:   public set 6,216 -> 6,278 EUR per pass over 5 reps each (diff +62, 95 % CI -1,140 .. +1,265): no measurable change on the public set, 51/100 sales, 0 penalties. Value is risk removal (penalties seen on own holdout H-10/H-11), not public EUR. Details: claude_eval/data/v1-discount-zero/summary.md

## v2 · HH:MM · deployed | rolled back
made by:  coach | hand
evidence: what you saw, and in which runs
change:   exactly what changed (prompt section, tool description, initial message)
result:   public set before -> after, over N runs · regressions, if any

## v1 · 10:00 · starting agent
result:   public set baseline, over N runs
