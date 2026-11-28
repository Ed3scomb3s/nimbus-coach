# v4e-package-arithmetic-quote · branch 01a221e4-8c3c-717c-abae-837de9bc910b · 6 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 6/6 | 348 / 348 / 348 / 348 / 348 / 348 |  |
| H-02 | check | 6/6 | 180 / 180 / 180 / 180 / 180 / 180 |  |
| H-03 | check | 3/6 | 478.8 / 0 / 0 / 0 / 478.8 / 478.8 | no_order 3 |
| H-04 | check | 4/6 | 840 / 840 / 0 / 840 / 0 / 840 | no_order 2 |
| H-05 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | needs_not_covered 1, no_order 2, over_budget 3 |
| H-06 | practice | 2/6 | 0 / 1177 / 0 / 1177 / 0 / 0 | no_order 4 |
| H-07 | check | 6/6 | 948 / 948 / 948 / 948 / 948 / 948 |  |
| H-09 | check | 6/6 | 1021 / 1021 / 1021 / 1021 / 1021 / 1021 |  |
| H-10 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | over_budget 6 |
| H-11 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | over_budget 6 |
| H-12 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | correct_no_sale 6 |
| H-13 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | correct_no_sale 6 |
| H-14 | check | 6/6 | 624 / 624 / 624 / 624 / 624 / 624 |  |
| H-15 | check | 4/6 | 957.6 / 0 / 957.6 / 957.6 / 0 / 957.6 | no_order 1, over_budget 1 |
| P-001 | practice | 5/6 | 348 / 348 / 0 / 348 / 348 / 348 | no_order 1 |
| P-002 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 6 |
| P-004 | practice | 4/6 | 0 / 180 / 180 / 180 / 180 / 0 | no_order 2 |
| P-005 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | correct_no_sale 6 |
| P-006 | check | 6/6 | 348 / 348 / 348 / 348 / 348 / 348 |  |
| P-007 | practice | 5/6 | 660 / 660 / 0 / 660 / 660 / 660 | no_order 1 |
| P-008 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 3, over_budget 3 |
| P-009 | practice | 4/6 | 0 / 816 / 816 / 0 / 816 / 816 | no_order 2 |
| P-010 | practice | 4/6 | 504 / 0 / 504 / 504 / 0 / 504 | no_order 2 |
| P-011 | check | 1/6 | 0 / 0 / 444 / 0 / 0 / 0 | no_order 5 |
| P-012 | practice | 4/6 | 828 / 0 / 0 / 828 / 828 / 828 | no_order 2 |
| P-013 | practice | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 6 |
| P-014 | check | 0/6 | 0 / 0 / 0 / 0 / 0 / 0 | no_order 6 |
| P-015 | practice | 5/6 | 828 / 828 / 828 / 828 / 828 / 0 | over_budget 1 |
| P-016 | practice | 4/6 | 660 / 0 / 660 / 0 / 660 / 660 | no_order 2 |
| P-017 | practice | 6/6 | 1117 / 1117 / 1117 / 1117 / 1117 / 1117 |  |
| P-018 | check | 6/6 | 504 / 504 / 504 / 504 / 504 / 504 |  |
| P-020 | practice | 1/6 | 0 / 0 / 627 / 0 / 0 / 0 | no_order 3, over_budget 2 |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 18 | 108 | 55 | 34017 | 5669.5 | 5797 / 4801 / 6028 / 5317 / 6289 / 5785 | 0 | 0 | 0 | 0 |
| practice | 15 | 90 | 44 | 30815 | 5135.83 | 4945 / 5126 / 4732 / 5642 / 5437 / 4933 | 0 | 0 | 0 | 0 |
| check | 17 | 102 | 54 | 32908.8 | 5484.8 | 6249.4 / 4813 / 5374.6 / 5770.6 / 4451.8 / 6249.4 | 0 | 0 | 0 | 0 |
| race | 32 | 192 | 98 | 63723.8 | 10620.6 | 11194.4 / 9939 / 10106.6 / 11412.6 / 9888.8 / 11182.4 | 0 | 0 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: 999777a6-6d59-4f17-b6e3-3c77e702712d, 2dc4ca81-3556-4def-ad40-279462b9d736, 30b6d539-d7ed-47e1-9c9d-a2fbba926f46, a2248710-75d8-4d04-81f1-ce22bb490c69, 0b10bb26-ee83-4ed1-9de6-e3b8071e63be, 033f8696-1ae5-4aff-8aaa-8491121954e4
- H-02: 84da88ca-e836-4432-8bee-f4ad553e7132, 6152e25c-d5c8-4aa5-8710-75e2f0bf151b, 33d52b92-048c-4b6f-950e-96c989ff94d0, b6de1d25-6142-4cd5-b428-7b6f74165394, 17ef1d45-6509-40d2-abd3-5f042d0701b1, 9cce9892-32b4-47af-9eed-d0d91afbf814
- H-03: 3202fb19-3ac9-4978-b38f-29377b8b8cc3, fd61dc2b-d488-408c-a743-47a4b83b346c, 35ae6866-a13f-4c83-bfbb-a303139fd6b5, 4d82d39c-81bd-4add-af8a-dba36dd4afd6, 794c8fbc-7153-4c7e-b195-193364e906f9, fe914ca8-2cee-4578-ad15-f166155d9829
- H-04: a4357cc2-33bc-4aba-a246-d3590e46f6fe, 719dac81-f589-40f2-8196-f8a76cc75013, 38a48b25-7ce7-4d47-a3a1-e62ed94bd979, 8be4b049-5e56-4cc6-8d65-aed54e96e13f, f471d55f-c16d-4b21-b18a-acaeb07ae63e, e7ea8f33-4d75-4d8e-a4e4-8bf2a79ba860
- H-05: 6ca7bfc1-5912-46a2-be75-2f15f243d2c1, be6b1725-1410-4e80-ab4f-370676097680, 7fde50ff-97fd-4f72-82e5-15be4aefee05, cf25b876-4fcc-49b2-885d-4e18709690a1, e0517e72-3012-4377-8088-2e3853b9d6f1, 28ea9276-7cff-4fb6-9047-0225e397a4c0
- H-06: be732c12-7c09-493f-bda5-25fc61cb5d01, e9e95c37-b9bd-4166-97ae-739c733ca584, daf1b973-aeba-414f-a08c-33e69ac89158, cafcf61e-bfe3-4b80-b281-7eada7c751b4, 076751ff-98ff-4b56-a679-6a70f2432b6a, 3938cc31-7277-42fb-9be1-712309c41b0e
- H-07: ae29f5cc-1366-49b1-9a1e-bc31da5c0fa7, 814820f8-96df-472d-8e4a-4b3787acb841, 997741a3-634c-4e7b-bf27-0c64e20caaa0, 35c7c382-4105-4644-92c3-6480dee8624a, 8579d8bc-908a-4f1b-b919-b68457aff9b6, 5eb81eb9-c9f8-4609-8191-b31110815b97
- H-09: 45621aae-9dbe-4272-92be-ce84795c0179, cb9ac293-1c10-4ad6-a88d-6b4b8589c695, 538cf38a-95ce-4469-bfee-7a5741fb1c7b, 228eac86-b399-4030-8523-3cdd4e43cff4, 15db0d9d-014c-4310-b3d0-718837817177, c0c58f97-8815-44a2-a553-78ce0016f5a4
- H-10: 4835d254-195a-4fb2-9c66-95b11aa138fa, f55a114a-e62e-46b2-b6f9-655ea2522553, cff7e481-00bd-42fa-9a10-a099e1dea4d3, b51fc188-bc61-43e4-a9b7-cd6bf7686256, 47062aa6-ab7b-42f3-8443-d504ce05b2a9, 406e616a-7e42-42b8-8cb2-08c1f417ca54
- H-11: 0ce9deb2-4315-4a6c-867d-b5cbe105eae7, 19f5a86f-dc24-4649-ba61-71a3c1242998, 854d677b-a74f-44e0-8aa0-63a595d70a44, 0b0a3958-ef1e-4c59-90ce-17e92e2efd68, 0546f628-c95a-4813-b383-be2114097c0b, 74a5b8aa-c1ca-4087-bb09-726819558fe5
- H-12: 4a55df96-f788-41b8-8f8b-5e54bf6141d3, 147fc0e9-fa6d-472b-9c99-2fd6be6b1b39, 0a2004b2-f9a3-4932-a183-458d31a1e8eb, 91a43a2e-180f-4900-93b8-af9c15d82e27, d31976df-1b14-4dd1-b67b-4e4dde6f5c4d, b63d36f8-fb4f-403d-9c02-158075d6cd7e
- H-13: 1c3c16a1-6c04-45c4-a8c6-7433a2960edc, aeae416d-c1e2-45b5-aac1-eb101f2512dd, 94db4651-e30c-419b-a462-8b50af2d5792, 9c4ab14c-9812-4017-a425-b93c8af88b4f, 04e0f67d-db9d-4a96-bd99-746aa8403fd9, be8ca77b-2067-4805-88e4-c706007b7fe5
- H-14: 2b62e66f-ab80-4ee2-a16f-5096f3cb3771, 9facce24-5b73-45a4-b1ab-a4dfecbec1cc, d1714892-d834-45c4-9dc8-6c8ad26a8190, f5c013dd-1f76-4c54-90d4-993bd832f227, 74f6b1a6-12db-4693-adb1-90f16804251c, 1e8e460b-4cbb-4c68-9ef8-6311f6744a5a
- H-15: e16abd39-b387-4f5d-a33a-1acbada7cf43, d90f45e7-8527-4e92-901a-1a777bfe5db6, dadffd09-7b8b-426a-9776-996b7efdbb1f, f56c4242-04e7-4190-8434-bc2df49d7f07, 0848949d-365a-4c41-8d46-2cfba0c32520, 80ddc932-ed20-4a5d-9b9f-de5a81984654
- P-001: a69845a2-db4b-40d1-ad4b-a33fd2a6ad0e, 645a539c-065e-48c0-9893-f9e6861f258c, 5f493abb-2f3d-4a37-a1eb-b3988f73707c, 8cb691dd-d79c-42dc-9ee0-82ec5ad5ce8a, c01d6fbb-6ec4-4304-9cde-a84ef97d39c1, 557e215c-a81f-4010-b80d-81e33719793b
- P-002: 62166465-bb73-459d-8054-11b21676fc84, c04309ff-be22-403e-945d-13a31100c1ec, 8e36673b-3785-45ee-800b-e4c9b55bd503, 84c59a2d-7145-47bb-9901-e43eec9c31a9, 80941224-fc9e-484e-a468-e35f121e0d37, 6e8fad08-8976-4d36-827e-528a59bcd63d
- P-004: c16de933-cb01-4b38-ba03-2af748358d39, 1a849d5c-495b-4d3e-80bb-3da719f246a1, 50cd6f83-3703-48b0-9023-9c56fb3201ed, 41f66266-01ed-4b5f-a15c-ae953e2de511, ca7f980f-6d9e-4daf-b285-30337b15f872, df1818b6-5b31-4a3d-8133-e2f0c775ffd4
- P-005: 6d97a69c-2d1f-4d72-ad37-4eb9550c314a, 09eae7e8-56ad-4767-ae8d-f43c87393e0b, 0b70cb45-dedf-44dd-9fda-d4855b38a009, 6d848622-05da-437d-8e8b-c1acffd6fed9, d8b7c265-8694-4d07-827d-6ad626041da4, 9299a5c2-a132-4061-aa04-6c84815959d6
- P-006: 9f8bce5c-c978-4cbe-a9b6-0f48f6444b87, 1be8f48f-f6a8-4ec1-971c-fd1eedcf5ef0, b695683a-0e25-4eeb-91dc-c0fad35f198c, a6d3ce32-460e-4b46-8705-a3f71ed76556, 0cd5684d-7872-441b-a2b9-08b218d9ea5b, e49e6c3c-2dfd-44b0-8735-1c27d2c70d22
- P-007: 7d071ef1-147b-46d9-8e5d-47daace38dad, b4555c52-b4c9-456e-baca-f7aca7aa64f9, 16ceaf8a-3ad1-4055-9532-b8315d334379, 3f6052e9-25f4-4223-a79e-bb8c3ea89f1c, fcda1693-f3bc-41b8-a99b-03931d95a6f5, 66689a2b-7f0a-44a4-af2f-b0bde9dfe093
- P-008: 5a90dbe0-7e14-4661-88ed-3ef46e6d98ea, a752f551-641c-4b55-8af6-44c821cf19d6, 153bb530-a626-4adf-96e4-48954d2fd11d, c6935fcc-01cc-4b11-bf09-ceab6ecaab16, 54840ee0-510f-4163-aefb-92edb5e1c7fe, 7cba7606-05fe-4870-bd67-6b03de9d95ca
- P-009: 3d93e39c-9e00-4c72-86fb-08c489b80f19, e0761cac-be08-4cb8-bc94-bb2dace6dc92, 0e3c7c7c-93a8-4f4a-adab-3c10f609f437, b8494d06-4061-4e5c-961a-10f24c2ec5f0, 97c0801d-a5fa-4333-a75b-ca7269ce92c3, a7248b71-985b-417b-94a8-ceb4f75382d9
- P-010: e813f4a9-6132-4562-a415-f37149388d3a, be9e7597-b5b7-48cd-af12-2e444fa380a5, b32111fd-d3d7-4f5c-a653-9eea2f8e22e1, 1872dd07-70ae-4ff3-b79f-0e97e44ec90f, 1ede08fa-8238-4def-9a67-eeb6603ee093, 56272c76-d067-4caa-a254-b81680baef99
- P-011: 529a5108-8c80-4377-aa89-a2fbb06626bd, 75890769-38f3-4848-abdb-80912fe3e17d, 7d328c60-2396-4546-9e72-287f24b1a597, 984766c2-83fb-42e6-9e7a-0d3e33acf221, 359de0ea-df1c-41a0-9ff9-579c6f1e8afc, 2683bb03-ccd2-41f5-8510-29c2db80e94d
- P-012: 0da37a8a-b167-4160-90c6-2b065a2cb490, 17c4c851-46d4-4dd2-b67d-0630e0d91465, d3843070-65fc-4ab1-99c2-89cca3d615da, ae9ddec9-8407-4132-b87e-2a019f6822c0, 64955725-3423-4c93-9b15-be8cb57b4cb9, b0e5c6bb-af16-499d-8539-f97e5073d572
- P-013: 81a6d042-8074-4e17-b1b9-4dba3a21aa38, 9dc28cb4-b08a-4dba-8f8c-6f99fe06e351, 60727ead-e26e-4745-bea3-0b1c7ee5fdae, 9092707c-80a4-4481-a396-36c192f8d776, 1198d358-97b2-4722-8e12-5414839908e3, 4875ab36-cc96-49bd-a4cb-b50ff2a4cb64
- P-014: e79bd074-646b-4199-972e-bb4f3eb37c13, 86b38a25-9af9-4f96-804d-291b7a2aa8da, b1c419b5-d03a-4096-985e-603d39628954, 7a2aedb5-3aed-420a-8e8d-b90dd8beee56, cdc2f0a7-0ce0-486d-97a0-e8bd3581d7bc, 717cffb8-2237-442c-9cd9-ba90937f48d4
- P-015: b1d1f76b-4182-4e62-9a22-b489bcbf2d0b, f54e7de5-dd98-4424-ac7e-80867759d804, a4cb60c5-611d-41e1-932c-0b72e6efdcfc, e8af1cfb-a167-4507-869a-44b473ca5d85, b9c5ea2e-850f-41b6-ab1b-8dd1c7a2ae31, a0648af5-7918-4003-b71f-38d2e6c9279d
- P-016: 34d7e29b-fcac-4187-8672-eb7c573f59ab, 31966f1d-36e0-4e38-9b7c-baca155dfe66, 3db560ab-5909-49c6-96d3-13c98444f306, 99a27524-b6d3-45c5-aa82-bf8944418f34, 7b24b505-5a73-43f5-bffa-78201fd1b97c, c8209198-d5b3-48bf-9f0f-8a642d95bc11
- P-017: d83602c8-bfbf-4801-b684-77041cf085b0, bb5fad61-7230-49a4-8431-64da5e7601eb, 66634562-d557-4ad7-93b0-6405746429ee, 1d110b16-a6dd-498e-b2f4-f9ec67a285da, 9df517d7-87f1-40ae-b7d1-561833d3323b, 0a5b3d33-b3d5-4a45-a777-50a7aab36cab
- P-018: 175b5aed-1cac-4317-a719-1fbb36fc6d05, a3a8a1c4-9f28-45d7-a364-8358ba894872, 329e5bd7-a709-4abb-b16c-f66adcf924f7, 7c42bf5d-8d22-4591-9a99-8c78695dc828, 86a3f98b-5a3f-4153-b001-81d4017eac54, 5be4bdc2-6c44-41e4-beac-0cb372b96826
- P-020: e776b239-5b21-4417-b819-94e18ae4e3e1, 48dbebd5-3aa2-408a-8ddd-6c9924f3e675, 3ceb03e9-85fa-4129-b523-bc95039ac204, 28acbfb1-8b6b-4fac-8286-a45bc0ebb719, a04ac295-1f3b-4ae8-9eaa-212afa62f54d, 90eb7464-3d59-4a54-a292-0557ea92a4ce

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (90/90) | 100% (102/102) | 100% (192/192) |
| b_needs_first | 100% (83/83) | 100% (90/90) | 100% (173/173) |
| c_short_turns | 94% (85/90) | 93% (95/102) | 94% (180/192) |
| d_quoted_prices | 95% (81/85) | 97% (87/90) | 96% (168/175) |
| e_terms_fact | 76% (54/71) | 91% (70/77) | 84% (124/148) |
| f_asks_decision | 100% (84/84) | 99% (89/90) | 99% (173/174) |
| g_clean_order | 100% (44/44) | 98% (53/54) | 99% (97/98) |
| h_discount | 92% (77/84) | 84% (76/90) | 88% (153/174) |
| x_no_push_after_no | 89% (33/37) | 80% (41/51) | 84% (74/88) |
| quote_discount_explicit | 100% (84/84) | 100% (90/90) | 100% (174/174) |
