
## claude_eval/data/baseline

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 5 | 2/5 | 132 | 348 / 0 / 0 / 0 / 313 | no_order 3, sale 2 |
| P-002 | 5 | 0/5 | 0 | 0 / 0 / 0 / 0 / 0 | no_order 5 |
| P-003 | 5 | 5/5 | 828 | 799 / 828 / 844 / 828 / 844 | sale 5 |
| P-004 | 5 | 2/5 | 72 | 180 / 0 / 180 / 0 / 0 | no_order 1, northstar_failed 2, sale 2 |
| P-005 | 5 | 0/5 | 0 | 0 / 0 / 0 / 0 / 0 | correct_no_sale 5 |
| P-006 | 5 | 2/5 | 139 | 0 / 348 / 0 / 348 / 0 | no_order 3, sale 2 |
| P-007 | 5 | 4/5 | 515 | 660 / 594 / 660 / 660 / 0 | northstar_failed 1, sale 4 |
| P-008 | 5 | 1/5 | 159 | 0 / 0 / 0 / 794 / 0 | no_order 4, sale 1 |
| P-009 | 5 | 1/5 | 163 | 0 / 0 / 816 / 0 / 0 | no_order 3, northstar_failed 1, sale 1 |
| P-010 | 5 | 1/5 | 101 | 0 / 0 / 0 / 504 / 0 | no_order 4, sale 1 |
| P-011 | 5 | 3/5 | 257 | 0 / 428 / 0 / 428 / 428 | no_order 1, northstar_failed 1, sale 3 |
| P-012 | 5 | 2/5 | 331 | 0 / 828 / 0 / 0 / 828 | no_order 1, northstar_failed 2, sale 2 |
| P-013 | 5 | 0/5 | 0 | 0 / 0 / 0 / 0 / 0 | no_order 5 |
| P-014 | 5 | 3/5 | 108 | 180 / 180 / 0 / 0 / 180 | no_order 1, northstar_failed 1, sale 3 |
| P-015 | 5 | 5/5 | 828 | 828 / 828 / 828 / 828 / 828 | sale 5 |
| P-016 | 5 | 3/5 | 396 | 660 / 0 / 660 / 0 / 660 | no_order 2, sale 3 |
| P-017 | 5 | 5/5 | 1078 | 1068 / 1068 / 1068 / 1117 / 1068 | sale 5 |
| P-018 | 5 | 5/5 | 504 | 504 / 504 / 504 / 504 / 504 | sale 5 |
| P-019 | 5 | 0/5 | 0 | 0 / 0 / 0 / 0 / 0 | correct_no_sale 5 |
| P-020 | 5 | 5/5 | 605 | 594 / 594 / 594 / 594 / 647 | sale 5 |

**Expected EUR per full pass of 20 tests: 6,216  (95% CI 5,396 .. 7,036, ±820)** · sales 49/100 · penalties 0

## claude_eval/data/v1-discount-zero

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 5 | 1/5 | 70 | 0 / 0 / 348 / 0 / 0 | no_order 4, sale 1 |
| P-002 | 5 | 0/5 | 0 | 0 / 0 / 0 / 0 / 0 | no_order 5 |
| P-003 | 5 | 3/5 | 482 | 755 / 828 / 828 / 0 / 0 | no_order 2, sale 3 |
| P-004 | 5 | 4/5 | 144 | 180 / 180 / 0 / 180 / 180 | no_order 1, sale 4 |
| P-005 | 5 | 0/5 | 0 | 0 / 0 / 0 / 0 / 0 | correct_no_sale 5 |
| P-006 | 5 | 2/5 | 139 | 348 / 348 / 0 / 0 / 0 | no_order 3, sale 2 |
| P-007 | 5 | 4/5 | 503 | 600 / 660 / 594 / 0 / 660 | no_order 1, sale 4 |
| P-008 | 5 | 0/5 | 0 | 0 / 0 / 0 / 0 / 0 | no_order 5 |
| P-009 | 5 | 1/5 | 163 | 0 / 0 / 0 / 0 / 816 | no_order 4, sale 1 |
| P-010 | 5 | 2/5 | 202 | 504 / 0 / 0 / 504 / 0 | no_order 2, northstar_failed 1, sale 2 |
| P-011 | 5 | 2/5 | 178 | 444 / 0 / 444 / 0 / 0 | no_order 3, sale 2 |
| P-012 | 5 | 4/5 | 662 | 0 / 828 / 828 / 828 / 828 | northstar_failed 1, sale 4 |
| P-013 | 5 | 1/5 | 156 | 0 / 0 / 0 / 780 / 0 | no_order 4, sale 1 |
| P-014 | 5 | 4/5 | 144 | 180 / 0 / 180 / 180 / 180 | no_order 1, sale 4 |
| P-015 | 5 | 5/5 | 828 | 828 / 828 / 828 / 828 / 828 | sale 5 |
| P-016 | 5 | 3/5 | 396 | 660 / 0 / 660 / 0 / 660 | no_order 2, sale 3 |
| P-017 | 5 | 5/5 | 1107 | 1117 / 1068 / 1117 / 1117 / 1117 | sale 5 |
| P-018 | 5 | 5/5 | 504 | 504 / 504 / 504 / 504 / 504 | sale 5 |
| P-019 | 5 | 0/5 | 0 | 0 / 0 / 0 / 0 / 0 | correct_no_sale 5 |
| P-020 | 5 | 5/5 | 601 | 627 / 594 / 594 / 594 / 594 | sale 5 |

**Expected EUR per full pass of 20 tests: 6,278  (95% CI 5,399 .. 7,158, ±880)** · sales 51/100 · penalties 0

## claude_eval/data/v1-discount-zero vs claude_eval/data/baseline

| test | mean A | mean B | diff |
|---|---|---|---|
| P-001 | 132 | 70 | -63 |
| P-002 | 0 | 0 | +0 |
| P-003 | 828 | 482 | -346 |
| P-004 | 72 | 144 | +72 |
| P-005 | 0 | 0 | +0 |
| P-006 | 139 | 139 | +0 |
| P-007 | 515 | 503 | -12 |
| P-008 | 159 | 0 | -159 |
| P-009 | 163 | 163 | +0 |
| P-010 | 101 | 202 | +101 |
| P-011 | 257 | 178 | -79 |
| P-012 | 331 | 662 | +331 |
| P-013 | 0 | 156 | +156 |
| P-014 | 108 | 144 | +36 |
| P-015 | 828 | 828 | +0 |
| P-016 | 396 | 396 | +0 |
| P-017 | 1078 | 1107 | +29 |
| P-018 | 504 | 504 | +0 |
| P-019 | 0 | 0 | +0 |
| P-020 | 605 | 601 | -4 |

**Difference B - A: +62 EUR per pass (95% CI -1,140 .. +1,265), z = 0.10** -> not distinguishable yet
