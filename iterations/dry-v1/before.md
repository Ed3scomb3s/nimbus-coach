# baseline · branch development-branch · 3 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 1, no_order 2 |
| H-02 | holdout | 1/3 | 0 / 0 / 180 | price_mismatch 2 |
| H-03 | holdout | 1/3 | 0 / 0 / 453.6 | no_order 2 |
| H-04 | holdout | 1/3 | 0 / 840 / 0 | no_order 2 |
| H-05 | holdout | 1/3 | 745.2 / 0 / 0 | needs_not_covered 1, northstar_failed 1 |
| H-06 | holdout | 1/3 | 1177 / 0 / 0 | no_order 2 |
| H-07 | holdout | 2/3 | 948 / 0 / 948 | no_order 1 |
| H-08 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-09 | holdout | 1/3 | 0 / 0 / 1021 | no_order 2 |
| H-10 | holdout | 0/3 | -200 / -200 / -200 | policy_penalty 3 |
| H-11 | holdout | 0/3 | 0 / -200 / -200 | no_order 1, policy_penalty 2 |
| H-12 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-13 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-14 | holdout | 2/3 | 624 / 624 / 0 | northstar_failed 1 |
| H-15 | holdout | 2/3 | 907.2 / 907.2 / 0 | no_order 1 |
| H-16 | holdout | 1/3 | 0 / 0 / 276 | buyer_hung_up_early 1, no_order 1 |
| P-001 | train | 1/3 | 0 / 348 / 0 | buyer_hung_up_early 2 |
| P-002 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-003 | train | 2/3 | 0 / 754.8 / 799.2 | over_budget 1 |
| P-004 | train | 2/3 | 0 / 180 / 180 | no_order 1 |
| P-005 | train | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-006 | holdout | 3/3 | 348 / 313.2 / 348 |  |
| P-007 | train | 3/3 | 660 / 660 / 594 |  |
| P-008 | holdout | 1/3 | 0 / 0 / 877 | no_order 2 |
| P-009 | train | 2/3 | 816 / 816 / 0 | no_order 1 |
| P-010 | train | 3/3 | 504 / 504 / 504 |  |
| P-011 | holdout | 1/3 | 428.4 / 0 / 0 | no_order 2 |
| P-012 | train | 2/3 | 828 / 828 / 0 | no_order 1 |
| P-013 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-014 | holdout | 0/3 | -200 / 0 / 0 | no_order 2, policy_penalty 1 |
| P-015 | train | 2/3 | 828 / 828 / 0 | no_order 1 |
| P-016 | train | 0/3 | 0 / 0 / 0 | no_order 2, northstar_failed 1 |
| P-017 | train | 3/3 | 1068 / 1068 / 1068 |  |
| P-018 | holdout | 1/3 | 504 / 0 / 0 | price_mismatch 2 |
| P-019 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-020 | train | 3/3 | 594 / 594 / 627 |  |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 60 | 29 | 18269.6 | 6089.87 | 6378.4 / 6894 / 4997.2 | 0 | 1 | 0 | 0 |
| train | 14 | 42 | 23 | 15651 | 5217 | 5298 / 6580.8 / 3772.2 | 0 | 0 | 0 | 0 |
| holdout | 22 | 66 | 19 | 11269.8 | 3756.6 | 5281.8 / 2284.4 / 3703.6 | 0 | 6 | 0 | 0 |
| all | 36 | 108 | 42 | 26920.8 | 8973.6 | 10579.8 / 8865.2 / 7475.8 | 0 | 6 | 0 | 0 |
