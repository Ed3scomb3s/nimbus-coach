
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v7-public

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 2 | 1/2 | 174 | 348 / 0 | no_order 1, sale 1 |
| P-002 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-003 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-004 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-005 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-006 | 2 | 1/2 | 174 | 0 / 348 | no_order 1, sale 1 |
| P-007 | 2 | 2/2 | 588 | 588 / 588 | sale 2 |
| P-008 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-009 | 2 | 2/2 | 744 | 744 / 744 | sale 2 |
| P-010 | 2 | 1/2 | 252 | 0 / 504 | no_order 1, sale 1 |
| P-011 | 2 | 1/2 | 222 | 444 / 0 | no_order 1, sale 1 |
| P-012 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-013 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-014 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-015 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-016 | 2 | 1/2 | 294 | 0 / 588 | no_order 1, sale 1 |
| P-017 | 2 | 2/2 | 1117 | 1117 / 1117 | sale 2 |
| P-018 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-019 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-020 | 2 | 2/2 | 588 | 588 / 588 | sale 2 |

**Expected EUR per full pass of 20 tests: 6,493  (95% CI 5,494 .. 7,492, ±999)** · sales 21/40 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v7-public vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v4-public-newprice

| test | mean A | mean B | diff |
|---|---|---|---|
| P-001 | 174 | 174 | +0 |
| P-002 | 0 | 0 | +0 |
| P-003 | 836 | 0 | -836 |
| P-004 | 180 | 180 | +0 |
| P-005 | 0 | 0 | +0 |
| P-006 | 174 | 174 | +0 |
| P-007 | 588 | 588 | +0 |
| P-008 | 0 | 0 | +0 |
| P-009 | 372 | 744 | +372 |
| P-010 | 504 | 252 | -252 |
| P-011 | 222 | 222 | +0 |
| P-012 | 414 | 828 | +414 |
| P-013 | 0 | 0 | +0 |
| P-014 | 0 | 0 | +0 |
| P-015 | 828 | 828 | +0 |
| P-016 | 294 | 294 | +0 |
| P-017 | 1117 | 1117 | +0 |
| P-018 | 504 | 504 | +0 |
| P-019 | 0 | 0 | +0 |
| P-020 | 588 | 588 | +0 |

**Difference B - A: -302 EUR per pass (95% CI -2,017 .. +1,413), z = -0.34** -> not distinguishable yet
