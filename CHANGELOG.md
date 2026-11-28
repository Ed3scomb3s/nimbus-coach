# CHANGELOG · Team <name>

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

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
