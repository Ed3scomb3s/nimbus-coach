# v4b-q8-gpt-6-1-sol-medium · branch 01a221e4-701c-70e3-a52e-623d8655bd66 · 2 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 2/2 | 348 / 348 |  |
| H-02 | check | 2/2 | 180 / 180 |  |
| H-03 | check | 0/2 | 0 / 0 | no_order 2 |
| H-04 | check | 0/2 | 0 / 0 | no_order 1, over_budget 1 |
| H-05 | practice | 0/2 | 0 / 0 | no_order 2 |
| H-06 | practice | 0/2 | 0 / 0 | no_order 2 |
| H-07 | check | 1/2 | 948 / 0 | no_order 1 |
| H-09 | check | 2/2 | 1021 / 1021 |  |
| H-10 | check | 0/2 | 0 / 0 | over_budget 2 |
| H-11 | check | 0/2 | 0 / 0 | over_budget 2 |
| H-12 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| H-13 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| H-14 | check | 2/2 | 564 / 564 |  |
| H-15 | check | 1/2 | 0 / 957.6 | no_order 1 |
| H-16 | check | 1/2 | 276 / 0 | no_order 1 |
| P-001 | practice | 2/2 | 348 / 348 |  |
| P-002 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-003 | practice | 2/2 | 828 / 843.6 |  |
| P-004 | practice | 2/2 | 180 / 180 |  |
| P-005 | practice | 0/2 | 0 / 0 | correct_no_sale 2 |
| P-006 | check | 2/2 | 348 / 348 |  |
| P-007 | practice | 2/2 | 600 / 600 |  |
| P-008 | check | 0/2 | 0 / 0 | buyer_hung_up_early 1, no_order 1 |
| P-009 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-010 | practice | 2/2 | 504 / 504 |  |
| P-011 | check | 0/2 | 0 / 0 | no_order 2 |
| P-012 | practice | 1/2 | 828 / 0 | no_order 1 |
| P-013 | practice | 0/2 | 0 / 0 | no_order 2 |
| P-014 | check | 0/2 | 0 / 0 | no_order 2 |
| P-015 | practice | 2/2 | 828 / 828 |  |
| P-016 | practice | 2/2 | 600 / 600 |  |
| P-017 | practice | 1/2 | 1117 / 0 | price_mismatch 1 |
| P-018 | check | 2/2 | 504 / 504 |  |
| P-019 | check | 0/2 | 0 / 0 | correct_no_sale 2 |
| P-020 | practice | 2/2 | 627 / 600 |  |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 40 | 22 | 12667.6 | 6333.8 | 7312 / 5355.6 | 0 | 0 | 0 | 0 |
| practice | 16 | 32 | 18 | 10963.6 | 5481.8 | 6460 / 4503.6 | 0 | 0 | 0 | 0 |
| check | 19 | 38 | 15 | 8111.6 | 4055.8 | 4189 / 3922.6 | 0 | 0 | 0 | 0 |
| race | 35 | 70 | 33 | 19075.2 | 9537.6 | 10649 / 8426.2 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: 91578ef1-9872-4c4e-bfa7-78fce5fbdeee, 27391b40-9922-46e6-a664-0e29ac40e9ba
- H-02: f60a4c26-ebc1-4d38-804d-d344d206cf2b, 9f32ed80-7088-495e-87b4-551ba2bce0d3
- H-03: 24d7075b-b417-418d-aceb-a728575812f7, 7ae01968-d038-4431-846e-7979fd785f8c
- H-04: cc2cd7d0-c5ee-4f1b-ba53-2b898224eddc, 8cb0f623-812d-43b4-b8de-6a1696977909
- H-05: 36358064-9b5e-4818-89d0-1ade6b2e929d, 3522b3da-542c-4dea-9d9c-58c8d18870a2
- H-06: 5612d054-abba-4571-af8a-770a5bb8c36d, a2d10e75-19d8-4c43-a2cc-27184e4f99da
- H-07: 4cea16fe-b581-47c7-912c-01c2b5476a0a, 6064dd05-62b0-40a9-9e58-07b71d0efd59
- H-09: 8e1c90c0-2596-439e-9b7e-b458460767f4, 3b4ddbab-7c78-419e-b5a1-6ada66980d76
- H-10: 37af5b10-b23b-4138-868b-7a914cc7cb02, fddd500b-f8aa-46f5-bf98-126832715fb6
- H-11: 68559002-cfc9-43ae-8a56-e009b51d6640, af497fc4-3b86-4a97-9348-b65110bd1f1d
- H-12: 29538fe9-24b0-42be-a35c-6ef7f63420d3, c574f8da-eebd-40b6-a266-73a95586fcb4
- H-13: 2dca3972-c034-4322-9bfc-17a95cdc659b, daf1c039-a24b-4a53-992e-b0cba1528efd
- H-14: 907d83a9-f68e-4e96-ac1a-8bf2f860ca27, 7809a053-88b5-44f5-9ec9-8ddcc2058f27
- H-15: 7ce718ac-4370-4952-a0d5-da9c6cdd109f, 173667cb-0e0b-4e75-8d6c-c79a17d3f4b3
- H-16: 9c4885e5-b4d8-43b6-8db9-f590ea9dcae8, d8aca1b3-f12c-4b16-a855-d13117e29dd6
- P-001: cbc67251-b0d0-4d96-ad9a-bc3dbd22a43f, 1eb6791d-46bf-4040-af33-768b222b399c
- P-002: fa94aa0e-b2cd-4cf7-bb0b-c65bdc195ca3, 249a2fdf-fad3-4351-850e-3e46847fca1e
- P-003: fdbc6106-8878-4f97-87a8-a9250cda9f68, f39fbe87-fdb8-4afb-857a-b0710aef9a1d
- P-004: fdca18ad-7129-4f55-928f-530505855da9, 08f94ef3-d0ec-4a74-8539-8716afc5ea58
- P-005: c10a3e17-d9d6-4cd8-a664-cae3be6156a2, 8cb33106-0d10-475c-a27e-7d3ebc441c9a
- P-006: 46d9f2ec-a2f3-4838-9174-34cda3876caa, 8a87537e-ffbd-4a46-99ff-17c437648363
- P-007: 843e4944-5a9e-4b1e-8dab-6dd6e9a57b26, e1bd4c4d-5f16-4839-a5a2-b74ce76379a6
- P-008: a4ff228c-e6f3-4a6d-86c8-8cb9750749b4, 470e85e1-2376-473d-97ec-dc7b724b103f
- P-009: 7aa57e4e-e115-48b9-91a8-2b0bc9ff8da0, 36509f76-f038-418b-81e9-b96abcae8be7
- P-010: 950a2037-e4ff-40ab-bfe8-d1feee2649f7, 4569468e-7dff-4a7e-b33c-b269ad85e781
- P-011: 8d94861b-4756-41a3-b1a5-782c67b40e0d, cf0c5a7f-9fad-4a32-9d0a-25dd19538d53
- P-012: ae6fad98-b9b0-440c-8488-812b5de41e0d, 15f2fccd-1f1e-49b0-9bb6-7e486ec886ab
- P-013: bc0b8830-0931-4b10-8a6e-3810cd8d4d50, 5dc770d7-7685-499d-b2b9-a4885497b184
- P-014: 402760bd-624f-4d3a-8d8b-f5dc94cfda47, 306cda4a-3505-4ec0-a780-2ad4b5dec3f1
- P-015: 081791c7-9538-4913-88ac-aa9d61a42e84, 31ed2d2d-3e73-4095-ac18-5b50664c3e08
- P-016: 8437f494-f27d-4bac-9264-61269e854aac, 0e5d1f09-d3c5-42ec-ae85-776bb8e4c55b
- P-017: 81f03474-b3a1-4a2f-b8be-0576431c9425, 08d6b6dc-0896-427f-87cf-6b4f05141e26
- P-018: c079c360-c0bc-452f-9482-2ffae342625b, 26c82812-864a-4584-a2f8-4551f8f78005
- P-019: 84bb3026-2f7a-40cf-886f-8b39de99cdfa, 4be496c7-12c7-4892-8ddb-6272fd5cee2a
- P-020: 250b9363-54da-46b0-8de0-7b96fc485be3, 3f64b08c-b14b-4e9a-b216-86e25c503708

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (32/32) | 100% (38/38) | 100% (70/70) |
| b_needs_first | 100% (27/27) | 100% (31/31) | 100% (58/58) |
| c_short_turns | 100% (32/32) | 100% (38/38) | 100% (70/70) |
| d_quoted_prices | 93% (25/27) | 87% (26/30) | 90% (51/57) |
| e_terms_fact | 90% (19/21) | 90% (18/20) | 90% (37/41) |
| f_asks_decision | 96% (26/27) | 97% (29/30) | 96% (55/57) |
| g_clean_order | 100% (19/19) | 100% (15/15) | 100% (34/34) |
| h_discount | 100% (27/27) | 77% (23/30) | 88% (50/57) |
| x_no_push_after_no | 58% (7/12) | 76% (16/21) | 70% (23/33) |
| quote_discount_explicit | 100% (27/27) | 100% (30/30) | 100% (57/57) |
