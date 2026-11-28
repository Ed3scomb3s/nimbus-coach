
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v8-holdout

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| H-01 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| H-02 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| H-03 | 2 | 2/2 | 479 | 479 / 479 | sale 2 |
| H-04 | 2 | 2/2 | 768 | 768 / 768 | sale 2 |
| H-05 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-06 | 2 | 2/2 | 1177 | 1177 / 1177 | sale 2 |
| H-07 | 2 | 2/2 | 948 | 948 / 948 | sale 2 |
| H-08 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-09 | 2 | 2/2 | 1021 | 1021 / 1021 | sale 2 |
| H-10 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-11 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-12 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| H-13 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| H-14 | 2 | 2/2 | 624 | 624 / 624 | sale 2 |
| H-15 | 2 | 2/2 | 932 | 958 / 907 | sale 2 |
| H-16 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |

**Expected EUR per full pass of 16 tests: 6,477  (95% CI 6,428 .. 6,527, ±49)** · sales 18/32 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v8-holdout vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v4-holdout-newprice

| test | mean A | mean B | diff |
|---|---|---|---|
| H-01 | 348 | 348 | +0 |
| H-02 | 180 | 180 | +0 |
| H-03 | 466 | 479 | +13 |
| H-04 | 768 | 768 | +0 |
| H-05 | 0 | 0 | +0 |
| H-06 | 588 | 1177 | +588 |
| H-07 | 948 | 948 | +0 |
| H-08 | 0 | 0 | +0 |
| H-09 | 996 | 1021 | +24 |
| H-10 | 0 | 0 | +0 |
| H-11 | -100 | 0 | +100 |
| H-12 | 0 | 0 | +0 |
| H-13 | 0 | 0 | +0 |
| H-14 | 624 | 624 | +0 |
| H-15 | 932 | 932 | +0 |
| H-16 | 0 | 0 | +0 |

**Difference B - A: +726 EUR per pass (95% CI -448 .. +1,899), z = 1.21** -> not distinguishable yet
