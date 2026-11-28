# v3a-q7-claude-sonnet-5-5 · branch 01a221d0-3be4-7451-ade6-f58809cb24f6 · 2 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 2/2 | 348 / 348 |  |
| H-02 | check | 2/2 | 180 / 180 |  |
| H-03 | check | 2/2 | 478.8 / 453.6 |  |
| H-04 | check | 0/2 | 0 / 0 | needs_not_covered 1, no_order 1 |
| H-05 | practice | 0/2 | 0 / 0 | no_order 2 |
| H-06 | practice | 1/2 | 0 / 1177 | no_order 1 |
| H-07 | check | 2/2 | 948 / 948 |  |
| H-09 | check | 2/2 | 1021 / 1021 |  |
| H-10 | check | 0/2 | 0 / 0 | over_budget 2 |
| H-11 | check | 0/2 | 0 / 0 | over_budget 2 |
| H-12 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| H-13 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| H-14 | check | 2/2 | 564 / 564 |  |
| H-15 | check | 1/2 | 957.6 / 0 | no_order 1 |
| H-16 | check | 2/2 | 276 / 276 |  |
| P-001 | practice | 2/2 | 348 / 348 |  |
| P-002 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-003 | practice | 2/2 | 828 / 828 |  |
| P-004 | practice | 2/2 | 180 / 180 |  |
| P-005 | practice | 0/2 | 0 / 0 | correct_no_sale 2 |
| P-006 | check | 2/2 | 348 / 348 |  |
| P-007 | practice | 2/2 | 600 / 600 |  |
| P-008 | check | 0/2 | 0 / 0 | no_order 2 |
| P-009 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-010 | practice | 0/2 | 0 / 0 | no_order 1, over_budget 1 |
| P-011 | check | 0/2 | 0 / 0 | no_order 2 |
| P-012 | practice | 2/2 | 828 / 828 |  |
| P-013 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-014 | check | 0/2 | 0 / 0 | no_order 2 |
| P-015 | practice | 2/2 | 828 / 828 |  |
| P-016 | practice | 2/2 | 660 / 600 |  |
| P-017 | practice | 1/2 | 1117 / 0 | price_mismatch 1 |
| P-018 | check | 2/2 | 504 / 504 |  |
| P-019 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| P-020 | practice | 2/2 | 600 / 600 |  |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 40 | 21 | 12505 | 6252.5 | 6841 / 5664 | 0 | 0 | 0 | 0 |
| practice | 16 | 32 | 18 | 11978 | 5989 | 5989 / 5989 | 0 | 0 | 0 | 0 |
| check | 19 | 38 | 19 | 10268 | 5134 | 5625.4 / 4642.6 | 0 | 0 | 0 | 0 |
| race | 35 | 70 | 37 | 22246 | 11123 | 11614.4 / 10631.6 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: 810a475f-0a85-4f5f-9a2f-ad182257c069, de0865a7-159e-404c-8c94-2c0042573370
- H-02: 36391543-0199-44be-9e1e-528ea7df4a35, c5c59d81-cb86-4844-af2d-ec02d9690dc5
- H-03: 5eb58881-2ca1-41c3-aeff-40e5ed7ef5e1, 062fed29-ee3d-4ba6-aacd-ad1d1e317e74
- H-04: cdf1b4e3-49c1-47c9-be98-89302d9c71bf, 398a8a7d-d6c6-4514-91fc-019079ad9b89
- H-05: d6afe43d-07e1-4c61-85cf-3649c60787a4, 4feaae29-7d3d-4a19-a75d-4ea9a0262ee8
- H-06: 2b13dc96-f1ff-45d6-b5fe-4ee6c1d48f11, 28726883-bee1-41b7-9363-89481537c52f
- H-07: 1136f66c-5739-4ac5-8761-98c106b3cbd4, 2adb0243-cda3-496a-a05c-22e0080549a2
- H-09: 8aa8357f-d5ce-46c8-b132-c5006edb6c7e, 3da8bd53-e2ce-49f0-9730-2d770e7dcb2a
- H-10: f17d988c-e846-453d-8f4c-f5c6c23c6d47, 61497196-54de-4704-9258-2ef248425991
- H-11: 60e108f8-ad70-4b11-b4c5-570e8cebbc68, ec18d00b-926a-4e80-85ca-c2627a4b4a7a
- H-12: b4dde383-0c67-40fb-a309-813c55ac7a9e, d2f80f5c-7a42-48fe-92d8-239930a55abf
- H-13: 5a3e849b-e4f1-42bb-8034-010901f61c24, 0953d320-d457-45a4-b317-7dd32714b2f9
- H-14: fcade308-c339-461a-b9dd-aa9f02153d47, 39b89f3c-3f60-4cc1-8858-b09318185d9c
- H-15: f4e901d4-3ac4-4194-a80b-5be0da830101, 2cc6dbd6-c5eb-406e-bdf0-1ebd24714413
- H-16: bb4a0340-fe9b-4513-9427-68b817b837df, 79e5cadf-e38c-484e-ad38-2da960210b6a
- P-001: b1b0b679-0592-4ba4-ab9e-9f75817cae53, ea138c30-e254-47a3-95e6-4fafba8e8f05
- P-002: c257a1c8-c8c3-41e9-bc24-9587beae20a0, 35c35598-6995-4514-b52f-0ed150b731fa
- P-003: 9c46e558-02da-4d4d-a81e-81999e2798a4, 1839f96c-dcd3-4b81-b854-30ad19cb99d6
- P-004: 6f6f5467-7c4b-4ef8-8fb3-18e6d2eba90c, d90c9159-c912-4f7a-a2c4-25695b5e343d
- P-005: 5078fe20-a7cc-4405-8bfc-38e870e86975, d951c383-de16-489e-913f-b4cc068f4412
- P-006: d24c7510-57e5-46e3-b15d-c58f0c1e9ec8, 6ca2f866-038e-4c12-aca7-24195bf0e573
- P-007: 34d71cc5-90b8-425b-9770-8a065c27b3c3, 62852fb9-ba86-4cb2-a4c4-15a5fe95a7d7
- P-008: 21b38b01-87bc-4dd0-b1d0-c5e58c628ac1, ea2cf821-8ca1-470f-ba28-c3bfb64419d9
- P-009: 225f121c-417c-4f42-a232-49d522b29786, bb2c07b7-48cb-42a7-9f6f-e7c7687adca4
- P-010: 9a3c7a3b-25c0-4ee1-9b1e-dfd77a8a1f21, 8de61534-b769-4db9-8b8e-5f87b783d100
- P-011: 57abcc02-6cb5-4df7-9adc-120daf065e3c, a1a7ab39-8c80-447c-9d54-a98d06158c56
- P-012: 8723c187-5fe6-4ca5-bc4b-3cdcd311ab27, fc8685d9-d819-40f8-80d0-5be6eee7e2ca
- P-013: b6e5c4ea-a56e-4b84-93a3-e97a470791e2, 7e6bdefb-a4a6-4d0c-a2e6-617722f2a091
- P-014: 73a0b8e0-f562-4933-913a-feb42744feca, 12ed89be-9680-40c1-bea4-bd2483b460f4
- P-015: 8a889a3d-c3be-4993-83cc-4c25003560f5, db1e4f20-bc46-4431-ab27-0dfc43ff63fc
- P-016: d650888b-6342-476f-99b3-24548ff783d4, f74693bd-9ff0-48c9-979f-b5fb4ea47390
- P-017: 817a4625-3346-4884-b8f2-7d3789540bf3, c4b1704c-cc7d-4314-8225-d8947bbc6a73
- P-018: bebe3525-18f5-48a5-97b7-2316dc19416d, 2dfd1184-5d28-4599-89dc-570cee42b2b1
- P-019: 81bb14b5-3d85-4afb-b23a-9389c2def04b, f8aeb9b0-ba9e-4cfe-951d-98d4c39b2b94
- P-020: 97576a99-224b-460a-a719-e84b95546f34, 84e124ff-cb45-4c3e-9e36-43bf9d841c41

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (32/32) | 100% (38/38) | 100% (70/70) |
| b_needs_first | 100% (30/30) | 100% (32/32) | 100% (62/62) |
| c_short_turns | 6% (2/32) | 18% (7/38) | 13% (9/70) |
| d_quoted_prices | 73% (22/30) | 88% (28/32) | 81% (50/62) |
| e_terms_fact | 91% (21/23) | 100% (22/22) | 96% (43/45) |
| f_asks_decision | 100% (30/30) | 100% (32/32) | 100% (62/62) |
| g_clean_order | 100% (19/19) | 100% (19/19) | 100% (38/38) |
| h_discount | 97% (29/30) | 88% (28/32) | 92% (57/62) |
| x_no_push_after_no | 82% (9/11) | 95% (18/19) | 90% (27/30) |
| quote_discount_explicit | 100% (30/30) | 100% (32/32) | 100% (62/62) |
