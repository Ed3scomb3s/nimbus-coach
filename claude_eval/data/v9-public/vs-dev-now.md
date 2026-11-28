
## claude_eval/data/dev-now-public

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 2 | 0/2 | 0 | 0 / 0 | northstar_failed 2 |
| P-002 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-003 | 2 | 1/2 | 414 | 828 / 0 | no_order 1, sale 1 |
| P-004 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-005 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-006 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-007 | 2 | 2/2 | 588 | 588 / 588 | sale 2 |
| P-008 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-009 | 2 | 1/2 | 372 | 0 / 744 | no_order 1, sale 1 |
| P-010 | 2 | 1/2 | 252 | 0 / 504 | no_order 1, sale 1 |
| P-011 | 2 | 1/2 | 222 | 444 / 0 | no_order 1, sale 1 |
| P-012 | 2 | 1/2 | 414 | 0 / 828 | no_order 1, sale 1 |
| P-013 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-014 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-015 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-016 | 2 | 1/2 | 294 | 0 / 588 | northstar_failed 1, sale 1 |
| P-017 | 2 | 2/2 | 1117 | 1117 / 1117 | sale 2 |
| P-018 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-019 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-020 | 2 | 1/2 | 294 | 588 / 0 | northstar_failed 1, sale 1 |

**Expected EUR per full pass of 20 tests: 5,827  (95% CI 4,111 .. 7,543, ±1,716)** · sales 19/40 · penalties 0

## claude_eval/data/v9-public

| test | runs | sales | mean EUR | values | reasons |
|---|---|---|---|---|---|
| P-001 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-002 | 2 | 1/2 | 618 | 0 / 1237 | no_order 1, sale 1 |
| P-003 | 2 | 1/2 | 414 | 0 / 828 | no_order 1, sale 1 |
| P-004 | 2 | 2/2 | 180 | 180 / 180 | sale 2 |
| P-005 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-006 | 2 | 2/2 | 348 | 348 / 348 | sale 2 |
| P-007 | 2 | 2/2 | 588 | 588 / 588 | sale 2 |
| P-008 | 2 | 1/2 | 414 | 828 / 0 | no_order 1, sale 1 |
| P-009 | 2 | 2/2 | 744 | 744 / 744 | sale 2 |
| P-010 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-011 | 2 | 1/2 | 222 | 0 / 444 | no_order 1, sale 1 |
| P-012 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-013 | 2 | 0/2 | 0 | 0 / 0 | no_order 2 |
| P-014 | 2 | 0/2 | 0 | 0 / 0 | no_order 1, northstar_failed 1 |
| P-015 | 2 | 2/2 | 828 | 828 / 828 | sale 2 |
| P-016 | 2 | 1/2 | 294 | 588 / 0 | no_order 1, sale 1 |
| P-017 | 2 | 2/2 | 1117 | 1117 / 1117 | sale 2 |
| P-018 | 2 | 2/2 | 504 | 504 / 504 | sale 2 |
| P-019 | 2 | 0/2 | 0 | 0 / 0 | correct_no_sale 2 |
| P-020 | 2 | 1/2 | 294 | 0 / 588 | no_order 1, sale 1 |

**Expected EUR per full pass of 20 tests: 8,246  (95% CI 6,338 .. 10,153, ±1,908)** · sales 26/40 · penalties 0

## claude_eval/data/v9-public vs claude_eval/data/dev-now-public

| test | mean A | mean B | diff |
|---|---|---|---|
| P-001 | 0 | 348 | +348 |
| P-002 | 0 | 618 | +618 |
| P-003 | 414 | 414 | +0 |
| P-004 | 180 | 180 | +0 |
| P-005 | 0 | 0 | +0 |
| P-006 | 348 | 348 | +0 |
| P-007 | 588 | 588 | +0 |
| P-008 | 0 | 414 | +414 |
| P-009 | 372 | 744 | +372 |
| P-010 | 252 | 504 | +252 |
| P-011 | 222 | 222 | +0 |
| P-012 | 414 | 828 | +414 |
| P-013 | 0 | 0 | +0 |
| P-014 | 0 | 0 | +0 |
| P-015 | 828 | 828 | +0 |
| P-016 | 294 | 294 | +0 |
| P-017 | 1117 | 1117 | +0 |
| P-018 | 504 | 504 | +0 |
| P-019 | 0 | 0 | +0 |
| P-020 | 294 | 294 | +0 |

**Difference B - A: +2,418 EUR per pass (95% CI -148 .. +4,985), z = 1.85** -> not distinguishable yet
