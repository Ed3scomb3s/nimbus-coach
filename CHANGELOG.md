# CHANGELOG · Team <name>

One entry per change your coach deployed or rolled back, newest first. Judges read this for the coach-loop mark (25%).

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
