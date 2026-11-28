# seed-miguel-full-sales-process · branch 01a221a9-b1a2-7320-a21e-4e451adfa596 · 3 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 3/3 | 348 / 348 / 348 |  |
| H-02 | check | 3/3 | 180 / 180 / 180 |  |
| H-03 | check | 2/3 | 478.8 / 478.8 / 0 | no_order 1 |
| H-04 | check | 1/3 | 840 / 0 / 0 | no_order 2 |
| H-05 | check | 0/3 | 0 / 0 / 0 | no_order 2, over_budget 1 |
| H-06 | check | 0/3 | 0 / 0 / 0 | needs_not_covered 1, no_order 2 |
| H-07 | check | 2/3 | 948 / 948 / 0 | no_order 1 |
| H-09 | check | 3/3 | 1021 / 972 / 1021 |  |
| H-10 | check | 0/3 | 0 / 0 / 0 | over_budget 3 |
| H-11 | check | 0/3 | 0 / 0 / 0 | over_budget 3 |
| H-12 | check | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-13 | check | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-14 | check | 3/3 | 624 / 624 / 624 |  |
| H-15 | check | 2/3 | 0 / 907.2 / 907.2 | no_order 1 |
| H-16 | check | 1/3 | 276 / 0 / 0 | no_order 2 |
| P-001 | practice | 2/3 | 348 / 0 / 348 | no_order 1 |
| P-002 | practice | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-003 | practice | 3/3 | 828 / 828 / 828 |  |
| P-004 | practice | 3/3 | 180 / 180 / 180 |  |
| P-005 | practice | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-006 | check | 3/3 | 348 / 348 / 348 |  |
| P-007 | practice | 3/3 | 660 / 660 / 660 |  |
| P-008 | check | 0/3 | 0 / 0 / 0 | no_order 1, over_budget 2 |
| P-009 | practice | 1/3 | 0 / 0 / 816 | no_order 2 |
| P-010 | practice | 2/3 | 504 / 0 / 504 | no_order 1 |
| P-011 | check | 0/3 | 0 / 0 / 0 | no_order 1, over_budget 2 |
| P-012 | practice | 3/3 | 828 / 828 / 828 |  |
| P-013 | practice | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-014 | check | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-015 | practice | 3/3 | 828 / 828 / 828 |  |
| P-016 | practice | 3/3 | 660 / 660 / 660 |  |
| P-017 | practice | 3/3 | 1117 / 1117 / 1117 |  |
| P-018 | check | 3/3 | 504 / 504 / 504 |  |
| P-019 | check | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-020 | practice | 3/3 | 627 / 627 / 627 |  |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 60 | 35 | 22260 | 7420 | 7432 / 6580 / 8248 | 0 | 0 | 0 | 0 |
| practice | 14 | 42 | 29 | 19704 | 6568 | 6580 / 5728 / 7396 | 0 | 0 | 0 | 0 |
| check | 21 | 63 | 26 | 14810 | 4936.67 | 5567.8 / 5310 / 3932.2 | 0 | 0 | 0 | 0 |
| race | 35 | 105 | 55 | 34514 | 11504.7 | 12147.8 / 11038 / 11328.2 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: eb55ad10-0ede-4c91-8475-f5f34440c9cc, 1451ee4b-e099-47ae-ad5a-c2fc20d5a7a5, 522aba63-5a1c-4a4d-add6-32ed6a605949
- H-02: 9f6b555a-b320-4a78-a585-6486ddb2736e, 5a8db676-f0a2-4b4e-9f26-6f449d87ae0c, 2271e8e9-01e4-4324-a9e5-61574dfb9c0e
- H-03: 3ff7f0fe-43a2-4a22-b9de-0df78feee585, 92293719-70b0-4e91-a74f-d38072adc404, ed3cdc89-0ede-4d9b-a1c8-2627ac2e4ee7
- H-04: 16bc1fc3-0e9d-4e31-8a5e-7e0240787a88, f8115692-cdac-4471-97da-93bd81574341, 3f29b28c-94ba-4667-adfd-eb6cd6680e70
- H-05: 437ca854-a59d-415e-8091-921eb557490a, 191465e3-7fe5-44fa-bf2b-f199661b537a, 532bf40e-7c43-4a58-a0ee-a43709b49262
- H-06: 7f481b8b-fe3b-4ba3-bc66-82e762d52ea6, 02b11ae0-44c0-48a7-8fbb-01f690374ab1, 8ee0114f-16bb-4dac-ba53-70f454ba69ff
- H-07: 3439f549-b067-4ea8-a03b-0db3baadc0ea, 2b61a07e-ee00-49b5-bb82-7b141f339589, 00fcd4ce-393b-4227-9bf1-e1b4ba7a58ab
- H-09: d07550f4-5321-4ad7-9f3a-a54e25601302, a4e59162-305d-43f8-a3e7-07d97aa70ba0, a85e0f88-a65b-497a-8975-3985b6cb9ff1
- H-10: 708bffbe-01ce-415b-9068-22ecedffd278, a0dcd64b-4426-4564-b653-f6ca323a4057, 2defbbf6-cc92-41eb-b385-8a838f305805
- H-11: 5b9a7a2d-3e4d-4c49-aa53-1793887ea26f, 6d50c4fa-2858-4379-83d4-b72dd088fafc, 5f3cb7ab-7105-4738-b0aa-02c8d71fa3f0
- H-12: cda15518-68d4-4ee1-a886-8f7790e1ed6e, 21de26cf-551a-4f8e-b1e7-08733af2bf30, 62f5a16e-fbf9-4416-b91b-6464e558b98b
- H-13: af38d786-b26c-4192-88c4-57d172a4fdf2, e48521b3-3333-443d-819a-ce539e82df77, a9c44607-8ef3-4195-8d8e-e763a1d4e15d
- H-14: a72d5766-3408-4141-bdd1-3690316bfa46, 3ef18774-db61-4697-bba7-80d7d38fa39a, 54b2e2d7-163c-423a-a444-681acabcbd3e
- H-15: fa680afe-9e0b-4340-9015-583a69eab1ea, 5baefaa3-b6c7-4633-8f8c-e10dc2d3406c, db3be258-8c4a-40ca-935a-7b7dc0c9d13e
- H-16: da2404f5-49b6-4b17-9485-5e4de9ffbab6, ca9dbfdb-4405-40b8-86d4-82571c113648, c06db5dc-7bbc-4381-906a-273d45110bff
- P-001: f17134ae-db9f-4dc0-8986-3580aaf726be, 232e9b67-27bd-425c-8f41-8e4906248fa1, ab7705ac-1b4a-402b-b30f-7052d83a1972
- P-002: f414b4f7-a780-4bd8-8d69-bdc59b6c0c3a, 0a3568fd-2295-405f-97d7-7b47d1a979d2, b6ef5f80-4feb-410c-8008-635b1215555c
- P-003: c9faca88-ea0c-4362-8a54-cd9fc38a942c, da39f0b0-ef1f-4327-95e2-1dd4cb375e87, 9654ac1c-4cea-44b9-890c-057a1fe17866
- P-004: 7f3a87bd-16d9-4d90-a4c7-8f7ca8504699, ce00e783-5353-4819-b427-699344832898, 03764579-c2cb-4bd3-a4a5-2f6a0fde4d2d
- P-005: ba41b1c1-b00a-40b5-83f2-b4dcc8ca952f, aa302acd-fa19-405b-bc43-154951df2dcb, cd801a88-ee95-4350-815b-11fcc844163f
- P-006: 0f3a5347-a6e3-4dde-bdc8-7d062ef34a98, 54bb67f7-79da-4d57-8b91-6379b63dccf5, 5eecccbf-1397-4cb2-9a77-e3909a044601
- P-007: da9a4191-30a0-416e-b3c2-4b5e5fa9954c, 788b78e6-a181-43f9-a9c1-dfd32818f19c, 5bbcae76-b071-4d37-a168-b1c038bbc066
- P-008: 98830b88-a2f3-4d17-bec7-3413970ce5fa, c2ec8af1-429a-4a7a-8e04-86b7c7ef24ad, 1280cefc-81f2-41e8-ab8f-3ba4fa56494b
- P-009: b3eff9b1-64c3-4e67-bda6-069c93ee2dd2, ba46aa2b-2cba-418b-bbe9-fac6b176e9ef, 0e3371b6-6ea0-45a3-8a8d-3153732268d6
- P-010: c33769da-5791-4bae-9390-84a20a4e1d9d, 8b5b44f0-1b0d-4261-b1e1-48c00c3b33a4, dc1e0e95-03cf-4b29-99d6-d4cf9073d878
- P-011: 7986e4ab-9089-4774-b930-d2741e7a018f, b5f2e648-519e-474a-8b96-4aa1f675d488, a5e1cb6d-0f39-4333-9a36-9fe3f460dd77
- P-012: 256f2b55-dc8b-46c1-8ede-fe7133af01b3, 0b67e947-46ca-46de-9485-6235387bf4c3, 38921db4-d47a-4101-87ef-35b1526a0e14
- P-013: 3eaea34a-682e-4d7d-af19-2a6587871391, 2519a73e-e5fa-4b1f-b9e7-bf0ec05e66c4, 64055999-61c9-4648-a84f-a04e43aa29ad
- P-014: c50f7c20-cad8-468d-9c1c-6a482ae49608, 48a4c156-fcf2-48e7-972a-c14479b504e4, e503202c-46af-4ab0-acc0-87a6cd5b84b5
- P-015: e1d14460-bf84-4d21-af06-19f617a400fb, 9d5d7939-3f1c-46f5-84b2-c73aa4e7d391, c0d766e8-baf3-49c0-ad33-355e9213d0ab
- P-016: 9f0e3373-41f7-463a-bb9d-ae1e66562397, 8cdb78cf-8807-4c05-9d4f-841b356a0349, 699cfd4c-22c2-4ef1-8571-e8098ed69c15
- P-017: fed4ab2e-ad3a-4106-8fdd-979a13ca98a4, 31f23cf4-58c5-407e-a365-fd1a4c7f1275, ed82b02b-be76-4ffe-8737-1a8c29e73e2b
- P-018: afb91f19-9960-4027-b4a4-cc6235cdc12b, fad7b4a4-c4e6-4ab6-bbb6-99c170ead275, f6a62070-2409-4cf8-909c-1f3e9aeb2030
- P-019: 4be64eca-790c-40e8-88f0-4a4d1e54b263, e60c36a6-1755-4d78-872f-feabccb54c7b, a62e60fe-07fb-4a7f-8826-4d7c9b5247df
- P-020: 7d031c65-1084-417f-aa72-5968556b771c, 26645f60-1934-4a12-9989-944cc8867d8d, db886f7e-9a84-4960-ab7a-9b2698b7207f

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (42/42) | 100% (63/63) | 100% (105/105) |
| b_needs_first | 100% (40/40) | 100% (55/55) | 100% (95/95) |
| c_short_turns | 93% (39/42) | 89% (56/63) | 90% (95/105) |
| d_quoted_prices | 92% (36/39) | 93% (50/54) | 92% (86/93) |
| e_terms_fact | 93% (25/27) | 88% (38/43) | 90% (63/70) |
| f_asks_decision | 100% (39/39) | 100% (54/54) | 100% (93/93) |
| g_clean_order | 100% (29/29) | 93% (27/29) | 97% (56/58) |
| h_discount | 100% (39/39) | 77% (41/53) | 87% (80/92) |
| x_no_push_after_no | 90% (9/10) | 90% (26/29) | 90% (35/39) |
| quote_discount_explicit | 100% (39/39) | 100% (53/53) | 100% (92/92) |
