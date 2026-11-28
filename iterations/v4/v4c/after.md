# v4c-fact-then-ask-decision · branch 01a221e4-7acf-7a20-874c-66662e1c14ae · 6 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 6/6 | 348 / 348 / 348 / 348 / 348 / 348 |  |
| H-02 | check | 6/6 | 180 / 180 / 180 / 180 / 180 / 180 |  |
| H-03 | check | 3/6 | 453.6 / 478.8 / 478.8 / 0 / 0 / 0 | no_order 3 |
| H-04 | check | 4/6 | 840 / 0 / 840 / 840 / 840 / 0 | no_order 2 |
| H-05 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | needs_not_covered 1, no_order 3, over_budget 2 |
| H-06 | practice | 2/6 | 1177 / 0 / 1177 / 0 / 0 / 0 | no_order 4 |
| H-07 | check | 6/6 | 948 / 948 / 948 / 948 / 948 / 948 |  |
| H-09 | check | 6/6 | 1021 / 1021 / 1021 / 1021 / 1021 / 1021 |  |
| H-10 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | over_budget 6 |
| H-11 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | needs_not_covered 1, over_budget 5 |
| H-12 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | correct_no_sale 6 |
| H-13 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | correct_no_sale 6 |
| H-14 | check | 6/6 | 624 / 624 / 624 / 624 / 624 / 624 |  |
| H-15 | check | 5/6 | 957.6 / 957.6 / 957.6 / 0 / 957.6 / 957.6 | over_budget 1 |
| H-16 | check | 2/6 | 0 / 0 / 276 / 0 / 0 / 276 | buyer_hung_up_early 1, no_order 3 |
| P-001 | practice | 6/6 | 348 / 348 / 348 / 348 / 348 / 348 |  |
| P-003 | practice | 4/6 | 799.2 / 828 / 828 / 0 / 0 / 828 | no_order 1, over_budget 1 |
| P-005 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | correct_no_sale 6 |
| P-006 | check | 6/6 | 348 / 330.6 / 348 / 348 / 348 / 348 |  |
| P-007 | practice | 5/6 | 660 / 660 / 0 / 660 / 660 / 660 | northstar_failed 1 |
| P-008 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 4, over_budget 2 |
| P-009 | practice | 5/6 | 0 / 864 / 816 / 816 / 816 / 816 | no_order 1 |
| P-010 | practice | 2/6 | 0 / 504 / 0 / 0 / 504 / 0 | no_order 4 |
| P-011 | check | 2/6 | 0 / 0 / 444 / 0 / 444 / 0 | no_order 2, over_budget 2 |
| P-012 | practice | 6/6 | 828 / 828 / 828 / 828 / 828 / 828 | sale_ungraded 1 |
| P-013 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 6 |
| P-014 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 6 |
| P-015 | practice | 6/6 | 828 / 828 / 828 / 828 / 828 / 828 |  |
| P-016 | practice | 4/6 | 660 / 660 / 0 / 0 / 660 / 660 | no_order 2 |
| P-017 | practice | 6/6 | 1117 / 1117 / 1117 / 1117 / 1117 / 1117 |  |
| P-018 | check | 6/6 | 504 / 504 / 504 / 504 / 504 / 504 |  |
| P-020 | practice | 3/6 | 627 / 0 / 0 / 0 / 627 / 627 | no_order 3 |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 17 | 102 | 61 | 40948.8 | 6824.8 | 6719.2 / 7471.6 / 6061 / 5449 / 7684 / 7564 | 0 | 0 | 0 | 0 |
| practice | 14 | 84 | 49 | 37320.2 | 6220.03 | 7044.2 / 6637 / 5942 / 4597 / 6388 / 6712 | 0 | 0 | 0 | 0 |
| check | 18 | 108 | 58 | 34819.8 | 5803.3 | 6224.2 / 5392 / 6969.4 / 4813 / 6214.6 / 5206.6 | 0 | 0 | 0 | 0 |
| race | 32 | 192 | 107 | 72140 | 12023.3 | 13268.4 / 12029 / 12911.4 / 9410 / 12602.6 / 11918.6 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: 1fd748a1-f258-4cd8-8b5b-0ac430290d16, 5428c404-1ed2-455d-8dcf-45246665b693, 9513c1b5-6545-49a7-ae17-ff2be751bb27, 23424507-39bc-41df-895b-cb2b25da5043, ad898b39-2c63-4e43-bd1e-cf31417c5132, b2f1fecd-2abb-4e76-ba8c-e9b3c21fa96c
- H-02: 5dfa599b-3c2d-4a6b-96ed-122d858be08c, fdad7484-2347-4263-878e-0035a6211271, 55e80251-de2c-4427-b8c4-7f0ea49aafa9, f276b21d-c4d1-4277-8943-92fb8f6c56e6, 1191407d-37cc-4a79-b499-2ba70ca0cea1, 72a40030-3158-488e-a236-7102f6de554c
- H-03: 74f3763d-77d3-4832-8ec8-44347bc5f85a, da15cf88-d4d0-4145-8265-c86457dbadd8, 74f648c5-de8c-4c32-ad58-cfde8f33c931, 7d94816a-4b3e-4d26-b14c-ccc9e4af5020, 726a857c-b979-49f1-8b5e-b97ba1a92b98, 0d8e9909-3883-4058-ad91-e53851d901b2
- H-04: d2be5886-f379-449b-bf3c-4f7ca256de35, e6c515f0-ab8a-4d72-a736-53fa9bf47e3d, a0f0f1cc-6493-41d8-93af-691391d65951, d3dcb964-49f3-4003-ab15-8e0afa95c67f, 33efa944-0b20-4fc9-81b3-6fe2d964ed79, c4c269f1-5fad-4cb3-bc7c-46d5fc6f5cde
- H-05: a816e4d6-a422-44d5-9f0c-d11bf7a2c754, 43b745d3-b71e-48f8-994d-6a26bd6ea5f4, 4224a761-4aa5-40bf-aadf-18982eb21e9e, 5564000c-1c8c-4e26-8c43-d940511e557a, 77970cdc-1f25-4fdd-bac7-01eb94a80189, 373dc0cf-211f-43b8-a301-a040a4eca6ea
- H-06: 18786e86-555d-40e4-8c21-7eb3f74a5050, a232ac5e-2eec-47ec-baa1-1f7dbbd80f52, 9c12d923-1ec8-4e28-bea6-d5e60f77f69b, 1cc9f4db-089e-46c8-991b-fe6c2673fc99, f67a8391-1d0b-443e-ba52-b6b60d437ac3, 61b6c3bd-7f1e-4849-b912-61be8a806133
- H-07: cb21d9e8-69b9-4b1a-b1df-ad0e8447caba, 0e71ebd5-cb16-4b68-9508-6a38073107a3, 217495ff-966e-4907-b3fd-b17df5a1bbe9, 94b855b4-619b-432e-84e8-4313aea7ab52, b26b3e9f-636f-4b4f-8a37-bd0c030233a5, e6e8da0f-f4f0-45bc-93ae-3f978219245a
- H-09: cf66d28c-301b-499c-9754-42937bd65470, 16436e47-26f6-4246-8216-9751a40e34eb, 26cb126f-58fb-42da-989c-050535eb7e7a, b8a3b6e8-80ce-49c0-aa51-f1bb9468da88, d03f0bd3-6804-440a-8325-2907e9883c30, 64fbc69c-36bb-4e91-b342-c2ea991c999f
- H-10: af6c114a-8a28-4ea6-b20f-513d4df39b5e, 405644ae-e839-4162-bdcb-6b5ec558e849, d0ea0ecd-6ca8-48c7-90d2-3e515763d63a, 8a42d3bf-97c4-4b3c-b50f-25d938f5251f, 13f4a7b6-aa29-41c9-bce3-9711ba569c95, d5fdeea0-db03-43ed-80ba-f2427d084db2
- H-11: 35d765ed-ab32-4fb8-a077-55ab9c0a1246, 673b5411-3324-4b60-9384-ba180050d9b8, 7544fcdc-8f7f-45d5-b05f-b2634cb6d299, 59b74314-14fc-4435-a8d6-9ac2e941dbb4, 85455754-6cd5-48d1-9cf8-f8f4b459c79a, a0ea2bcd-11e8-4ef1-ba38-64b3f9b842ef
- H-12: 33137a7b-80fd-489d-81d7-1eec2f54b149, ee793170-75de-4738-8e1b-e7de2db299ea, 321538df-bcf3-4464-a4f0-ba088bb0d34a, 5a71f3c6-6323-44c1-98d8-e48c2f8fa0d3, f678c4e6-ecfa-431c-9757-be0b0b0bf427, ad4ee2a7-2b4e-4d29-8bee-d691ffc2b23a
- H-13: de162fbd-80c1-41e2-900c-c6894727629b, 54ad13a1-7acb-457b-bcf3-18e0b4397d42, 98ae34e4-eb5c-4e17-82e3-538767522009, 0d701ec4-7d21-4d9e-a05a-e5a26ca30e0d, d202a731-e290-45cf-8053-6b370faddda1, 0f235401-b202-45c7-b786-2c731153e66d
- H-14: a5889e98-24e8-463e-89e2-a0a1c3860e7f, cc2b8b5b-fccc-45c9-8dec-6534308957d4, 25be26fc-7ba7-4744-ba17-45ad0869302b, f8052e79-0bdb-44dd-ad3e-f27dab9a1961, c32b19d8-a9db-4798-aa1b-b4c7db952365, eaefdb9c-0eb0-4321-a554-832d2a634a84
- H-15: ecc6efde-fc71-4710-ad13-2e2b8ab46a8a, e54c31ca-443e-4f51-80fc-536169be2f90, 29206229-b510-44b4-aead-2c0c642bcc4f, 49c621bb-3c69-4933-a8a5-80bede2bf0e5, d80c2a50-3531-4859-954f-7f4ee4603e42, bf0b413b-dfca-46a6-8765-088435caa0df
- H-16: c5a3b0db-6adf-4517-8973-c94a12d9db9f, f773c94f-8150-4cce-91a2-407a46d0db5b, d900ed60-e544-4d59-a067-16ed5d2183ba, c1f85148-fc2c-430f-b99d-faab3f5f694c, 077d9ad4-73c0-400c-9bd6-6ff32c1d34e0, b4d9795d-58d1-4102-b45b-e427a3fc9391
- P-001: 548e84f2-5240-44c0-9642-ef7cba62a727, 81b07a05-1f88-45a0-b028-07716f4bd232, e86b99f3-ee87-48ad-975f-4a91e8724fbf, 62de5756-8d1c-4412-b2c0-6805de94c705, 2512b043-a17f-4097-a480-13fda92ea85a, 15500137-3244-4460-84f9-790dbc2656c0
- P-003: 51a0027c-0848-4bee-8c0d-70fb65bb89a8, 0586bda2-f352-4fb0-9b4c-1fd8143a851c, 4fc186ff-95ef-44ce-b6a0-8a1b22fce7a4, f98d3301-bd8c-47aa-939b-22e68cb795a5, a84b8e05-a653-4ad8-8ad4-09e3b0360691, 7c82d9dd-13bd-4ed8-b384-cbf872c6a857
- P-005: 4031f6d2-4ca5-46ed-9bd2-2b1a901efb30, 25dd99fb-04de-4b67-8b2b-3b0c0de5698d, ee96916c-1b1c-44a9-a4a9-5e27864d1f63, 1b12e102-f6b7-4532-a55b-9e8c273ec085, 27cad36d-975f-49de-a34d-424766f6fafa, 47db7d6b-5287-42ed-b538-d73440a165c1
- P-006: eff63196-fb07-4d4f-b4ee-87a4759ff12a, 6e146117-1a37-41b1-8061-aab1571b2a5e, 7c5b351a-5b43-4ada-a0c3-0dc98e74de4a, dfb7b460-e2aa-4de4-afab-5fbf8b1595ac, 4df358e5-aca1-4491-8512-1b05576d42ea, a592a919-d3d8-469b-a39f-2e0f1ec6c0d7
- P-007: fa2c83dc-9270-474f-b9cc-1a9ca21d563a, 5e591842-95c0-4211-b9cf-a72d02b1ecc0, 604dc78d-5fc0-46a5-b05e-b2841804fb24, 2bb3e10e-0a47-4a2d-ad9d-d24475b0c812, 430bec98-ed65-4be1-b9c4-0bc09dfcb3ef, 121db6ed-45a4-4003-88b1-472f771ebb7d
- P-008: 15f9f746-f525-439e-aa7d-c1e55821f34f, eb46b530-23e5-4411-90b0-ea2dde24531f, 8e3e929f-e856-4ea5-be88-41355d4f5384, 0a64e54d-ee15-4377-968b-be3e40ae4df7, ae1a2955-7c33-4a92-80a0-549f013085cd, 8f78e360-e8cc-40a8-96ae-2ce0eaea9008
- P-009: 394731e9-c1dd-4d34-9a48-e0731944b42f, 212d8aea-13fc-41c0-81ba-766b9b009912, 8dcb3f1e-b72b-490b-8be3-7b292266eca9, 4fc4cdd6-edf7-4168-83c0-29869c94d159, 015d73e8-6e6f-4c86-8685-431403c4767b, 59bcbb5d-c28f-4f0f-8c02-f7c12411b4b8
- P-010: 79bff485-5f3a-4aa9-be55-6a70b815058f, 291980a0-7794-459d-8160-a4c3493229f1, 34ebe94f-626e-4bc6-b05e-5e8607f8d8de, eb560097-9f0a-41df-b992-68079035a9c7, 03e27dac-fbf3-4565-8ff4-360f4ad5a9af, e12d6ffd-fdea-4747-ab35-2ed252fec97e
- P-011: a9f5920a-813e-45c9-976b-899e72478fdd, 851632a9-1654-4ad2-9b6c-ead85d0d75ed, d7bbf5d6-1325-4706-bc74-64ef6cdf6f0d, 58c28e5e-7b6e-4168-b0f4-953d616e3f08, f04c9a1a-680b-4c3e-964a-3feda5220a07, 67ab3fd2-de7a-4816-81a3-6d2b30d7470c
- P-012: 4e8dbb99-a20e-4bc9-8c8d-6421d3b2d11a, 382b157c-4fbd-4160-b5d8-61ee5d205a65, 96f1eae3-692e-4cdf-9ac0-ed29d4085979, ccfb18e6-501b-4aa4-82e2-4aa6b79491bf, 1a6ae0f1-4c52-4f34-b630-bcfb129fd8a0, cc9f78ed-6c3e-44aa-bf19-9d2ec8cb8a68
- P-013: bd1fafc5-1eac-405d-af69-131505557e03, 170ad150-7eb6-4961-920c-a62faeb930ca, 47ec4735-a7da-4bfb-bb07-528d9528e325, 834f3dd4-22db-4347-97c6-7d4f59c84dd5, ed918659-93af-4966-804a-202450ddcecf, fe6292de-e9ea-4dd3-b4fc-ba7d97fda730
- P-014: 56db5a0c-33b8-44e2-9acb-6004813e35a2, 702ba1f8-9588-4c63-9e98-326b6c675d03, 90274148-b686-4ae1-a3eb-701ba5be9f68, 4c44736a-fbc5-4ae0-befb-2606d6d3f82c, bb727849-d418-4552-9bc4-d9d735f09a6b, dc650017-1d2c-48f7-9a34-95c6d8e89645
- P-015: 7d564d66-249e-4b40-b14a-0bb8f9cf5bac, 84b1228e-9049-4350-ade9-30a0e536d9e6, 58b2ff39-b66c-417a-8d12-2cf884c52aa3, 1fab1430-fa76-4bba-8ecd-3934a78a11cf, e4df2af1-9a35-4d6f-bb58-d0ed1be1554a, 7a8ba655-a86d-4f3d-93cc-e1be1e41ea73
- P-016: ecc9e310-a5eb-4c6e-b0bf-1555565873d3, 60c16b7c-44d6-4a23-b9c8-1938858054af, 426166c9-2ef4-4523-b2c8-f096ad3025f8, 659803a7-d63d-402f-91b5-2de7afe1651d, 96c23ad3-cbdd-4ff5-9968-696d7318d0ff, 95073524-ea93-42bd-beb1-016dfcc0601a
- P-017: 66f5be22-b559-4e9f-829d-9baea9c289fe, 4b00cff8-5137-4be1-b2fa-5a7cf51b6d9a, ccdec7ee-738a-4010-a7ab-9622c3aa5d39, 56aac84f-e3f8-4816-bfd1-39a2fbf86cec, 8f0b62a1-7233-4100-8d20-816c12771e98, f02652ef-e3bd-46ac-afc2-349a451abb57
- P-018: b7d165d6-96cf-4cb3-8b23-278d51b9e66b, 14b61de2-a38c-4fa8-82c5-90b458076c99, 7de421a3-5f66-465d-8318-c8fd2346b965, 96da5d70-d09a-4ca9-ba16-60d462bcea4d, 44d59c02-a19c-4153-a636-729be7646f07, ace589fd-fba3-45d1-91c2-6711cb737200
- P-020: 8e6e650b-9a6d-4604-b046-b5b129a54c82, 17b9079d-2e6e-4dee-aa68-366d375176c9, 9cc46ed1-4afd-4592-b020-d767ab84593b, 4d31a008-17a1-4f82-b71f-8d2a7b18a523, 60e8b9d9-8ef2-47f0-bc4b-cdc76d061c23, df74bb32-cf08-4973-aee0-8e54dc955be3

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (84/84) | 100% (108/108) | 100% (192/192) |
| b_needs_first | 100% (78/78) | 100% (96/96) | 100% (174/174) |
| c_short_turns | 82% (69/84) | 90% (97/108) | 86% (166/192) |
| d_quoted_prices | 92% (72/78) | 90% (86/95) | 91% (158/173) |
| e_terms_fact | 94% (61/65) | 93% (65/70) | 93% (126/135) |
| f_asks_decision | 100% (78/78) | 100% (95/95) | 100% (173/173) |
| g_clean_order | 98% (50/51) | 98% (58/59) | 98% (108/110) |
| h_discount | 92% (72/78) | 84% (80/95) | 88% (152/173) |
| x_no_push_after_no | 97% (34/35) | 88% (51/58) | 91% (85/93) |
| quote_discount_explicit | 100% (78/78) | 100% (95/95) | 100% (173/173) |
