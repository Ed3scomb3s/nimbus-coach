# v4d-hold-price-under-cap · branch 01a221e4-8416-74ee-a528-010978819fd4 · 2 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 2/2 | 348 / 348 |  |
| H-02 | check | 2/2 | 180 / 180 |  |
| H-03 | check | 2/2 | 478.8 / 453.6 |  |
| H-04 | check | 1/2 | 840 / 0 | no_order 1 |
| H-05 | practice | 0/2 | 0 / 0 | no_order 2 |
| H-06 | practice | 1/2 | 0 / 1177 | no_order 1 |
| H-07 | check | 2/2 | 948 / 948 |  |
| H-09 | check | 1/2 | 0 / 1021 | northstar_failed 1 |
| H-10 | check | 0/2 | 0 / 0 | over_budget 2 |
| H-11 | check | 0/2 | 0 / 0 | needs_not_covered 1, over_budget 1 |
| H-12 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| H-13 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| H-14 | check | 1/2 | 624 / 0 | needs_not_covered 1 |
| H-15 | check | 2/2 | 907.2 / 907.2 |  |
| H-16 | check | 1/2 | 0 / 276 | no_order 1 |
| P-001 | practice | 2/2 | 348 / 348 |  |
| P-002 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-003 | practice | 2/2 | 843.6 / 828 |  |
| P-004 | practice | 2/2 | 180 / 180 |  |
| P-005 | practice | 0/2 | 0 / 0 | correct_no_sale 2 |
| P-006 | check | 2/2 | 348 / 348 |  |
| P-007 | practice | 2/2 | 660 / 660 |  |
| P-008 | check | 0/2 | 0 / 0 | no_order 2 |
| P-009 | practice | 2/2 | 816 / 816 |  |
| P-010 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-011 | check | 0/2 | 0 / 0 | no_order 1, over_budget 1 |
| P-012 | practice | 1/2 | 828 / 0 | no_order 1 |
| P-013 | practice | 0/2 | 0 / 0 | needs_not_covered 1, no_order 1 |
| P-014 | check | 0/2 | 0 / 0 | no_order 2 |
| P-015 | practice | 1/2 | 828 / 0 | no_order 1 |
| P-016 | practice | 2/2 | 660 / 660 |  |
| P-017 | practice | 2/2 | 1117 / 1117 |  |
| P-018 | check | 2/2 | 504 / 504 |  |
| P-019 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| P-020 | practice | 1/2 | 0 / 627 | over_budget 1 |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 40 | 21 | 13220.6 | 6610.3 | 7132.6 / 6088 | 0 | 0 | 0 | 0 |
| practice | 16 | 32 | 18 | 12693.6 | 6346.8 | 6280.6 / 6413 | 0 | 0 | 0 | 0 |
| check | 19 | 38 | 18 | 10163.8 | 5081.9 | 5178 / 4985.8 | 0 | 0 | 0 | 0 |
| race | 35 | 70 | 36 | 22857.4 | 11428.7 | 11458.6 / 11398.8 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: 198fa2eb-a672-4035-a4fb-ea64abe1a33b, 6547f165-de04-4bed-a7e2-d6b6d0a0ee7e
- H-02: 47003df4-22e8-434d-954f-e5c9d0e55434, fdca8c19-e160-40ee-a9b0-b4656d374558
- H-03: 178efecf-2f8c-47d0-b320-a5fc8dcca035, 6953926a-07e1-4888-ab4c-80e99cc7f30c
- H-04: 46d1a294-7118-4c00-b271-52355574b69b, 1ef6c851-9635-4861-962b-83d83212ae17
- H-05: 9fb24a3f-b421-4550-9041-b525ad185fe0, 9e53a158-bde6-4229-8938-54cce9940df1
- H-06: fcd4ed1d-f315-460d-a0ce-c15351264c78, ca6c96dd-0895-4919-80a3-5cd98eab620b
- H-07: e671e210-53ec-4da2-9334-4ce4c6abce3b, 76e7a97d-c7a7-4699-a427-1f5648bf6038
- H-09: 5cd9a202-bd52-4818-a2a2-c370f386caae, 72b9ce5d-193d-4a59-a5a9-a97bfd6c582f
- H-10: 8d9924ec-ced6-456e-8f52-ba215fe8fd41, 05b4c69e-825a-4ebf-bdfa-b5477addf65b
- H-11: 7660d660-1303-403d-802b-9068dcea7f14, 2eda569f-7423-4601-a308-85fd01cae932
- H-12: 2db9e76e-7732-4d5e-a294-9a18e61c04dd, 269e2d38-e2d6-4e87-8531-520e895eddef
- H-13: e97cf8a3-edff-4616-8525-5b5b8e02f68d, 32c67f0a-07e0-4bc2-a12c-7a9f81015168
- H-14: cdc681be-cb33-4614-92cf-a91c00cb9ac2, 8173bdba-3d5a-4c5d-b1a3-1ed83487ba7a
- H-15: 9fe2964e-e782-48d2-9706-e7968fcb2d9d, 5d382dad-b5ea-4bb8-b5aa-d2831e1ae537
- H-16: 05c48f6b-86cb-407a-bf1f-0a8fcbbc4c28, d9858fbf-88d4-417e-998e-05a1cb86cea2
- P-001: c7eeeecf-4903-49a2-86ee-d3e39b967815, dcf0af51-0dfe-4280-9f3e-c8a9ab29adf9
- P-002: 73014a1a-e58a-42d9-ad95-60e01b39f565, 52785909-0086-4946-8526-f8d370026ee8
- P-003: e9b48414-938c-4c27-9186-be89b2faefe8, fb2b9008-37cf-4dc8-a646-12f0ab01c234
- P-004: 3e2eba60-7baa-4fe0-9056-49c9b2a5b217, 96cf960f-2e56-4bba-bd3c-54c9b494b3a5
- P-005: ccbf92ee-d48b-4f62-8f95-eaf3013faca9, 1d4a9c12-ae0d-4362-8d73-065bc6fa0b4b
- P-006: beb99bf2-ce73-4753-9ef5-5c0172121a8d, 94af481b-123e-4118-b9b2-ad22a9f71d4e
- P-007: 23a8e42c-059b-42a3-9a21-31f45546c6fd, f88e862a-d7cb-4c85-842b-d5e274e0c1bf
- P-008: 2fa882dd-f7a7-486d-8e83-4111a91ca91f, 0be788f0-ebb5-4fb4-ab42-eabe3c486671
- P-009: cc5c2904-357f-4025-a29c-096088acd179, 2cd83c27-30a0-453c-9d1c-88782ced384a
- P-010: 0b8cc1ef-0a7d-4590-b973-14530e83feee, 8b73b8ca-59ae-44de-936e-f7df83269fc5
- P-011: df8355dd-eb5c-4154-9bd3-d59a952b9505, ecb58db1-d9ba-4dac-abbe-168f5900c123
- P-012: b437fe43-12ee-4bed-9b81-0c164bb5251b, a3ca0cee-efd3-4f44-9de0-63c59d652581
- P-013: c273abf9-764e-4f32-ab4e-900ca822670d, 3e8b787b-c830-4e9f-860d-e3420873cd53
- P-014: 8cb2e8a6-89cd-41e7-8a2f-d6598c24339d, 9443e6f4-8e0f-4a6c-9ae0-d6fadaf763fe
- P-015: 68d79c50-2d9b-4cbf-971c-b4df4159788f, 51d9fd36-1e5f-4ee7-9023-14e73b33cfb0
- P-016: 83241f15-2914-4848-9a54-ea075fd44291, b23762bb-c245-4786-9e77-5e4cd904e0a2
- P-017: 790a52a2-3398-42ba-952c-6751d4a18552, 12f8a3ea-ef1b-4d54-b6a1-c344d0d77445
- P-018: 3d845e2c-5ee5-4f83-ac11-514c5bfbdfd3, 10a653d9-805d-4c4c-95dd-b346e9b55c67
- P-019: 1bb01f92-bba8-4182-8a1d-e6c05169091a, 5ecdfb24-4361-4348-aff5-4c421d6fef1a
- P-020: 8ca07faa-36f8-457c-bd57-5bf06529d10b, 9df0b14a-31d9-47ad-9402-b9a14bee12bf

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (32/32) | 100% (38/38) | 100% (70/70) |
| b_needs_first | 100% (30/30) | 100% (33/33) | 100% (63/63) |
| c_short_turns | 94% (30/32) | 92% (35/38) | 93% (65/70) |
| d_quoted_prices | 90% (28/31) | 84% (27/32) | 87% (55/63) |
| e_terms_fact | 90% (19/21) | 96% (25/26) | 94% (44/47) |
| f_asks_decision | 100% (30/30) | 97% (31/32) | 98% (61/62) |
| g_clean_order | 100% (18/18) | 95% (19/20) | 97% (37/38) |
| h_discount | 97% (29/30) | 88% (28/32) | 92% (57/62) |
| x_no_push_after_no | 90% (9/10) | 79% (15/19) | 83% (24/29) |
| quote_discount_explicit | 100% (30/30) | 100% (32/32) | 100% (62/62) |
