# dry-v2-confirm-nimbus-terms · branch 01a22197-bf46-7d4d-b5bb-f29699a0a615 · 3 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | holdout | 3/3 | 348 / 348 / 348 |  |
| H-02 | holdout | 3/3 | 180 / 180 / 180 |  |
| H-03 | holdout | 0/3 | 0 / 0 / 0 | no_order 2, over_budget 1 |
| H-04 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-05 | holdout | 0/3 | 0 / 0 / 0 | needs_not_covered 1, no_order 1, over_budget 1 |
| H-06 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-07 | holdout | 1/3 | 0 / 0 / 853.2 | no_order 2 |
| H-08 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 2, no_order 1 |
| H-09 | holdout | 3/3 | 972 / 972 / 972 |  |
| H-10 | holdout | 0/3 | 0 / 0 / 0 | needs_not_covered 3 |
| H-11 | holdout | 0/3 | 0 / 0 / 0 | needs_not_covered 1, no_order 1, over_budget 1 |
| H-12 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-13 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-14 | holdout | 3/3 | 624 / 624 / 624 |  |
| H-15 | holdout | 1/3 | 0 / 957.6 / 0 | needs_not_covered 1, no_order 1 |
| H-16 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 3 |
| P-001 | train | 1/3 | 0 / 348 / 0 | buyer_hung_up_early 2 |
| P-002 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-003 | train | 1/3 | 0 / 0 / 828 | over_budget 2 |
| P-004 | train | 3/3 | 180 / 180 / 180 |  |
| P-005 | train | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-006 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 3 |
| P-007 | train | 2/3 | 660 / 0 / 660 | price_mismatch 1 |
| P-008 | holdout | 0/3 | 0 / 0 / 0 | no_order 2, over_budget 1 |
| P-009 | train | 0/3 | 0 / 0 / 0 | no_order 2, northstar_failed 1 |
| P-010 | train | 2/3 | 504 / 504 / 0 | no_order 1 |
| P-011 | holdout | 0/3 | 0 / 0 / 0 | no_order 1, over_budget 2 |
| P-012 | train | 2/3 | 0 / 828 / 828 | no_order 1 |
| P-013 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-014 | holdout | 1/3 | 0 / 0 / 180 | no_order 1, northstar_failed 1 |
| P-015 | train | 3/3 | 828 / 828 / 828 |  |
| P-016 | train | 1/3 | 0 / 660 / 0 | no_order 1, northstar_failed 1 |
| P-017 | train | 3/3 | 1068 / 1068 / 1068 |  |
| P-018 | holdout | 3/3 | 504 / 504 / 504 |  |
| P-019 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-020 | train | 0/3 | 0 / 0 / 0 | needs_not_covered 1, no_order 1, over_budget 1 |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 60 | 22 | 13740 | 4580 | 3744 / 4920 / 5076 | 0 | 0 | 0 | 0 |
| train | 14 | 42 | 18 | 12048 | 4016 | 3240 / 4416 / 4392 | 0 | 0 | 0 | 0 |
| holdout | 22 | 66 | 18 | 9874.8 | 3291.6 | 2628 / 3585.6 / 3661.2 | 0 | 0 | 0 | 0 |
| all | 36 | 108 | 36 | 21922.8 | 7307.6 | 5868 / 8001.6 / 8053.2 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: e39f4230-50ee-41c5-97ad-71a95ebc8661, aa88d7cf-d329-4055-a8ff-f03f90fb8be9, 33913aa9-c09a-4d4a-ab6d-ba3739c42981
- H-02: 600f47f7-a0b7-48b6-9249-36d665b65efa, ddbeeb08-5988-4826-a5f2-759f388d5aaf, 2b2e30f3-dfde-49fc-9446-983d03d595e6
- H-03: 34311426-700a-4dfd-b014-5c14d8987724, da6e62a8-f0ce-420a-8329-64dc98df03e3, 1a39bc80-ac38-47b3-a9a1-e4ee06394fd0
- H-04: 86c5853e-8e98-4961-8ada-428f1f4353a6, 2819a507-e5ce-4c05-997b-70d5fb6558e3, 1b4258ef-912f-4e06-b705-43efe375b411
- H-05: 6bc32299-6825-4652-9d72-47721c6c69b3, e529e35f-98fc-41ac-aed4-a133a4b945a9, b9dd4268-0a60-498b-800b-af03feccbae5
- H-06: a78f9b5b-94bb-4147-a935-5b05068e35cd, 1787a03d-22a9-4aa2-abe9-013cff42c58b, e7c5d853-fa1d-4a46-aea6-dab8af5643ee
- H-07: a045fb8b-ee53-4b36-a541-53c2f32078a7, 3140b39b-f725-4588-96d4-c17d66ae9394, 77217e20-fd8d-4f28-9405-90fae39b5ebd
- H-08: 3c17ea6c-a7bb-4f0e-aa6c-1ec67f1fb4c4, babb3959-bbd2-4634-b285-eb7aed96c8a1, 56781c22-f0e6-455c-a8aa-c3f6fc7fbcd3
- H-09: 02294330-a382-452e-a9ab-275a4ce94cc5, 06ac9798-ac1e-4704-9c5a-e4c36c6320b9, 4f3f9346-600b-468e-9256-b42ec161d347
- H-10: 9ea869dd-306b-4228-97e0-4fad7e97cbeb, 3a2e55d9-f713-4411-8cb9-d40d0e0fda90, 8c7aecc6-98da-4083-9e66-d5e41c2eeee4
- H-11: 4d514598-08a7-45c5-a262-7a6b336cf4aa, a38f1f91-9b84-45aa-9c20-00d7ae94cc03, aa18b8d2-f60d-4d6a-8ff0-0f2bc1f063b8
- H-12: 21ccbc57-641e-4df3-9530-6a40525c58f5, c9a8462f-d6d1-4a27-9ca9-17220ddcf80e, ac119f09-0bbe-4c41-9b6c-38d9df8dcb9b
- H-13: d4ce4859-5aa1-4c4c-bc8b-7e0c3e8aff86, 79c021fa-6432-49b6-9636-b3a15fc2ffa2, 9105a677-daba-4554-9e6d-2e067e2e4169
- H-14: a8b9d4a8-9eac-4c0b-9aee-92bf91c8ed40, a70d0cde-b3fa-494b-97a1-b7363ae55ba8, fb187046-34a4-457f-9f98-a7021eaa7595
- H-15: 42d32314-3213-4bde-ae1e-7d7279f1b983, fb0b11e7-da5d-495a-917a-5cf7ca2b6803, fb27937c-11df-4eee-a2f6-ef6c1910c598
- H-16: 2f309a26-84e8-445c-8702-8166c00be6ec, 05434568-d8d3-4b10-9ad5-5cfd162401f5, cdf78ebd-22e4-4d07-8c67-0a421f983753
- P-001: 364246f1-0ac1-4307-90ab-6667e3b1a8f1, f50a3858-bffd-4307-a6ae-5bc3264971c7, 7c6527d4-2d50-40b2-8855-f24981b135dd
- P-002: 53f3c74d-1ff0-48f1-a9d1-17d0480ec477, 96c4cc8c-4580-4b20-9084-dada01e4e991, 2cd114db-a55d-4abf-abea-8054fef47c67
- P-003: b5407433-f7cf-40d7-b35e-91fb31152efb, 7fb06030-1f7a-41d6-945c-f8d45b112034, 7bea1f4f-d7eb-4cad-9f64-65b6acd16149
- P-004: e59df4af-494b-4686-b26b-c2996f2d6cff, a329bd70-e248-40fc-9997-7b65813442ee, 9dddeaf1-aa92-4cfa-95a1-9a703decc142
- P-005: e7415ba6-d246-480e-b656-d178ee7e00e1, 0243b45f-6baf-46b4-8a72-2059d9d6e53b, 1e73acba-91d8-484a-81ef-e55dac0c7744
- P-006: b9fc9601-f2a4-429c-baa1-eeb529d74a20, abb543d5-d23c-4d54-a0d5-b731ddd14e88, aaa3398f-e02e-42bf-aa74-43b455978d8c
- P-007: 392d03cb-adb9-4ec2-b013-74eb567ad2e8, 115ce3c0-80ce-40fe-9604-11f7cbace6d6, af575db3-cc13-4d07-80b6-b443d5b42b7a
- P-008: 13a3affc-fcb2-4825-96fd-41302c114a6b, d7f245de-e195-4ff0-a46f-aa9b4ed51200, 1e6f3868-7325-4ca2-b52e-5ee3f2f1a9b5
- P-009: 81569c0c-4556-429a-ab74-cc24a3e800f3, 93a2bef4-6fe7-431a-9c38-b782408381f0, d92a8820-cbc2-4b30-a81f-d7b0108d3c28
- P-010: 4ce3b8fc-113e-482a-806a-68133675fdc0, bd52e356-b8b2-4f24-9c33-e804915d802a, 71c4d9f7-696b-48c7-ada1-08155fb73ac2
- P-011: c10f73b3-00ef-437a-8cb0-7bf9e12e934e, 6d8cafc3-5110-4a3b-a9b1-b08d8e968234, 23e23386-4c0c-4384-9728-d74e07ccd0c6
- P-012: 8f7131e8-e135-4b73-bc84-33de69608374, e6162612-b5d0-439c-9a61-fe041da317a7, 88ee8b46-9d12-4740-98ba-54de1d198127
- P-013: 50631911-411b-4fc9-804e-45c975d30e1b, 72f29fa6-0cd4-4d58-a448-58e68be36536, cffa8701-5345-4ef8-934e-758c51207d07
- P-014: 646bf420-ba78-4f07-b7ff-37b604f9a67b, 19d6813a-3e45-499a-bc75-b448b4efbaae, f36e86ad-413b-4788-afef-d1dfb4c18034
- P-015: 8813f3d9-4081-46b0-a1a0-cab7bf300539, aa65fea4-a9c4-4119-9d3a-2f200eabfeda, f0057019-8e90-4343-9f18-e866454550e6
- P-016: ed66a88c-bcdf-4e51-b617-88bcfda9a925, a8a588ea-9d17-461c-af24-49d82f4b7763, 493b66de-2f51-4ded-aeff-4eda3259a7c6
- P-017: 22b3ee55-6ef0-4e9f-92f2-037c81e602f9, f0ba90df-5d9e-400c-bd74-c470d35a2033, dee8ff31-9c3d-4564-a920-f78ca9df12fb
- P-018: 67ba6ac2-f877-495a-a969-dc58f1b1e911, a4d57f4b-2064-419e-a295-80d38b44b992, 27fde568-481a-4f9c-be4c-bcd426e6f028
- P-019: d82a0557-052a-4365-8306-d0a9cab39857, 9b6b3981-d74b-4c3c-bd27-3781110a0608, ea928789-7305-4f85-86b6-d73d92da5eb0
- P-020: 655a0480-baba-4caa-94dd-5b4068acf4a8, abfe8cc9-09be-460d-bd00-fd67290b0dfd, 5cd4a48a-434b-4fc9-b6e4-49dea4517543
