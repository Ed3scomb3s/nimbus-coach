
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v8-public

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-002 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-003 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-004 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-005 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-006 | 2 | 1/2 | 174 | 0 / 348 | no_order 1, sale 1 |
| P-007 | 2 | 2/2 | 588 | 588 / 588 | sale 2 |
| P-008 | 2 | 1/2 | 414 | 828 / 0 | no_order 1, sale 1 |
| P-009 | 2 | 2/2 | 744 | 744 / 744 | sale 2 |
| P-010 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-011 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-012 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-013 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-014 | 2 | 1/2 | 90 | 0 / 180 | no_order 1, sale 1 |
| P-015 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-016 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-017 | 2 | 2/2 | 1117 | 1117 / 1117 | sale 2 |
| P-018 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-019 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-020 | 2 | 1/2 | 294 | 0 / 588 | northstar_failed 1, sale 1 |

**Expected EUR per full pass of 20 tests: 6,937  (95% CI 5,870 .. 8,004, ±1,067)** · sales 22/40 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v8-public vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v4-public-newprice

| test | mean A | mean B | diff |
|---|---|---|---|
| P-001 | 174 | 348 | +174 |
| P-002 | 0 | 0 | +0 |
| P-003 | 836 | 828 | -8 |
| P-004 | 180 | 180 | +0 |
| P-005 | 0 | 0 | +0 |
| P-006 | 174 | 174 | +0 |
| P-007 | 588 | 588 | +0 |
| P-008 | 0 | 414 | +414 |
| P-009 | 372 | 744 | +372 |
| P-010 | 504 | 0 | -504 |
| P-011 | 222 | 0 | -222 |
| P-012 | 414 | 828 | +414 |
| P-013 | 0 | 0 | +0 |
| P-014 | 0 | 90 | +90 |
| P-015 | 828 | 828 | +0 |
| P-016 | 294 | 0 | -294 |
| P-017 | 1117 | 1117 | +0 |
| P-018 | 504 | 504 | +0 |
| P-019 | 0 | 0 | +0 |
| P-020 | 588 | 294 | -294 |

**Difference B - A: +142 EUR per pass (95% CI -1,613 .. +1,898), z = 0.16** -> not distinguishable yet
