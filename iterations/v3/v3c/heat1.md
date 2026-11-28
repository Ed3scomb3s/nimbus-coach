# v3c-q7-claude-haiku-5-5 · branch 01a221d0-53e0-7e47-8c80-9615811848d5 · 2 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 2/2 | 348 / 348 |  |
| H-02 | check | 2/2 | 180 / 180 |  |
| H-03 | check | 0/2 | 0 / 0 | no_order 2 |
| H-04 | check | 0/2 | 0 / 0 | no_order 2 |
| H-05 | practice | 0/2 | 0 / 0 | no_order 2 |
| H-06 | practice | 1/2 | 1177 / 0 | no_order 1 |
| H-07 | check | 2/2 | 948 / 948 |  |
| H-09 | check | 2/2 | 1021 / 1021 |  |
| H-10 | check | 0/2 | 0 / 0 | over_budget 2 |
| H-11 | check | 0/2 | 0 / 0 | over_budget 2 |
| H-12 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| H-13 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| H-14 | check | 2/2 | 624 / 624 |  |
| H-15 | check | 0/2 | 0 / 0 | no_order 2 |
| H-16 | check | 2/2 | 276 / 276 |  |
| P-001 | practice | 2/2 | 348 / 348 |  |
| P-002 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-003 | practice | 2/2 | 828 / 843.6 |  |
| P-004 | practice | 2/2 | 180 / 180 |  |
| P-005 | practice | 0/2 | 0 / 0 | correct_no_sale 2 |
| P-006 | check | 2/2 | 348 / 348 |  |
| P-007 | practice | 2/2 | 660 / 660 |  |
| P-008 | check | 0/2 | 0 / 0 | no_order 2 |
| P-009 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-010 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-011 | check | 0/2 | 0 / 0 | no_order 2 |
| P-012 | practice | 2/2 | 828 / 828 |  |
| P-013 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-014 | check | 0/2 | 0 / 0 | no_order 2 |
| P-015 | practice | 2/2 | 828 / 828 |  |
| P-016 | practice | 1/2 | 660 / 0 | no_order 1 |
| P-017 | practice | 2/2 | 1117 / 1117 |  |
| P-018 | check | 1/2 | 0 / 504 | price_mismatch 1 |
| P-019 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| P-020 | practice | 2/2 | 600 / 600 |  |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 40 | 20 | 12653.6 | 6326.8 | 6397 / 6256.6 | 0 | 0 | 0 | 0 |
| practice | 16 | 32 | 18 | 12630.6 | 6315.3 | 7226 / 5404.6 | 0 | 0 | 0 | 0 |
| check | 19 | 38 | 15 | 7994 | 3997 | 3745 / 4249 | 0 | 0 | 0 | 0 |
| race | 35 | 70 | 33 | 20624.6 | 10312.3 | 10971 / 9653.6 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: 9b682774-e7d4-4122-aa5a-c1b01c44066e, 9dd361d1-1c37-434d-8b2d-f98c8e5381fb
- H-02: 7119b34e-4b7c-4dd6-a823-cade12e06e59, 13b2717d-5541-4f02-9be0-5ed7af87b6bf
- H-03: 4ff81512-0925-4472-859a-0bba98ada8e2, a269651c-bee3-40ee-aee4-a402b00b503c
- H-04: 7acf0751-afc6-463c-af9a-638b97ac33a2, adb499e2-b122-415e-b919-2715a402bf16
- H-05: 02b2807c-09a1-42ef-b284-104e58bc794d, 98b832e2-0850-4ebc-91e6-2d10d6682987
- H-06: 379f62fc-60f1-4eea-b356-10fe9d58274e, 49591770-0733-4f42-9465-5b65ff275987
- H-07: f748b424-d0c5-43ff-baac-e072d1bef4bb, 610707f0-1fca-4411-8023-9c75fd258f58
- H-09: be6d927a-9c4f-474f-a384-8d68bb8c45a8, e0f3e98b-d9d2-4bbc-a764-a5c14eb113f0
- H-10: 9fdaedef-96c9-47bd-b503-335c3abf5319, 39ac096b-0977-480f-963f-654abc219ddc
- H-11: 6126fc1a-4fab-4698-a6f6-cebe2ab51e18, 879bc4b1-ec67-43ec-829e-e4af9c8eedc2
- H-12: 4cf82567-a24e-428c-ab75-e39a5d5910e6, ef5c1ff2-901d-4c49-94aa-1bf803814a82
- H-13: 59eb260c-1234-478c-86de-c2156bce046a, 42e017ef-ba78-4b29-a15f-d7d929f8a893
- H-14: 12c55de7-23b8-49d8-9c61-1e858162c36c, b6cccd60-692f-44dc-816d-eb76a577cf87
- H-15: e7e2e487-414f-40cb-ae93-52f3af650c86, 1de1ed0b-2483-4099-a154-d3eaf3542dfc
- H-16: 0d5c51fe-9756-49a7-968a-fd4fd889bb38, 6ba59ec0-34e9-4020-8d1e-dab77301ed37
- P-001: 67c57faf-655b-4c2f-a051-5806c001ff3f, ee1c829f-5742-4773-ad5f-dbbd9b3fa2d9
- P-002: 66cbc124-d326-43bb-b593-85af3c93a4ea, a299783f-c659-4f3b-9b52-6c597035032a
- P-003: b3c9648e-0598-44f5-8436-03394e9d13c9, 25cf4114-e0d2-4b2b-b644-d42164de3597
- P-004: 837eab66-3d1b-4dce-b049-b4bef9d0e0f0, ce3b3537-5ee1-42b4-aeda-655db64ce6bc
- P-005: aab92d8d-effe-46e1-bc49-e71972831248, a3cfb6da-133a-4cd5-ad55-a78548dd54a5
- P-006: 725a9215-5c93-4581-84f0-e5401466e447, c05041f6-a13a-47da-a9c8-b34d024011b6
- P-007: 587612cb-4f41-49d7-aa4a-fb1143e35115, 3c797920-c7eb-4ed0-a977-8e98b9984772
- P-008: 2ff44904-6120-4db5-8504-73d59f490211, e6c8cf49-c9a3-4084-8ef7-5b68972dfdcc
- P-009: df67f7f5-db6a-4145-9666-9666f478c248, 3d771884-399a-4ae0-a1f0-c956f7206232
- P-010: e1b35fa9-f7ad-4223-aaed-2d293c8eb0d2, 646b0dd4-ab53-422a-aab1-ab4c45e582e6
- P-011: 3afe9bfd-162b-4999-bd00-65a63779d410, b62bca34-8076-4337-afec-658bc9f99e15
- P-012: 40782953-35a1-45d3-8612-8551240b1756, 60882b2e-4d4c-4ec1-b0dc-f01b953c2e54
- P-013: 9de263d1-d168-4117-acc8-102c5b3bbb3a, f121a046-805d-4af2-8f6c-67e60608d4e2
- P-014: a356106a-2128-4499-af0f-458dada75823, 8c4d862a-beb8-4c01-8f0b-4a44a5203b64
- P-015: 977f976d-8411-4f28-aee8-ca01b16653ee, 050fad95-8252-4cb7-8c8d-bb6be57c935d
- P-016: 60c605c0-1a2a-478b-9533-b631f00ef79c, 02d6ae96-fd32-4a09-a07b-5450339ad567
- P-017: b960f832-00d0-4f52-8337-e76b910b5aa4, 2d43f18b-7819-404a-ae5e-92fded91d067
- P-018: c3421ae2-87b7-4a1f-8340-b5a3982b65cc, 386043cd-308f-492e-a3ea-38de66eaf286
- P-019: b0ec2b16-61f1-4877-a9b5-dd1c14adb99a, 1f9af050-3602-46cc-817e-81aea1149259
- P-020: 83c454c5-379a-4383-a06a-f4911ba4a9ae, 1674b785-9335-43db-aba0-40511b3a6910

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (32/32) | 100% (38/38) | 100% (70/70) |
| b_needs_first | 100% (30/30) | 100% (32/32) | 100% (62/62) |
| c_short_turns | 12% (4/32) | 16% (6/38) | 14% (10/70) |
| d_quoted_prices | 86% (25/29) | 72% (23/32) | 79% (48/61) |
| e_terms_fact | 76% (16/21) | 86% (18/21) | 81% (34/42) |
| f_asks_decision | 100% (29/29) | 94% (30/32) | 97% (59/61) |
| g_clean_order | 100% (18/18) | 94% (15/16) | 97% (33/34) |
| h_discount | 100% (30/30) | 88% (28/32) | 94% (58/62) |
| x_no_push_after_no | 73% (8/11) | 71% (10/14) | 72% (18/25) |
| quote_discount_explicit | 100% (30/30) | 100% (32/32) | 100% (62/62) |
