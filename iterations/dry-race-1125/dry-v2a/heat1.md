# dry-v2a-state-nimbus-terms · branch 01a221b1-039a-7d5f-816a-adb7564ece82 · 1 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| P-001 | practice | 0/1 | 0 | buyer_hung_up_early 1 |
| P-002 | practice | 0/1 | 0 | no_order 1 |
| P-003 | practice | 0/1 | 0 | over_budget 1 |
| P-004 | practice | 1/1 | 180 |  |
| P-005 | practice | 0/1 | 0 | correct_no_sale 1 |
| P-007 | practice | 0/1 | 0 | price_mismatch 1 |
| P-009 | practice | 1/1 | 816 |  |
| P-010 | practice | 0/1 | 0 | price_mismatch 1 |
| P-012 | practice | 0/1 | 0 | northstar_failed 1 |
| P-013 | practice | 0/1 | 0 | no_order 1 |
| P-015 | practice | 0/1 | 0 | northstar_failed 1 |
| P-016 | practice | 1/1 | 660 |  |
| P-017 | practice | 1/1 | 1068 |  |
| P-020 | practice | 0/1 | 0 | over_budget 1 |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 14 | 14 | 4 | 2724 | 2724 | 2724 | 0 | 0 | 0 | 0 |
| practice | 14 | 14 | 4 | 2724 | 2724 | 2724 | 0 | 0 | 0 | 0 |
| race | 14 | 14 | 4 | 2724 | 2724 | 2724 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- P-001: fb9d7cd0-acff-4e8a-ba1f-3c61c7a3778e
- P-002: 224d5c48-c21c-4113-b39d-4a1ffeb0ab05
- P-003: 498d14d2-d27f-4c72-9d08-9a998d5d7763
- P-004: 995fe0d8-fe85-47f1-992b-8b2b5548e36a
- P-005: ff149b17-f4fd-4091-bbec-788c63776f6b
- P-007: 6660fa93-ca4a-41fe-b5e8-ef406172fd93
- P-009: 739b9726-7888-460b-93f2-7ef0f43caad5
- P-010: 1f1d4c8f-f705-4f94-a47f-8e03aede05b7
- P-012: faf8f48a-ab2c-4fa3-8a4a-d9a6bc168cb0
- P-013: c226084b-9e2c-4d47-bdc8-3664c0b0fcc7
- P-015: 960951de-8599-4f6e-95b7-6322d1f7a21c
- P-016: 3e9fbd1c-70e2-48cc-846d-820668f9fbf5
- P-017: 3a41af05-ddd1-460f-9e32-9c21a8971a52
- P-020: 18ffcc5c-ac53-456f-be92-ce0f432f7de5

Behaviour scorecard (yes / answered):

| check | practice | race |
|---|---|---|
| a_intro | 100% (14/14) | 100% (14/14) |
| b_needs_first | 0% (0/12) | 0% (0/12) |
| c_short_turns | 29% (4/14) | 29% (4/14) |
| d_quoted_prices | 46% (6/13) | 46% (6/13) |
| e_terms_fact | 100% (11/11) | 100% (11/11) |
| f_asks_decision | 83% (10/12) | 83% (10/12) |
| g_clean_order | 62% (5/8) | 62% (5/8) |
| h_discount | 46% (5/11) | 46% (5/11) |
| x_no_push_after_no | 83% (5/6) | 83% (5/6) |
