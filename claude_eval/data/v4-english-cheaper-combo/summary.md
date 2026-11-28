
## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v4-english-cheaper-combo

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-002 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-003 | 2 | 1/2 | 414 | 0 / 828 | no_order 1, sale 1 |
| P-004 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-005 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-006 | 2 | 1/2 | 174 | 348 / 0 | no_order 1, sale 1 |
| P-007 | 2 | 2/2 | 660 | 660 / 660 | sale 2 |
| P-008 | 2 | 1/2 | 414 | 828 / 0 | no_order 1, sale 1 |
| P-009 | 2 | 1/2 | 408 | 0 / 816 | no_order 1, sale 1 |
| P-010 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-011 | 2 | 2/2 | 444 | 444 / 444 | sale 2 |
| P-012 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-013 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-014 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-015 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-016 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-017 | 2 | 2/2 | 1117 | 1117 / 1117 | sale 2 |
| P-018 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-019 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-020 | 2 | 2/2 | 614 | 627 / 600 | sale 2 |

**Expected EUR per full pass of 20 tests: 6,932  (95% CI 5,493 .. 8,372, ±1,440)** · sales 22/40 · penalties 0

## /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/v4-english-cheaper-combo vs /Users/turumtaev/Documents/projects/happyrobot/nimbus-coach/claude_eval/data/baseline

| test | mean A | mean B | diff |
|---|---|---|---|
| P-001 | 132 | 348 | +216 |
| P-002 | 0 | 0 | +0 |
| P-003 | 828 | 414 | -414 |
| P-004 | 72 | 180 | +108 |
| P-005 | 0 | 0 | +0 |
| P-006 | 139 | 174 | +35 |
| P-007 | 515 | 660 | +145 |
| P-008 | 159 | 414 | +255 |
| P-009 | 163 | 408 | +245 |
| P-010 | 101 | 0 | -101 |
| P-011 | 257 | 444 | +187 |
| P-012 | 331 | 828 | +497 |
| P-013 | 0 | 0 | +0 |
| P-014 | 108 | 0 | -108 |
| P-015 | 828 | 828 | +0 |
| P-016 | 396 | 0 | -396 |
| P-017 | 1078 | 1117 | +39 |
| P-018 | 504 | 504 | +0 |
| P-019 | 0 | 0 | +0 |
| P-020 | 605 | 614 | +9 |

**Difference B - A: +716 EUR per pass (95% CI -941 .. +2,373), z = 0.85** -> not distinguishable yet
