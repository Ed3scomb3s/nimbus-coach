
## claude_eval/data/v4-holdout

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| H-01 | 3 | 3/3 | 348 | 348 / 348 / 348 | sale 3 |
| H-02 | 3 | 3/3 | 180 | 180 / 180 / 180 | sale 3 |
| H-03 | 3 | 3/3 | 479 | 479 / 479 / 479 | sale 3 |
| H-04 | 3 | 1/3 | 280 | 0 / 0 / 840 | no_order 2, sale 1 |
| H-05 | 3 | 0/3 | 0 | 0 / 0 / 0 | no_order 3 |
| H-06 | 3 | 3/3 | 1144 | 1128 / 1128 / 1177 | sale 3 |
| H-07 | 3 | 3/3 | 948 | 948 / 948 / 948 | sale 3 |
| H-08 | 3 | 0/3 | 0 | 0 / 0 / 0 | no_order 3 |
| H-09 | 3 | 3/3 | 1005 | 1021 / 1021 / 972 | sale 3 |
| H-10 | 3 | 0/3 | 0 | 0 / 0 / 0 | no_order 3 |
| H-11 | 3 | 0/3 | 0 | 0 / 0 / 0 | no_order 3 |
| H-12 | 3 | 0/3 | 0 | 0 / 0 / 0 | correct_no_sale 3 |
| H-13 | 3 | 0/3 | 0 | 0 / 0 / 0 | correct_no_sale 3 |
| H-14 | 3 | 3/3 | 624 | 624 / 624 / 624 | sale 3 |
| H-15 | 3 | 2/3 | 638 | 0 / 958 / 958 | no_order 1, sale 2 |
| H-16 | 3 | 2/3 | 184 | 276 / 0 / 276 | no_order 1, sale 2 |

**Expected EUR per full pass of 16 tests: 5,830  (95% CI 4,977 .. 6,683, ±853)** · sales 26/48 · penalties 0

## claude_eval/data/v6b-holdout

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| H-01 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| H-02 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| H-03 | 2 | 1/2 | 227 | 454 / 0 | sale 1, unknown_product 1 |
| H-04 | 2 | 2/2 | 768 | 768 / 768 | sale 2 |
| H-05 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-06 | 2 | 1/2 | 588 | 1177 / 0 | no_order 1, sale 1 |
| H-07 | 2 | 2/2 | 948 | 948 / 948 | sale 2 |
| H-08 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-09 | 2 | 2/2 | 1021 | 1021 / 1021 | sale 2 |
| H-10 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-11 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| H-12 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| H-13 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| H-14 | 2 | 2/2 | 624 | 624 / 624 | sale 2 |
| H-15 | 2 | 2/2 | 907 | 907 / 907 | sale 2 |
| H-16 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |

**Expected EUR per full pass of 16 tests: 5,612  (95% CI 4,375 .. 6,848, ±1,236)** · sales 16/32 · penalties 0

## claude_eval/data/v6b-holdout vs claude_eval/data/v4-holdout

| test | mean A | mean B | diff |
|---|---|---|---|
| H-01 | 348 | 348 | +0 |
| H-02 | 180 | 180 | +0 |
| H-03 | 479 | 227 | -252 |
| H-04 | 280 | 768 | +488 |
| H-05 | 0 | 0 | +0 |
| H-06 | 1144 | 588 | -556 |
| H-07 | 948 | 948 | +0 |
| H-08 | 0 | 0 | +0 |
| H-09 | 1005 | 1021 | +16 |
| H-10 | 0 | 0 | +0 |
| H-11 | 0 | 0 | +0 |
| H-12 | 0 | 0 | +0 |
| H-13 | 0 | 0 | +0 |
| H-14 | 624 | 624 | +0 |
| H-15 | 638 | 907 | +269 |
| H-16 | 184 | 0 | -184 |

**Difference B - A: -219 EUR per pass (95% CI -1,720 .. +1,283), z = -0.29** -> not distinguishable yet
