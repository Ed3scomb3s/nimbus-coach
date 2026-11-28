
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v6-holdout

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| H-01 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| H-02 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| H-03 | 2 | 2/2 | 479 | 479 / 479 | sale 2 |
| H-04 | 2 | 1/2 | 420 | 840 / 0 | price_mismatch 1, sale 1 |
| H-05 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-06 | 2 | 1/2 | 564 | 1128 / 0 | no_order 1, sale 1 |
| H-07 | 2 | 0/2 | 0 | 0 / 0 | northstar_failed 2 |
| H-08 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-09 | 2 | 2/2 | 996 | 972 / 1021 | sale 2 |
| H-10 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-11 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-12 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| H-13 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| H-14 | 2 | 2/2 | 624 | 624 / 624 | sale 2 |
| H-15 | 2 | 2/2 | 932 | 958 / 907 | sale 2 |
| H-16 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |

**Expected EUR per full pass of 16 tests: 4,544  (95% CI 3,164 .. 5,924, ±1,380)** · sales 14/32 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v6-holdout vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v4-holdout

| test | mean A | mean B | diff |
|---|---|---|---|
| H-01 | 348 | 348 | +0 |
| H-02 | 180 | 180 | +0 |
| H-03 | 479 | 479 | +0 |
| H-04 | 280 | 420 | +140 |
| H-05 | 0 | 0 | +0 |
| H-06 | 1144 | 564 | -580 |
| H-07 | 948 | 0 | -948 |
| H-08 | 0 | 0 | +0 |
| H-09 | 1005 | 996 | -8 |
| H-10 | 0 | 0 | +0 |
| H-11 | 0 | 0 | +0 |
| H-12 | 0 | 0 | +0 |
| H-13 | 0 | 0 | +0 |
| H-14 | 624 | 624 | +0 |
| H-15 | 638 | 932 | +294 |
| H-16 | 184 | 0 | -184 |

**Difference B - A: -1,286 EUR per pass (95% CI -2,909 .. +336), z = -1.55** -> not distinguishable yet
