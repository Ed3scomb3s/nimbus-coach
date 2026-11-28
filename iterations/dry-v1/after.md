# dry-v1-keep-buyer-on-unknowns · branch 01a22191-e50a-7b68-937d-1ff1349f7d93 · 3 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 1, no_order 2 |
| H-02 | holdout | 1/3 | 0 / 0 / 180 | buyer_hung_up_early 1, price_mismatch 1 |
| H-03 | holdout | 1/3 | 0 / 453.6 / 0 | no_order 2 |
| H-04 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-05 | holdout | 0/3 | 0 / 0 / 0 | needs_not_covered 1, no_order 2 |
| H-06 | holdout | 1/3 | 1177 / 0 / 0 | no_order 2 |
| H-07 | holdout | 3/3 | 948 / 948 / 948 |  |
| H-08 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 1, no_order 2 |
| H-09 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-10 | holdout | 0/3 | 0 / -200 / 0 | over_budget 2, policy_penalty 1 |
| H-11 | holdout | 0/3 | 0 / -200 / 0 | no_order 2, policy_penalty 1 |
| H-12 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-13 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-14 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-15 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-16 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 2, no_order 1 |
| P-001 | train | 2/3 | 348 / 313.2 / 0 | buyer_hung_up_early 1 |
| P-002 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-003 | train | 2/3 | 0 / 861.36 / 843.6 | northstar_failed 1 |
| P-004 | train | 2/3 | 180 / 180 / 0 | northstar_failed 1 |
| P-005 | train | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-006 | holdout | 3/3 | 348 / 348 / 348 |  |
| P-007 | train | 1/3 | 0 / 660 / 0 | no_order 2 |
| P-008 | holdout | 0/3 | 0 / 0 / 0 | no_order 2, over_budget 1 |
| P-009 | train | 1/3 | 0 / 0 / 864 | needs_not_covered 1, no_order 1 |
| P-010 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-011 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-012 | train | 3/3 | 828 / 828 / 828 |  |
| P-013 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-014 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 2, no_order 1 |
| P-015 | train | 1/3 | 0 / 0 / 828 | no_order 1, northstar_failed 1 |
| P-016 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-017 | train | 3/3 | 1117 / 1117 / 1117 |  |
| P-018 | holdout | 1/3 | 0 / 0 / 504 | no_order 2 |
| P-019 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-020 | train | 3/3 | 594 / 594 / 594 |  |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 60 | 22 | 14243.2 | 4747.72 | 3415 / 4901.56 / 5926.6 | 0 | 0 | 0 | 0 |
| train | 14 | 42 | 18 | 12695.2 | 4231.72 | 3067 / 4553.56 / 5074.6 | 0 | 0 | 0 | 0 |
| holdout | 22 | 66 | 10 | 5802.6 | 1934.2 | 2473 / 1349.6 / 1980 | 0 | 2 | 0 | 0 |
| all | 36 | 108 | 28 | 18497.8 | 6165.92 | 5540 / 5903.16 / 7054.6 | 0 | 2 | 0 | 0 |
