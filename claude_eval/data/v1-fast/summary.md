
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v1-fast

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 2 | 1/2 | 174 | 348 / 0 | no_order 1, sale 1 |
| P-002 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-003 | 2 | 2/2 | 814 | 799 / 828 | sale 2 |
| P-004 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-005 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-006 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-007 | 2 | 2/2 | 660 | 660 / 660 | sale 2 |
| P-008 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-009 | 2 | 2/2 | 816 | 816 / 816 | sale 2 |
| P-010 | 2 | 1/2 | 252 | 0 / 504 | no_order 1, sale 1 |
| P-011 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-012 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-013 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-014 | 2 | 1/2 | 90 | 0 / 180 | no_order 1, sale 1 |
| P-015 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-016 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-017 | 2 | 2/2 | 1068 | 1068 / 1068 | sale 2 |
| P-018 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-019 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-020 | 2 | 2/2 | 578 | 561 / 594 | sale 2 |

**Expected EUR per full pass of 20 tests: 7,139  (95% CI 6,512 .. 7,766, ±627)** · sales 23/40 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v1-fast vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/baseline

| test | mean A | mean B | diff |
|---|---|---|---|
| P-001 | 132 | 174 | +42 |
| P-002 | 0 | 0 | +0 |
| P-003 | 828 | 814 | -15 |
| P-004 | 72 | 180 | +108 |
| P-005 | 0 | 0 | +0 |
| P-006 | 139 | 348 | +209 |
| P-007 | 515 | 660 | +145 |
| P-008 | 159 | 0 | -159 |
| P-009 | 163 | 816 | +653 |
| P-010 | 101 | 252 | +151 |
| P-011 | 257 | 0 | -257 |
| P-012 | 331 | 828 | +497 |
| P-013 | 0 | 0 | +0 |
| P-014 | 108 | 90 | -18 |
| P-015 | 828 | 828 | +0 |
| P-016 | 396 | 0 | -396 |
| P-017 | 1078 | 1068 | -10 |
| P-018 | 504 | 504 | +0 |
| P-019 | 0 | 0 | +0 |
| P-020 | 605 | 578 | -27 |

**Difference B - A: +923 EUR per pass (95% CI -109 .. +1,955), z = 1.75** -> not distinguishable yet
