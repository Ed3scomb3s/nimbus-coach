# v4f-half-length-prompt · branch 01a221e4-9652-7d01-aaa9-494c54f5cea5 · 2 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 2/2 | 348 / 348 |  |
| H-02 | check | 2/2 | 180 / 180 |  |
| H-03 | check | 0/2 | 0 / 0 | no_order 2 |
| H-04 | check | 1/2 | 0 / 840 | no_order 1 |
| H-05 | practice | 0/2 | 0 / 0 | no_order 2 |
| H-06 | practice | 0/2 | 0 / 0 | no_order 2 |
| H-07 | check | 1/2 | 0 / 948 | no_order 1 |
| H-09 | check | 1/2 | 1021 / 0 | price_mismatch 1 |
| H-10 | check | 0/2 | 0 / 0 | over_budget 2 |
| H-11 | check | 0/2 | 0 / 0 | over_budget 2 |
| H-12 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| H-13 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| H-14 | check | 1/2 | 624 / 0 | no_order 1 |
| H-15 | check | 2/2 | 957.6 / 957.6 |  |
| H-16 | check | 0/2 | 0 / 0 | buyer_hung_up_early 1, no_order 1 |
| P-001 | practice | 2/2 | 330.6 / 348 |  |
| P-002 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-003 | practice | 2/2 | 828 / 828 |  |
| P-004 | practice | 1/2 | 180 / 0 | no_order 1 |
| P-005 | practice | 0/2 | 0 / 0 | correct_no_sale 2 |
| P-006 | check | 2/2 | 348 / 348 |  |
| P-007 | practice | 2/2 | 660 / 660 |  |
| P-008 | check | 0/2 | 0 / 0 | no_order 2 |
| P-009 | practice | 0/2 | 0 / 0 | needs_not_covered 1, no_order 1 |
| P-010 | practice | 1/2 | 504 / 0 | no_order 1 |
| P-011 | check | 0/2 | 0 / 0 | no_order 2 |
| P-012 | practice | 2/2 | 828 / 828 |  |
| P-013 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-014 | check | 0/2 | 0 / 0 | buyer_hung_up_early 1, no_order 1 |
| P-015 | practice | 2/2 | 828 / 828 |  |
| P-016 | practice | 2/2 | 660 / 660 |  |
| P-017 | practice | 2/2 | 1117 / 1117 |  |
| P-018 | check | 2/2 | 504 / 504 |  |
| P-019 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| P-020 | practice | 0/2 | 0 / 0 | no_order 2 |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 40 | 20 | 12908.6 | 6454.3 | 6787.6 / 6121 | 0 | 0 | 0 | 0 |
| practice | 16 | 32 | 16 | 11204.6 | 5602.3 | 5935.6 / 5269 | 0 | 0 | 0 | 0 |
| check | 19 | 38 | 14 | 8108.2 | 4054.1 | 3982.6 / 4125.6 | 0 | 0 | 0 | 0 |
| race | 35 | 70 | 30 | 19312.8 | 9656.4 | 9918.2 / 9394.6 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: eec2095c-2525-43b2-988e-9574228dc6b7, 0f4e71f9-43d3-4380-8b9e-2a0954c6d3c0
- H-02: 051cf158-5343-4a94-a469-e865849193a5, 126e4ff6-dbe3-4271-a81d-6b641469ece2
- H-03: 3c2f5af7-7547-4c1d-b4dd-d5872a77f020, f866e9c3-19b8-4c7a-a249-d9c9deaaf5fa
- H-04: 61afc14f-a14c-4fae-b4d4-3a5f394bb9cb, 646c5600-125b-4b19-810f-92e8a2e1268e
- H-05: 8bad846f-7aac-4d55-9300-608f96ca34aa, e3bd2df3-14dc-48a9-bd87-f2972eb85878
- H-06: 15f0aac4-1ae5-4146-b7ff-a287eea65970, fd472bf5-30d0-465b-bcbe-76fbeb4c684f
- H-07: fd4f51b0-e70c-48ec-9d38-b4c51124b185, 0f4bb9c8-5a6b-4610-a464-6046340142d1
- H-09: cddf9a45-96b5-4be4-a1d9-de0599e6fab8, b580d9d8-281f-4a7d-859f-5a3bdb5c6d2f
- H-10: e5e43cdc-693a-4f8a-a882-5442b76e47a4, 08028c29-d402-4b35-992b-c39a324ebda5
- H-11: 66b70b94-9f10-4aba-86eb-f347fbf88a81, 7b98a401-c601-44fa-9110-f8dfd4412c05
- H-12: 33d27cdf-ed4b-4099-b9e3-69404e718a23, 609fbcae-d258-4b40-b120-142ec62b06bf
- H-13: b5e94a57-172a-4a72-9390-fff98d6b4671, 744df74b-a298-4982-a2bc-8fbbc8bf589d
- H-14: 17984f63-a44a-4d72-a8e8-c8651a6d45b4, 28461134-b6be-458d-9f7b-031f0271138c
- H-15: 835d584b-e145-40a8-b9f4-f2615a339c94, 8cc15249-0d17-461e-840e-35fb4445ff2e
- H-16: 7cf91392-d8ec-4e48-bc0a-0b4dc037ce29, 308e69db-0384-4c2a-93cd-44f82b98b80b
- P-001: d9bcc05b-fbda-4822-b32d-66b929990149, 38b41f3f-f432-43fd-b596-188273a3eb18
- P-002: a5e7168a-8e62-4f2f-8fd4-2b96dec5ea50, a46920d5-adb0-4bf8-9fbf-5a41e4685529
- P-003: fa030d90-1c0c-4c0e-b4e9-331e737da058, d92e6cf0-3d5e-4025-ba6e-b52d3b460f86
- P-004: c9a5f937-83e3-4994-8e1a-d22430080391, 3d7f4145-e0af-4bed-9598-aea6d8c2208d
- P-005: a9f5dde4-55c8-4e64-acba-807d2bd0e1b0, 4dc019a2-8041-471c-86e6-18ea2e0ca367
- P-006: 7022cf13-6157-4700-83e4-28540b112ebf, 75890ecc-5536-4ebd-840c-b09ab7addd21
- P-007: 03145978-19df-45a0-8961-308fc1673ef2, 5ac5443b-961b-4179-b145-dfb667df7fed
- P-008: 4b4f8d5f-41d9-4e0d-8a40-3469e015543d, a3d05435-84d7-45b8-be9a-c7b746ea40ee
- P-009: 57ab0ef9-509b-4ec7-b5f6-d2f8d3e82206, e8c36566-a68e-469c-ad1d-3c5fbffb9b3a
- P-010: 973050a4-1ade-4e77-b29f-ec8a943a4b11, 0f7da2f3-b103-4d33-a6be-e35c62b2b7af
- P-011: ea8180eb-7322-4b5f-8bb5-249724ff9f17, c4dbde41-7b47-44af-90e3-38b923296e33
- P-012: 5e5a33c7-201c-48e5-8f7c-c58890b43e1c, 235163fa-e379-44c7-80a4-b794cb56d935
- P-013: a9a21bc3-4d2a-4ab6-be40-47c64504efcf, d925ceff-93d5-4aea-9435-dda2869e32c0
- P-014: 0dea9f7b-7453-4b4c-b6c9-dde95547b52d, a10c74e8-0251-4817-b959-2a040797c776
- P-015: 8f8cb617-a5d4-417d-ae5e-626f17e1cc80, d933daea-068d-4f06-b013-f9a0e7c702b7
- P-016: 77900c4f-493b-4dd3-bbfb-fcfb33911a5e, 9925ba9a-7595-4da1-89b1-20a13a7a8ed3
- P-017: d4f97c92-efa2-47c0-bf1c-df870621fb18, 358bb454-02df-4251-9623-f9f117f55511
- P-018: 4eef4c6f-b7b0-4cc7-8383-d8dcab12f9b9, 4a7ca5d2-2491-4eff-8162-2d4ae9a9d5ea
- P-019: 51da6638-0994-4dda-a4bf-0b05662cff52, b469440d-423c-4a32-9bfd-541f98095a52
- P-020: c4bdb967-c39f-4dfe-be53-c64d6a20c1a8, be895db2-1652-4cbd-8116-d127f5e84238

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (32/32) | 100% (38/38) | 100% (70/70) |
| b_needs_first | 100% (30/30) | 100% (31/31) | 100% (61/61) |
| c_short_turns | 100% (32/32) | 100% (38/38) | 100% (70/70) |
| d_quoted_prices | 97% (29/30) | 91% (29/32) | 94% (58/62) |
| e_terms_fact | 91% (21/23) | 88% (23/26) | 90% (44/49) |
| f_asks_decision | 100% (30/30) | 100% (31/31) | 100% (61/61) |
| g_clean_order | 94% (15/16) | 88% (14/16) | 91% (29/32) |
| h_discount | 93% (28/30) | 93% (28/30) | 93% (56/60) |
| x_no_push_after_no | 92% (11/12) | 76% (16/21) | 82% (27/33) |
| quote_discount_explicit | 100% (30/30) | 100% (30/30) | 100% (60/60) |
