
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v7-holdout

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| H-01 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| H-02 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| H-03 | 2 | 2/2 | 479 | 479 / 479 | sale 2 |
| H-04 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-05 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-06 | 2 | 1/2 | 588 | 1177 / 0 | no_order 1, sale 1 |
| H-07 | 2 | 2/2 | 948 | 948 / 948 | sale 2 |
| H-08 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-09 | 2 | 1/2 | 510 | 0 / 1021 | no_order 1, sale 1 |
| H-10 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-11 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-12 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| H-13 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| H-14 | 2 | 2/2 | 624 | 624 / 624 | sale 2 |
| H-15 | 2 | 1/2 | 479 | 958 / 0 | no_order 1, sale 1 |
| H-16 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |

**Expected EUR per full pass of 16 tests: 4,157  (95% CI 2,364 .. 5,949, ±1,792)** · sales 13/32 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v7-holdout vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v4-holdout-newprice

| test | mean A | mean B | diff |
|---|---|---|---|
| H-01 | 348 | 348 | +0 |
| H-02 | 180 | 180 | +0 |
| H-03 | 466 | 479 | +13 |
| H-04 | 768 | 0 | -768 |
| H-05 | 0 | 0 | +0 |
| H-06 | 588 | 588 | +0 |
| H-07 | 948 | 948 | +0 |
| H-08 | 0 | 0 | +0 |
| H-09 | 996 | 510 | -486 |
| H-10 | 0 | 0 | +0 |
| H-11 | 250 | 0 | -250 |
| H-12 | 0 | 0 | +0 |
| H-13 | 0 | 0 | +0 |
| H-14 | 624 | 624 | +0 |
| H-15 | 932 | 479 | -454 |
| H-16 | 0 | 0 | +0 |

**Difference B - A: -1,945 EUR per pass (95% CI -4,133 .. +243), z = -1.74** -> not distinguishable yet
