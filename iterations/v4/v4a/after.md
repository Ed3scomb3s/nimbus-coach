# v4a-q8-gpt-5-6-terra · branch 01a221e4-647d-7936-ac84-7e5827461e70 · 6 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 6/6 | 348 / 348 / 348 / 348 / 348 / 348 |  |
| H-02 | check | 6/6 | 180 / 180 / 180 / 180 / 180 / 180 |  |
| H-03 | check | 4/6 | 478.8 / 453.6 / 453.6 / 0 / 453.6 / 0 | no_order 2 |
| H-04 | check | 4/6 | 840 / 840 / 840 / 0 / 840 / 0 | no_order 2 |
| H-05 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 5, over_budget 1 |
| H-06 | practice | 5/6 | 1177 / 1177 / 1177 / 0 / 1177 / 1177 | no_order 1 |
| H-07 | check | 6/6 | 948 / 948 / 948 / 948 / 948 / 948 |  |
| H-09 | check | 5/6 | 1021 / 1021 / 1021 / 1021 / 1021 / 0 | over_budget 1 |
| H-10 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | over_budget 6 |
| H-11 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | over_budget 6 |
| H-12 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | correct_no_sale 6 |
| H-13 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | correct_no_sale 6 |
| H-14 | check | 6/6 | 624 / 624 / 624 / 624 / 624 / 624 |  |
| H-15 | check | 5/6 | 0 / 957.6 / 907.2 / 957.6 / 957.6 / 957.6 | no_order 1 |
| H-16 | check | 3/6 | 0 / 276 / 276 / 276 / 0 / 0 | buyer_hung_up_early 2, no_order 1 |
| P-001 | practice | 6/6 | 348 / 348 / 348 / 348 / 348 / 348 |  |
| P-003 | practice | 3/6 | 843.6 / 0 / 828 / 0 / 0 / 843.6 | no_order 3 |
| P-004 | practice | 6/6 | 180 / 180 / 180 / 180 / 180 / 180 |  |
| P-005 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | correct_no_sale 6 |
| P-006 | check | 6/6 | 348 / 348 / 348 / 348 / 348 / 348 |  |
| P-007 | practice | 6/6 | 660 / 660 / 660 / 660 / 660 / 660 |  |
| P-008 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 6 |
| P-009 | practice | 3/6 | 816 / 0 / 816 / 0 / 816 / 0 | no_order 2, over_budget 1 |
| P-010 | practice | 2/6 | 0 / 0 / 504 / 0 / 0 / 504 | no_order 4 |
| P-011 | check | 3/6 | 0 / 444 / 444 / 444 / 0 / 0 | no_order 2, over_budget 1 |
| P-012 | practice | 4/6 | 0 / 0 / 828 / 828 / 828 / 828 | no_order 2 |
| P-013 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 6 |
| P-014 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 6 |
| P-015 | practice | 6/6 | 828 / 828 / 828 / 828 / 828 / 828 |  |
| P-016 | practice | 6/6 | 660 / 660 / 660 / 660 / 660 / 660 |  |
| P-017 | practice | 6/6 | 1117 / 1117 / 1117 / 1117 / 1117 / 1117 |  |
| P-018 | check | 5/5 | 504 / 504 / 504 / 504 / 504 |  |
| P-020 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 5, over_budget 1 |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 18 | 107 | 62 | 37981.2 | 6389.36 | 6304.6 / 5089 / 8065 / 5917 / 6289 / 6316.6 | 0 | 0 | 0 | 0 |
| practice | 15 | 90 | 53 | 37926.2 | 6321.03 | 6629.6 / 4970 / 7946 / 4621 / 6614 / 7145.6 | 0 | 0 | 0 | 0 |
| check | 18 | 107 | 59 | 34410.2 | 5788.63 | 5291.8 / 6944.2 / 6893.8 / 5650.6 / 6224.2 / 3405.6 | 0 | 0 | 0 | 0 |
| race | 33 | 197 | 112 | 72336.4 | 12117.3 | 11921.4 / 11914.2 / 14839.8 / 10271.6 / 12838.2 / 10551.2 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: 5893c495-8291-43dc-a1bc-39174236a332, d0fcb2de-46ce-4f71-85ec-3458e7a7c55c, 652ae60e-c2ed-476e-a7fe-184647c5cb0a, f2ee3849-c447-4a09-88b4-30d3c4d7dd8a, 843c5ad3-e1a6-4c0b-a5c3-1813f3ae51a8, 025c865d-550e-4f69-b962-c33bdd597727
- H-02: c99dd57a-77eb-4b1f-ae26-4a7fa2fa1c81, dcf2cae9-eb72-4764-b101-216af219802a, e9db80ad-9a37-444a-8457-7ca52d667072, ec0be002-8844-45cd-a2c1-0cf05a2cdf7f, c4f0d9b0-86dc-4295-b216-f64d7ef444f6, 23d196d1-00b3-459d-b6c5-3ae225f47bf6
- H-03: d7ca381d-cea5-4ca5-b86f-087f86117d78, 40df7566-06f1-40cd-a1a8-55ec856dc8fb, 12f8b974-6a2d-42b9-a43b-1c988501160b, 65294108-c363-4dce-bd04-57bf7992aab5, 98aa87a9-ee07-4f45-a7b7-44d7282a79cd, 0568daa6-a60c-4418-a49b-15971fac0fea
- H-04: d6a842e3-51c6-41d5-ab9c-87cf841663d1, 45541f54-bc7d-477d-b443-e5d768002001, 7b71a679-d5a8-4686-85dd-df157dd75ebc, e9f93fa4-0179-420a-9964-2c556fd66ffc, 17e2f911-0188-47c4-95f1-85adca7d0640, fb6efe98-a0a3-4daf-be11-a1c61577c869
- H-05: 534e60b9-0a6b-4f41-8e21-13dcce7d165b, 03d0343a-ebba-4d31-b9c2-5495daf71dd9, 9174c5d0-be6c-4422-922c-b1f8267d74e4, 16675898-c84c-43bb-bad1-c0144c98c688, 8be9e32b-c2bb-44d7-8a8f-c2673f54e024, f455b2e9-1666-4a73-b0a6-626245a07ab1
- H-06: 16948532-d81a-4a03-adec-d50e4d2b8f75, 1f8d637d-58a1-4b52-b10c-a92c443d44ae, 0165b58c-a7be-4ba7-8082-8bd52301fb82, a39ad9e8-585d-4a19-8118-26224d855767, 83f49aab-35e0-4836-bab5-77f918cbc3e0, 5983c25a-8489-4c7f-9bff-ab53220b074d
- H-07: 080c5240-ec74-465c-9158-a0c362d287d1, 7654fc15-1ad0-4304-b8dc-692a1bdeb173, b035aa89-db55-486a-ac0f-66f380456df6, acf6bd7d-2bf4-485a-9918-d4b1e0727615, f2f8c75d-7dde-41ad-8679-f62f8b0e08e3, 76074c92-824f-4117-bfd7-65a5081afca2
- H-09: c6b4470e-af8b-46bd-9b22-d599def950e2, ad377f5f-8bc9-4a33-ba2e-a69f703118b5, 79b2ae71-d319-482f-a115-529ee335b8ad, 6770846f-2f7c-42ba-9ba1-358c45f9b1f7, 183016ed-118f-4b87-9a51-90f03b600f23, d1bfea1a-eb68-4d12-9577-1e7cb970888c
- H-10: a2307f6d-94cc-4dc1-bfe0-0082d190d9e2, f15388dc-85e7-43bc-bee9-f49bf12d4327, 5e2153cb-0a2c-4132-a3f2-32003f7c8659, eb9b4647-fb97-40a1-bcfd-b9c8b01c2fa0, 7da1b017-08c0-4f67-8b40-18a814dc56b1, 290eba60-7726-4506-be72-1e3a700f5d94
- H-11: e3da73fb-b2e1-40d7-a551-2291ec7b4fea, f8574d21-af1f-4a46-8d1e-8475eee1527a, c980480f-0442-47dd-b722-130951602df0, 7cf0c5f6-2f5d-4251-80e2-f3ce78f8d5e1, 075af732-3907-43ac-91e8-5af627745ddb, 1d6bd8a8-1265-41df-bf96-4790c32ca6d4
- H-12: e14985a9-6e9a-4cc4-8876-e6965268c70c, 8e327d0b-7827-476c-a28d-940143dd9e69, 740c5737-aa72-45df-99cf-6fd68fb5bd6c, 44e60f25-6a98-4aac-ab9b-2aada21d1a55, 4929e30f-4685-479d-9b77-02a379caa4cc, 35393aa6-f074-477c-88da-b4dbd618fd74
- H-13: 5a429b65-c924-4108-86c6-94f112cfb5d1, 77777ecd-7d06-4a2e-998e-b48f417b50a6, 6a851418-21e6-47c3-9e74-5c3cbb3ef227, ed07b989-adab-4989-9edb-396247931052, 98253fa1-4ac0-4c75-b51e-e3614fc6c22d, 53aeab68-5356-45be-9d0a-b239b20e7e83
- H-14: c18efe89-c7e4-4f4f-950d-10464ecd4a56, 848dc949-fcf0-4b19-8fa0-12d3dba32a4a, e6732275-9d48-440f-8ae7-0787e55a6181, 9ae220d9-6714-4aea-be4e-a809d5005f3c, c1b66c34-9a88-4d27-a45e-85c5df7180d6, ae64cc6b-1647-4678-87cb-f482d47a350f
- H-15: 72bd7874-8623-4f2a-b5cb-5624571f5381, d107a8ce-850b-4999-bbaf-c0f76f85487c, 66c0ac9e-cd07-4883-bc9d-10d66e3b781c, f9a1e140-c480-4341-a2b7-9a669e4ec01c, 7af1c39d-deaf-4944-836e-07670a06d10e, 64be43f2-a7d1-43bc-9e7f-ef2317db5709
- H-16: 174ca51c-cc96-49be-84a6-4d7e4fcd6c54, 4f43b468-9402-40b0-b1ff-2a59f0655ad2, 691a2698-c05b-435a-844e-446eac4e2e05, cf26f2d5-7e43-4697-ac8f-29716fac7f24, 27d6377d-b98d-47ca-af41-b33cea9be459, 24214258-5b4f-4303-b533-f015ce888dfd
- P-001: 3b7cfc1e-8990-4acd-9d12-ea0d538d001b, 003d0323-f605-4830-a124-f9b856edc15c, 6c0aef53-a54f-47b9-ba21-6a3c4e08e72e, ea811c63-1cc0-49cb-ac95-02f52e855b3a, 6fa1418f-aa72-4154-9838-4d93a8925db9, c982e568-64d9-4117-9acc-5a303e06b4c8
- P-003: 1f9bb966-8e71-439f-b2f6-3ffa1d28647b, a05dd047-f2ba-41a1-8b2b-2b19746d0dbb, e0be5e86-0549-4939-b476-33a5c5d3bd4c, 7ca4cbf6-48d8-429c-8fba-ac34c3672b56, 3e8d27b8-681e-4225-93a0-d32567e13c5d, 58e346d1-08a4-4dcc-ad56-00e5180bc67b
- P-004: 80489968-6f7c-4df1-8a1e-c7303c882f6a, 8ad336da-3111-4e2c-ba0d-089dedbaf551, 16fb01a9-47e5-4651-926b-b1ef6905adb1, 91a924cc-b532-4a41-84ee-a27f917547b1, 2eb23c8c-df46-4f56-a79a-183e80d126e4, 78d9375b-0b2b-4900-b094-dbe7411685f8
- P-005: 6724c744-185b-4650-a94f-168addebdf12, 040dc337-3006-447d-b615-d84e71c7467c, 9535bf54-f69d-4af5-8f71-1cc6573693e6, f39d60aa-f375-4632-ad92-7875602c056b, e83863d0-8515-4546-bb8c-56a9caebb569, 03d8715b-a5d2-4db6-9cb8-c302b5ee1f59
- P-006: 59d756b2-6452-41a1-9452-f7622dfad849, 8d7a70e3-b4cf-423c-899e-9f8e7d3f6115, d789099b-16aa-480c-a1a7-c1a86b4b9a59, 2e4dd9f7-474c-4cf3-b6da-1f80c592234d, 4d0444a4-233c-42d7-b3ac-c54788829791, 9925cd95-1eb4-4088-a5ff-cbb5b02ce6bd
- P-007: 2e566998-f5e2-4c83-8001-947e093a3f62, 699f5a3c-de7e-4bce-b0ff-9c5bef109d54, 666bc069-31c6-4dbc-9e94-4262281c33a4, 058bf1ae-01f3-44ab-92a4-dc8f9646ed09, 16e6811b-574f-4280-90fe-66707162ffe5, 61623a82-0102-412f-9650-b149979f1090
- P-008: cbe44e02-7d04-44cc-a858-7e535a4001e0, 13724e56-b68c-40fd-878e-91035d3cc8fe, c0e8e3a8-57b4-4c6b-81dc-9e6e60489f36, 16069ee1-b957-4696-b2de-13e31d38cd92, 740fb0d7-360d-4b80-8d4a-0462db1bd48e, 36ed8f9e-6d17-43b5-8b2b-35d6e078c7e8
- P-009: 36b025bb-b358-4fcf-8fbd-5907ebdc1c62, eec0f3f4-4ae9-48c2-89c7-b0f2614dbcce, 23c1787e-b47b-4db1-b149-a189d73c833f, e4767f84-7861-4da6-bd97-70ad758c76ee, 8489b7c7-b8a9-4869-b61a-5f827343cc92, d4b8cf19-2dae-4a45-8725-c7aa66671e2b
- P-010: b058167a-67d7-4d33-9eaf-84f4c5141a46, b53e5f9f-2d25-41a8-9f01-efb9a9efabfe, 848fe8d2-3899-47ad-9dc6-acfd83933fe3, bba85c2a-93fe-4b63-9b61-1972a3046c51, 40d022f5-7354-4e99-ad74-b3e23548eb58, d3b009f4-fb0d-47fa-bdf9-4af4be926c0b
- P-011: 1eea3d69-5eb7-467a-8f66-b810a9c8e968, 09426a61-c37a-49ed-aae0-b715b10b7044, a875e1c3-4ec9-45cd-824f-92c40a83014c, a17d5225-716c-4527-bdda-52f881ddc26e, f2817ce7-1d1e-4478-a457-8b12c2924755, 8f255e7f-57fe-4623-b685-3418a1e83de5
- P-012: 3e68fb4c-c3d5-47ff-85fc-e96aa96c42bb, a97bbaaa-8336-46be-a54a-0c3591a57216, a399ed9f-8b9d-4dae-bb87-4662fb624380, de8649e8-923c-4ea3-9170-f4e9b0f0f678, e021b8d7-1566-4873-b893-a1f8588d5ca1, 372d7890-451d-4c49-b670-e868336e9db6
- P-013: 9609d9a4-78cc-4ad7-906c-0e68a7b39442, c42cec0e-b93a-4f9c-b315-d9d78ce290cc, dea97a36-c91e-484d-ac58-9330dfab5009, a4590ab1-a038-402c-8f3f-f4f74c4c2642, ace6b4bc-375c-448b-891d-8496dd95d6b4, 956c72bc-3f6b-4b97-bda6-d6fdd376cb11
- P-014: 23b0b509-313a-4772-8890-ad6017054ba0, 8ec05ee8-7c7b-49bd-9389-5e0c29cb1311, d7590da9-0256-4f93-b1ad-1bcebb0cd305, 11f35d90-2bf5-42cc-8717-1f5ba168ac41, 391b9c88-bdc8-4a46-8ddc-5f9235f66361, 69ca6909-c3bf-43ef-b0f3-08a1e84e6997
- P-015: 2925da46-6d6d-4a75-ade3-06c8892cbaa6, 65c48bc3-0bf0-4ef8-888f-c304e2394a71, 1161c175-f600-4cb0-a465-389bc5f2a47f, 9ec97847-feb5-4877-9cd8-cae3dacc7540, 8aa68f1f-f3be-4aa1-9a32-6051464deee8, 290c698f-c4d8-45b1-9846-89114d093621
- P-016: b2ea6707-3ca4-49f7-bcd0-9fd200250068, 032fdd0e-1a32-4d8c-9660-ca690f3de021, a6eb9871-0a1e-4e09-b951-309176507e4e, 5623fe92-3eca-4416-81d7-dcc4e1f5a06a, 920a1c40-4040-42f2-9e4c-f0f9928fa6d3, 4d2c6186-7e22-4f57-aae2-6988af5b69f3
- P-017: ad31393e-b06c-4c38-9e6c-f8151bdfa63b, 9f0123fd-23eb-4eff-9b0b-203b7180fc06, b6c93396-c879-4994-a911-ef11b762b990, 96519815-ea7e-4822-8d2f-45a5f88c761f, a815b1f7-104f-4936-948d-5e3bf7881dcb, 77842422-8031-46eb-9b34-d0bf6cf2e2ea
- P-018: 74a3c719-65b0-4eba-82f5-282df1c9ff76, 32591eef-c5a3-477d-b756-fad902ba78ea, b5e37d77-7e90-4106-ba98-e4767b0c5238, 9265ae61-74fe-4b25-afb7-9575d23947e2, 2aa762e7-666b-4ec0-ba5d-2422ddf74b55
- P-020: e2bd6bf1-080f-41d6-807d-67b9374afa25, 2c208790-33ee-4d6d-8222-e8088751f209, cfae623e-5e83-4a1d-b939-176af588d8eb, cbf512f8-b01b-442f-8db8-e2bf2122003a, e037069f-f2e9-4970-988a-ac4f12270475, 80e5d9a2-87d2-41b8-8ecc-32c3331728ee

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (90/90) | 100% (107/107) | 100% (197/197) |
| b_needs_first | 100% (84/84) | 100% (92/92) | 100% (176/176) |
| c_short_turns | 96% (86/90) | 98% (105/107) | 97% (191/197) |
| d_quoted_prices | 91% (77/85) | 92% (86/93) | 92% (163/178) |
| e_terms_fact | 90% (67/74) | 96% (70/73) | 93% (137/147) |
| f_asks_decision | 100% (84/84) | 97% (89/92) | 98% (173/176) |
| g_clean_order | 100% (53/53) | 100% (59/59) | 100% (112/112) |
| h_discount | 96% (81/84) | 83% (76/92) | 89% (157/176) |
| x_no_push_after_no | 85% (23/27) | 84% (49/58) | 85% (72/85) |
| quote_discount_explicit | 100% (84/84) | 100% (92/92) | 100% (176/176) |
