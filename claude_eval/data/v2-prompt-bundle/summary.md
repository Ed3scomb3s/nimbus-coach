
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v2-prompt-bundle

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-002 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-003 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-004 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-005 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-006 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-007 | 2 | 2/2 | 660 | 660 / 660 | sale 2 |
| P-008 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-009 | 2 | 1/2 | 408 | 0 / 816 | no_order 1, sale 1 |
| P-010 | 2 | 1/2 | 252 | 0 / 504 | no_order 1, sale 1 |
| P-011 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-012 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-013 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-014 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-015 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-016 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-017 | 2 | 2/2 | 1117 | 1117 / 1117 | sale 2 |
| P-018 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-019 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-020 | 2 | 2/2 | 648 | 648 / 648 | sale 2 |

**Expected EUR per full pass of 20 tests: 6,601  (95% CI 5,661 .. 7,541, ±940)** · sales 20/40 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v2-prompt-bundle vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/baseline

| test | mean A | mean B | diff |
|---|---|---|---|
| P-001 | 132 | 0 | -132 |
| P-002 | 0 | 0 | +0 |
| P-003 | 828 | 828 | -0 |
| P-004 | 72 | 180 | +108 |
| P-005 | 0 | 0 | +0 |
| P-006 | 139 | 348 | +209 |
| P-007 | 515 | 660 | +145 |
| P-008 | 159 | 0 | -159 |
| P-009 | 163 | 408 | +245 |
| P-010 | 101 | 252 | +151 |
| P-011 | 257 | 0 | -257 |
| P-012 | 331 | 828 | +497 |
| P-013 | 0 | 0 | +0 |
| P-014 | 108 | 0 | -108 |
| P-015 | 828 | 828 | +0 |
| P-016 | 396 | 0 | -396 |
| P-017 | 1078 | 1117 | +39 |
| P-018 | 504 | 504 | +0 |
| P-019 | 0 | 0 | +0 |
| P-020 | 605 | 648 | +43 |

**Difference B - A: +385 EUR per pass (95% CI -863 .. +1,632), z = 0.60** -> not distinguishable yet
