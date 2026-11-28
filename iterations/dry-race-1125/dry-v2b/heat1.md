# dry-v2b-ask-needs-first · branch 01a221b1-0a9e-75e8-a0d7-2fba4080f699 · 1 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| P-001 | practice | 1/1 | 348 |  |
| P-002 | practice | 0/1 | 0 | no_order 1 |
| P-003 | practice | 0/1 | 0 | over_budget 1 |
| P-004 | practice | 1/1 | 180 |  |
| P-005 | practice | 0/1 | 0 | correct_no_sale 1 |
| P-007 | practice | 0/1 | 0 | no_order 1 |
| P-009 | practice | 0/1 | 0 | no_order 1 |
| P-010 | practice | 0/1 | 0 | no_order 1 |
| P-012 | practice | 1/1 | 828 |  |
| P-013 | practice | 0/1 | 0 | no_order 1 |
| P-015 | practice | 1/1 | 828 |  |
| P-016 | practice | 0/1 | 0 | no_order 1 |
| P-017 | practice | 1/1 | 1117 |  |
| P-020 | practice | 1/1 | 594 |  |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 14 | 14 | 6 | 3895 | 3895 | 3895 | 0 | 0 | 0 | 0 |
| practice | 14 | 14 | 6 | 3895 | 3895 | 3895 | 0 | 0 | 0 | 0 |
| race | 14 | 14 | 6 | 3895 | 3895 | 3895 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- P-001: 0fc6ade5-315f-4214-a694-2f45bad01b4e
- P-002: bc7f0d20-4e86-41ca-ab34-740aac415b91
- P-003: 71984947-f0e5-4714-a335-157a586477c5
- P-004: e846b20c-4023-4967-b58d-d326ecbbfd34
- P-005: 2d9be4ee-b26b-4757-bee2-f332411de457
- P-007: 0d7ab0aa-7c6e-4782-b19d-281fc7b31c89
- P-009: 0dc4fec1-d966-4e56-b363-5a5c7ccab98d
- P-010: 0ea9a5f4-5c1c-4fd1-bd56-e50b7e68c70b
- P-012: 019b3a12-bcd5-46e1-b1cd-0d6e65493a88
- P-013: e57258ae-d7a3-4237-9f3b-4031c617875f
- P-015: 1c73030b-4297-418b-9775-085e87717ba6
- P-016: 7e8ade9f-7c8e-42cb-ba37-4b4d17d6faed
- P-017: 47479831-69e2-435f-ba1a-03d073fabe49
- P-020: d0b7e3c4-a711-4d68-8ba7-b1dd76783ceb

Behaviour scorecard (yes / answered):

| check | practice | race |
|---|---|---|
| a_intro | 100% (14/14) | 100% (14/14) |
| b_needs_first | 69% (9/13) | 69% (9/13) |
| c_short_turns | 57% (8/14) | 57% (8/14) |
| d_quoted_prices | 8% (1/13) | 8% (1/13) |
| e_terms_fact | 64% (7/11) | 64% (7/11) |
| f_asks_decision | 77% (10/13) | 77% (10/13) |
| g_clean_order | 100% (6/6) | 100% (6/6) |
| h_discount | 83% (10/12) | 83% (10/12) |
| x_no_push_after_no | 100% (6/6) | 100% (6/6) |
