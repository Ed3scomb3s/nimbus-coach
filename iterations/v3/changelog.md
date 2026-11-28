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
