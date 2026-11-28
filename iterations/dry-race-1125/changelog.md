## dry-v2 · 11:30 · dry run: would merge
made by:  coach (round dry-v2, best of 3 candidates)
evidence: h_discount passes in only 74% of runs, and the price_quote description gives no discount rule while Phase 2 says 'give them the best possible price'. In P-003 r1 the buyer said twice that 74 EUR/month was over their limit. Pablo never tried a 5, 10 or 15% step, and the run was lost as over_budget, although the same buyer accepted a discounted price in P-003 r2. P-003 r1 also waived the 49 EUR setup fee before the buyer objected to it. In P-003 r2 Pablo jumped straight to 15% plus the setup waiver instead of the smallest step that fits, which lowered the sale's value (754.8 EUR).
change:   tool description of price_quote: price_quote description now holds the discount rule: start at 0%, and only after an over-budget objection try 5, 10 or 15%, the smallest that fits. The setup fee is waived only if the buyer objects to it. (full text in iterations/dry-v2/)
result:   public set public: 29/60 sales, 6090 EUR per rep (6378.4 / 6894 / 4997.2) -> public: 27/60 sales, 6536 EUR per rep (6988.4 / 6751.6 / 5866.6) · check: 19/63 sales, 3757 EUR per rep (5281.8 / 2284.4 / 3703.6) -> check: 15/63 sales, 3886 EUR per rep (4822.4 / 2904 / 3932.6) · over 3 runs per test on 35 buyers
scorecard: a_intro 100% -> 100%, b_needs_first 4% -> 2%, c_short_turns 35% -> 42%, d_quoted_prices 36% -> 52%, e_terms_fact 68% -> 66%, f_asks_decision 78% -> 80%, g_clean_order 87% -> 74%, h_discount 65% -> 92%, x_no_push_after_no 95% -> 97%
regressions: H-02 60 -> 0, H-03 151 -> 0, H-04 280 -> 0, H-15 605 -> 319, H-16 92 -> 0, P-001 116 -> 0, P-004 120 -> 60, P-006 336 -> 232, P-007 638 -> 429, P-010 504 -> 336, P-011 143 -> 0, P-015 552 -> 276, P-020 605 -> 418 · decision: h_discount 65% -> 92% (84 answered); race EUR per rep 8974 -> 9438 (SE 1102); check EUR per rep 3757 -> 3886 (SE 1028)

## dry-v2a · 11:30 · out in heat 1: prompt section 'Nimbus terms': New 57-word 'Nimbus terms' section taken from the company facts: commitment only with a discount, discount length, no other fees, setup fee waivable, 48-hour install, free portability.
why: heat 1: g_clean_order fell 100% -> 62%

## dry-v2b · 11:30 · out in heat 1: prompt section 'Phase 1 · Opening and offer': Phase 1 rewritten: ask about needs (people, lines, speed, TV, current bill) before any offer, then recommend one fitting plan. The 'no questions, pitch the best plan', '50 euros' and 'explain every benefit' lines are removed.
why: heat 1: d_quoted_prices fell 68% -> 8%
