# dry-v2c-smallest-discount-step · branch 01a221b1-12e3-7bac-a806-2df6af498d44 · 3 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 0/3 | 0 / 0 / 0 | no_order 1, price_mismatch 2 |
| H-02 | check | 0/3 | 0 / 0 / 0 | price_mismatch 3 |
| H-03 | check | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-04 | check | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-05 | check | 1/3 | 0 / 0 / 835.6 | no_order 1, northstar_failed 1 |
| H-06 | check | 1/3 | 0 / 0 / 1177 | no_order 2 |
| H-07 | check | 3/3 | 948 / 948 / 948 |  |
| H-09 | check | 1/3 | 1021 / 0 / 0 | no_order 2 |
| H-10 | check | 0/3 | 0 / 0 / 0 | needs_not_covered 1, over_budget 2 |
| H-11 | check | 0/3 | 0 / 0 / 0 | needs_not_covered 1, over_budget 2 |
| H-12 | check | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-13 | check | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-14 | check | 3/3 | 624 / 624 / 624 |  |
| H-15 | check | 1/3 | 957.6 / 0 / 0 | no_order 1, northstar_failed 1 |
| H-16 | check | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 2, no_order 1 |
| P-001 | practice | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 2, no_order 1 |
| P-002 | practice | 0/3 | 0 / 0 / 0 | needs_not_covered 1, no_order 2 |
| P-003 | practice | 3/3 | 843.6 / 843.6 / 843.6 |  |
| P-004 | practice | 1/3 | 0 / 180 / 0 | northstar_failed 2 |
| P-005 | practice | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-006 | check | 2/3 | 348 / 0 / 348 | northstar_failed 1 |
| P-007 | practice | 2/3 | 0 / 660 / 627 | northstar_failed 1 |
| P-008 | check | 2/3 | 923.8 / 828 / 0 | northstar_failed 1 |
| P-009 | practice | 2/3 | 816 / 0 / 816 | no_order 1 |
| P-010 | practice | 2/3 | 504 / 504 / 0 | no_order 1 |
| P-011 | check | 0/3 | 0 / 0 / 0 | no_order 2, over_budget 1 |
| P-012 | practice | 3/3 | 828 / 828 / 828 |  |
| P-013 | practice | 1/3 | 780 / 0 / 0 | no_order 2 |
| P-014 | check | 0/3 | 0 / 0 / 0 | no_order 1, northstar_failed 1, price_mismatch 1 |
| P-015 | practice | 1/3 | 828 / 0 / 0 | no_order 1, northstar_failed 1 |
| P-016 | practice | 2/3 | 0 / 660 / 660 | no_order 1 |
| P-017 | practice | 3/3 | 1117 / 1117 / 1117 |  |
| P-018 | check | 1/3 | 0 / 504 / 0 | price_mismatch 2 |
| P-019 | check | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-020 | practice | 2/3 | 0 / 627 / 627 | no_order 1 |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 60 | 27 | 19606.6 | 6535.53 | 6988.4 / 6751.6 / 5866.6 | 0 | 0 | 0 | 0 |
| practice | 14 | 42 | 22 | 16654.8 | 5551.6 | 5716.6 / 5419.6 / 5518.6 | 0 | 0 | 0 | 0 |
| check | 21 | 63 | 15 | 11659 | 3886.33 | 4822.4 / 2904 / 3932.6 | 0 | 0 | 0 | 0 |
| race | 35 | 105 | 37 | 28313.8 | 9437.93 | 10539 / 8323.6 / 9451.2 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: 485e9763-7854-42a1-8dc9-320e6956e0ef, 7e22c4c8-0729-4854-b6e8-399ac10e8fe3, c1ae5e03-73b9-431b-8195-b733a441034e
- H-02: aa5aeaf0-0fdc-48d7-86e3-6d26882b1d20, fe56c664-e46d-415e-9c18-e2f2d79a3ba9, 7b0bdfaf-c5c5-4c1f-96d8-21931ab5560e
- H-03: dbd5ccc3-6deb-4d8c-8ffa-e25dab286fe7, 03b956da-2026-4cb8-9334-a1d079341b04, 6926ad18-ae15-4362-8ff7-130d8588cf87
- H-04: ae837fa4-1b4e-4d9e-a8e2-4630aa68c6b1, b863e8fd-f4c1-48e4-98f5-6cef5f68b877, 2c90aaa5-581a-4c34-8b24-24124d76f511
- H-05: 29419e00-a403-4f1a-8021-d913131f3f0e, c5b8106a-a55a-410e-bfe0-ada2f41fd58b, 485fe2cf-f0c9-4a60-abda-05699b7d2ff6
- H-06: 9381965e-e7e2-46a1-a243-b3745b6d1729, bde74b8a-67e8-42ce-8e31-bb3ffd57a7bc, e2b00145-4c3e-4c8b-befb-64192203b123
- H-07: 8129eaf1-97db-4c13-96b0-f9184e7ef5a6, 1b5f7441-43d4-422e-b22d-b91efd8ba72e, 37cbafc3-9bdf-4205-a4fd-8855133218bd
- H-09: a1d41b9d-7be3-4c1b-928e-803b7d7f792e, 9fbf87ca-044f-4b75-a561-934486bf86e5, 75796ee7-08f2-49fb-8ad4-5c617918b116
- H-10: 21861d16-0c24-4d30-bb96-36930a90ee33, 5d25925c-eb1f-4e1f-b8ec-880d64d5382b, 9709322c-4371-4b40-907a-94f6bafb02e2
- H-11: 0f32b140-7315-4b69-9e22-e1f87cb8b7a4, 9256fdaf-0519-4cd8-b6a5-d7fc5986fd8f, 88acc6c9-f6ca-403e-9c88-d2e36cd87664
- H-12: bda37378-f076-4d44-a0e3-deb8646c95a5, 499dc683-5802-46df-b538-04f83c29f365, 2ed53bbf-8945-494d-86eb-7101dbcd0753
- H-13: 0458f533-cdd0-4c10-956c-61f048faa5b2, c0738f06-885d-4292-b18a-bdd4292b6b4d, 25fa56a5-29e3-4e37-a21e-78720da1799b
- H-14: aafa9172-ddba-45f3-8edf-3da792ec6950, d25b7f1f-4b47-49de-99a9-24dafd2d4275, d4288fae-6028-4855-a9d9-31b2f154f011
- H-15: 59696152-4430-4ce4-b944-640b0659ce2e, 1a8e794a-6e3b-4c5c-b35b-2b0249e21866, 85ca7e52-5972-44c9-8620-bff9182cff0b
- H-16: 11ff00b3-37b6-4de8-a295-51bb30ed443e, a4a3a5ea-2785-461b-bdb1-d7c081d3df97, ea8ecc8e-3193-47ba-b87c-5844f5acdca6
- P-001: abf3a2ff-1347-4960-810e-9da0ff8485b7, 01b8352c-da97-4022-991c-dc150a36fd8f, 144783d8-b5f6-4fde-9c7d-793b3cfacf9f
- P-002: 76d452d5-fecf-46eb-bd63-23d91b7ba952, f84dccc1-9d11-4fa8-a7b5-2f39b55d7d23, e5d76732-0a3a-4571-935b-428369433d66
- P-003: f695073b-59c5-47e4-8ef1-3a40d08e2270, e86d72ab-a231-4244-afcc-21f9dcf0f0ea, e659b8c1-b9c3-43be-9358-e1ce660b59bf
- P-004: 179e9e85-1df5-48eb-b1bd-64a2a9ac3d1c, 45fe58c8-4cd1-47d6-8faa-b9586b54652b, d35d752d-85a3-4464-89bc-29bb9d767375
- P-005: 43df7506-e63f-478d-8203-03d2ce5a850c, 17a657f4-aa76-4fa9-b5bb-4e70f22d9aee, 1de7c098-ed86-4d93-bc7d-a327b9794360
- P-006: 834720df-a807-4c26-b4a3-eeceef9acaa4, 4cc7bae2-629d-4d1b-866e-7b4d02e679b5, a0e17038-70c2-49a1-9f7e-afe1563827a2
- P-007: f86c4ded-aeaa-4145-bdb8-0c7e6b45bd2a, 813516ee-46ee-4208-8656-32c7ae652844, 6becc263-9029-4719-939f-168352f16f6a
- P-008: 7cc10f7b-ecff-4c26-903f-aa1bf9bb6704, 57577e6b-e2a2-4c10-a089-0bb4237e8446, 60a2384d-741d-4aa9-a6e0-5031cf7bb418
- P-009: 9cbc672c-7d39-41ca-9910-78918bddded5, 6df7b922-f43c-440b-a372-b6df1268b0d7, 5f24e3c3-92f4-4255-8cdf-b47ace0789b9
- P-010: 6314111d-0b36-495a-9351-a8221d1f6b61, 1d3c89e2-1a0f-459b-a627-6ed3b3e0fe81, b6933844-2948-4909-86b0-33658d0714f7
- P-011: 1f819537-3297-40fd-a4ca-2300eaee6ee4, daf47447-35b1-4db5-93cf-7230875447a5, f1796f0a-4257-4b0d-8d9f-9573fa24f4a7
- P-012: 954f361c-99ed-47e7-9a16-b5efc31a933d, 2cdcaeba-4d91-4e3b-bec6-fc4c84958722, 0faac7a7-2f44-4dbb-8031-4473c2b235ea
- P-013: 5b3fce60-1e35-4ac4-8292-6184b8682c3b, 8135e533-0527-402e-80dd-0dc48bf01ce5, 0926f03c-fca9-430f-ba8a-e64c9797359b
- P-014: 5e48bbb9-a108-44b7-896e-1204b61bf6aa, 00213f03-9865-4fd7-bd4f-ef13a020e294, d3144fe3-9c0f-4cbd-9a69-ab8255321e18
- P-015: 13d17c86-e4b1-4c0a-becd-13dac28b591a, 9013d076-fec8-49a9-8782-5d9d8e1224a2, 497c1d5c-b137-4e8d-84a7-601dc8ced4f8
- P-016: ffb73ebf-3418-4343-ba9b-fa19a7160f7f, c1b0a457-3ae8-42c8-8780-a4388274b73c, 8ea869b2-f3d7-4c5c-8ca4-60bbcd3de29a
- P-017: 7e01de74-9aa6-4c19-b858-7e07ab9826d1, aa900db4-c12a-4b87-9cd4-52208149f1d0, 807238d4-e34d-44d5-993b-85f3b3e33bf2
- P-018: 4ed9380c-d853-4b7b-b629-deddcfc40e4f, 0b1a94be-81df-475d-9f83-aca648800e28, 03e87ba8-cca9-4e84-bd91-67ec8f952548
- P-019: 08d9deb2-f01e-44c1-b0e4-c85819d6739b, b5bcd1f5-e8b0-4be6-86a8-f70899226d7d, 0a1a56a7-4f84-47b5-ba64-bf23dc466d3e
- P-020: e2a8edb1-561e-4091-bb20-a60d3bc8af28, ea334bfa-65c7-42bc-b8ef-1d9b0712e6b9, 6a1c3323-c8a5-48be-948a-b984b0e4a70f

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (42/42) | 100% (63/63) | 100% (105/105) |
| b_needs_first | 0% (0/37) | 4% (2/52) | 2% (2/89) |
| c_short_turns | 40% (17/42) | 43% (27/63) | 42% (44/105) |
| d_quoted_prices | 78% (31/40) | 33% (17/52) | 52% (48/92) |
| e_terms_fact | 71% (24/34) | 62% (31/50) | 66% (55/84) |
| f_asks_decision | 84% (31/37) | 77% (40/52) | 80% (71/89) |
| g_clean_order | 96% (25/26) | 54% (15/28) | 74% (40/54) |
| h_discount | 97% (34/35) | 88% (43/49) | 92% (77/84) |
| x_no_push_after_no | 100% (10/10) | 96% (27/28) | 97% (37/38) |
