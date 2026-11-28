
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v6-public

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-002 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-003 | 2 | 1/2 | 414 | 828 / 0 | no_order 1, sale 1 |
| P-004 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-005 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-006 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-007 | 2 | 2/2 | 660 | 660 / 660 | sale 2 |
| P-008 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-009 | 2 | 1/2 | 408 | 0 / 816 | price_mismatch 1, sale 1 |
| P-010 | 2 | 1/2 | 252 | 504 / 0 | no_order 1, sale 1 |
| P-011 | 2 | 2/2 | 444 | 444 / 444 | sale 2 |
| P-012 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-013 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-014 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-015 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-016 | 2 | 1/2 | 330 | 0 / 660 | no_order 1, sale 1 |
| P-017 | 2 | 2/2 | 1068 | 1068 / 1068 | sale 2 |
| P-018 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-019 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-020 | 2 | 1/2 | 300 | 600 / 0 | price_mismatch 1, sale 1 |

**Expected EUR per full pass of 20 tests: 6,912  (95% CI 5,393 .. 8,431, ±1,519)** · sales 23/40 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v6-public vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v4-public-r5

| test | mean A | mean B | diff |
|---|---|---|---|
| P-001 | 348 | 348 | +0 |
| P-002 | 0 | 0 | +0 |
| P-003 | 646 | 414 | -232 |
| P-004 | 180 | 180 | +0 |
| P-005 | 0 | 0 | +0 |
| P-006 | 209 | 348 | +139 |
| P-007 | 660 | 660 | +0 |
| P-008 | 166 | 0 | -166 |
| P-009 | 326 | 408 | +82 |
| P-010 | 302 | 252 | -50 |
| P-011 | 355 | 444 | +89 |
| P-012 | 662 | 828 | +166 |
| P-013 | 0 | 0 | +0 |
| P-014 | 0 | 0 | +0 |
| P-015 | 828 | 828 | +0 |
| P-016 | 132 | 330 | +198 |
| P-017 | 1107 | 1068 | -39 |
| P-018 | 504 | 504 | +0 |
| P-019 | 0 | 0 | +0 |
| P-020 | 485 | 300 | -185 |

**Difference B - A: +1 EUR per pass (95% CI -1,735 .. +1,736), z = 0.00** -> not distinguishable yet
