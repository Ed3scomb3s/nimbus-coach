
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v5-plan-guide

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-002 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-003 | 2 | 1/2 | 414 | 828 / 0 | no_order 1, sale 1 |
| P-004 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-005 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-006 | 2 | 1/2 | 174 | 348 / 0 | no_order 1, sale 1 |
| P-007 | 2 | 2/2 | 630 | 660 / 600 | sale 2 |
| P-008 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-009 | 2 | 0/2 | 0 | 0 / 0 | no_order 1, price_mismatch 1 |
| P-010 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-011 | 2 | 2/2 | 444 | 444 / 444 | sale 2 |
| P-012 | 2 | 1/2 | 414 | 828 / 0 | no_order 1, sale 1 |
| P-013 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-014 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-015 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-016 | 2 | 1/2 | 330 | 660 / 0 | no_order 1, sale 1 |
| P-017 | 2 | 2/2 | 1068 | 1068 / 1068 | sale 2 |
| P-018 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-019 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-020 | 2 | 1/2 | 300 | 0 / 600 | no_order 1, sale 1 |

**Expected EUR per full pass of 20 tests: 6,318  (95% CI 4,835 .. 7,801, ±1,483)** · sales 23/40 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v5-plan-guide vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/baseline

| test | mean A | mean B | diff |
|---|---|---|---|
| P-001 | 132 | 348 | +216 |
| P-002 | 0 | 0 | +0 |
| P-003 | 828 | 414 | -414 |
| P-004 | 72 | 180 | +108 |
| P-005 | 0 | 0 | +0 |
| P-006 | 139 | 174 | +35 |
| P-007 | 515 | 630 | +115 |
| P-008 | 159 | 0 | -159 |
| P-009 | 163 | 0 | -163 |
| P-010 | 101 | 504 | +403 |
| P-011 | 257 | 444 | +187 |
| P-012 | 331 | 414 | +83 |
| P-013 | 0 | 0 | +0 |
| P-014 | 108 | 180 | +72 |
| P-015 | 828 | 828 | +0 |
| P-016 | 396 | 330 | -66 |
| P-017 | 1078 | 1068 | -10 |
| P-018 | 504 | 504 | +0 |
| P-019 | 0 | 0 | +0 |
| P-020 | 605 | 300 | -305 |

**Difference B - A: +102 EUR per pass (95% CI -1,593 .. +1,797), z = 0.12** -> not distinguishable yet
