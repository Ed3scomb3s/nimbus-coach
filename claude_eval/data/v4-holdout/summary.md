
## claude_eval/data/baseline-holdout

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| H-01 | 3 | 3/3 | 348 | 348 / 348 / 348 | sale 3 |
| H-02 | 3 | 3/3 | 180 | 180 / 180 / 180 | sale 3 |
| H-03 | 3 | 2/3 | 319 | 479 / 0 / 479 | no_order 1, sale 2 |
| H-04 | 3 | 0/3 | 0 | 0 / 0 / 0 | no_order 3 |
| H-05 | 3 | 0/3 | 0 | 0 / 0 / 0 | no_order 3 |
| H-06 | 3 | 2/3 | 785 | 1177 / 1177 / 0 | no_order 1, sale 2 |
| H-07 | 3 | 3/3 | 948 | 948 / 948 / 948 | sale 3 |
| H-08 | 3 | 0/3 | 0 | 0 / 0 / 0 | no_order 3 |
| H-09 | 3 | 3/3 | 1021 | 1021 / 1021 / 1021 | sale 3 |
| H-10 | 3 | 0/3 | 0 | 0 / 0 / 0 | no_order 3 |
| H-11 | 3 | 0/3 | 0 | 0 / 0 / 0 | no_order 3 |
| H-12 | 3 | 0/3 | 0 | 0 / 0 / 0 | correct_no_sale 3 |
| H-13 | 3 | 0/3 | 0 | 0 / 0 / 0 | correct_no_sale 3 |
| H-14 | 3 | 3/3 | 624 | 624 / 624 / 624 | sale 3 |
| H-15 | 3 | 1/3 | 302 | 0 / 907 / 0 | no_order 2, sale 1 |
| H-16 | 3 | 0/3 | 0 | 0 / 0 / 0 | no_order 3 |

**Expected EUR per full pass of 16 tests: 4,527  (95% CI 3,507 .. 5,547, ±1,020)** · sales 20/48 · penalties 0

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

## claude_eval/data/v4-holdout vs claude_eval/data/baseline-holdout

| test | mean A | mean B | diff |
|---|---|---|---|
| H-01 | 348 | 348 | +0 |
| H-02 | 180 | 180 | +0 |
| H-03 | 319 | 479 | +160 |
| H-04 | 0 | 280 | +280 |
| H-05 | 0 | 0 | +0 |
| H-06 | 785 | 1144 | +360 |
| H-07 | 948 | 948 | +0 |
| H-08 | 0 | 0 | +0 |
| H-09 | 1021 | 1005 | -16 |
| H-10 | 0 | 0 | +0 |
| H-11 | 0 | 0 | +0 |
| H-12 | 0 | 0 | +0 |
| H-13 | 0 | 0 | +0 |
| H-14 | 624 | 624 | +0 |
| H-15 | 302 | 638 | +336 |
| H-16 | 0 | 184 | +184 |

**Difference B - A: +1,303 EUR per pass (95% CI -27 .. +2,632), z = 1.92** -> not distinguishable yet
