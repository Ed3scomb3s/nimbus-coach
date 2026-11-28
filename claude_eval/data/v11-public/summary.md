
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v11-public

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-002 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-003 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-004 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-005 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-006 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-007 | 2 | 2/2 | 588 | 588 / 588 | sale 2 |
| P-008 | 2 | 1/2 | 414 | 0 / 828 | no_order 1, sale 1 |
| P-009 | 2 | 2/2 | 744 | 744 / 744 | sale 2 |
| P-010 | 2 | 1/2 | 252 | 0 / 504 | no_order 1, sale 1 |
| P-011 | 2 | 2/2 | 444 | 444 / 444 | sale 2 |
| P-012 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-013 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-014 | 2 | 1/2 | 90 | 180 / 0 | no_order 1, sale 1 |
| P-015 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-016 | 2 | 2/2 | 573 | 588 / 559 | sale 2 |
| P-017 | 2 | 2/2 | 1117 | 1117 / 1117 | sale 2 |
| P-018 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-019 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-020 | 2 | 2/2 | 588 | 588 / 588 | sale 2 |

**Expected EUR per full pass of 20 tests: 8,674  (95% CI 7,708 .. 9,641, ±967)** · sales 29/40 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v11-public vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v9-public

| test | mean A | mean B | diff |
|---|---|---|---|
| P-001 | 348 | 348 | +0 |
| P-002 | 618 | 0 | -618 |
| P-003 | 414 | 828 | +414 |
| P-004 | 180 | 180 | +0 |
| P-005 | 0 | 0 | +0 |
| P-006 | 348 | 348 | +0 |
| P-007 | 588 | 588 | +0 |
| P-008 | 414 | 414 | +0 |
| P-009 | 744 | 744 | +0 |
| P-010 | 504 | 252 | -252 |
| P-011 | 222 | 444 | +222 |
| P-012 | 828 | 828 | +0 |
| P-013 | 0 | 0 | +0 |
| P-014 | 0 | 90 | +90 |
| P-015 | 828 | 828 | +0 |
| P-016 | 294 | 573 | +279 |
| P-017 | 1117 | 1117 | +0 |
| P-018 | 504 | 504 | +0 |
| P-019 | 0 | 0 | +0 |
| P-020 | 294 | 588 | +294 |

**Difference B - A: +429 EUR per pass (95% CI -1,710 .. +2,568), z = 0.39** -> not distinguishable yet
