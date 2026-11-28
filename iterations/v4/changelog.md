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
