# baseline · branch development-branch · 3 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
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
| holdout | 6 | 18 | 6 | 2618.6 | 872.87 | 1080.4 / 313.2 / 1225 | 0 | 1 | 0 | 0 |
| all | 20 | 60 | 29 | 18269.6 | 6089.87 | 6378.4 / 6894 / 4997.2 | 0 | 1 | 0 | 0 |
