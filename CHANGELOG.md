# CHANGELOG · Team 02

One entry per candidate the coach tried, newest first, written by `coach/loop.py`. The merged candidate of a round gets the full entry (evidence counted with run ids, the exact change, EUR and scorecard before -> after over N runs, regressions); the others get two lines with the reason; experiment rounds also get the answer to their question. Diffs and score tables with run ids are in `iterations/vN/`.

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
