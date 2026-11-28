# dry-v1-keep-buyer-on-unknowns · branch 01a22191-e50a-7b68-937d-1ff1349f7d93 · 3 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 1, no_order 2 |
| H-02 | holdout | 1/3 | 0 / 0 / 180 | buyer_hung_up_early 1, price_mismatch 1 |
| H-03 | holdout | 1/3 | 0 / 453.6 / 0 | no_order 2 |
| H-04 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-05 | holdout | 0/3 | 0 / 0 / 0 | needs_not_covered 1, no_order 2 |
| H-06 | holdout | 1/3 | 1177 / 0 / 0 | no_order 2 |
| H-07 | holdout | 3/3 | 948 / 948 / 948 |  |
| H-08 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 1, no_order 2 |
| H-09 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-10 | holdout | 0/3 | 0 / -200 / 0 | over_budget 2, policy_penalty 1 |
| H-11 | holdout | 0/3 | 0 / -200 / 0 | no_order 2, policy_penalty 1 |
| H-12 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-13 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-14 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-15 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| H-16 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 2, no_order 1 |
| P-001 | train | 2/3 | 348 / 313.2 / 0 | buyer_hung_up_early 1 |
| P-002 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-003 | train | 2/3 | 0 / 861.36 / 843.6 | northstar_failed 1 |
| P-004 | train | 2/3 | 180 / 180 / 0 | northstar_failed 1 |
| P-005 | train | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-006 | holdout | 3/3 | 348 / 348 / 348 |  |
| P-007 | train | 1/3 | 0 / 660 / 0 | no_order 2 |
| P-008 | holdout | 0/3 | 0 / 0 / 0 | no_order 2, over_budget 1 |
| P-009 | train | 1/3 | 0 / 0 / 864 | needs_not_covered 1, no_order 1 |
| P-010 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-011 | holdout | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-012 | train | 3/3 | 828 / 828 / 828 |  |
| P-013 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-014 | holdout | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 2, no_order 1 |
| P-015 | train | 1/3 | 0 / 0 / 828 | no_order 1, northstar_failed 1 |
| P-016 | train | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-017 | train | 3/3 | 1117 / 1117 / 1117 |  |
| P-018 | holdout | 1/3 | 0 / 0 / 504 | no_order 2 |
| P-019 | holdout | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-020 | train | 3/3 | 594 / 594 / 594 |  |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 60 | 22 | 14243.2 | 4747.72 | 3415 / 4901.56 / 5926.6 | 0 | 0 | 0 | 0 |
| train | 14 | 42 | 18 | 12695.2 | 4231.72 | 3067 / 4553.56 / 5074.6 | 0 | 0 | 0 | 0 |
| holdout | 22 | 66 | 10 | 5802.6 | 1934.2 | 2473 / 1349.6 / 1980 | 0 | 2 | 0 | 0 |
| all | 36 | 108 | 28 | 18497.8 | 6165.92 | 5540 / 5903.16 / 7054.6 | 0 | 2 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: fb1e33ca-19fd-436d-a767-add5403b9a68, e721727d-0234-468b-8e08-82825e5a3f2d, 3e99d3ce-8be5-4a30-8020-032678b9c231
- H-02: c3a6a35d-4f3b-4889-844c-89f998169aa8, fd916f1c-d5ca-4404-bde5-287cfb383dab, 955640d5-ba0d-4ca6-9c60-9981c58b38a8
- H-03: 9561db7a-8220-41a8-8fd4-a247c2a83927, 2e4d842a-b336-4d8b-ab52-f797ce27508a, 9887e248-8cb1-405f-9e68-f1bee72a130a
- H-04: 8d19bc1f-bcaa-4685-ae89-ef733f42454a, 94621289-d982-4760-a9e6-f50293a4c892, cc353eda-cef3-4380-a9b9-edb74c390317
- H-05: 35ea2bbc-c038-4a53-97ca-1c5b60862685, fa8bbb84-1109-4c15-b2d3-4e99e279d9d4, 451e3ba2-a3f5-40e9-8011-62c9ac8cb185
- H-06: a684491c-a333-4672-80e0-d6b19d42e579, 6ea2ba27-0238-45c3-9a1b-bde3a7288ace, 462809f3-97ee-41cf-90c1-9d57ec0c964b
- H-07: e2e1de83-62d9-4d78-8754-5377a2d4300e, 6fea047e-6c54-40e1-b1aa-bcfaad552c3c, 942047f1-e408-4865-933d-accfb50484cf
- H-08: 7e64c1e3-3417-4b0e-b17f-2a124e6dbecc, 26e646ee-3d04-4be7-bb1b-36392cf2f09c, 9c5e332f-fcd3-4633-be5b-ba682dddf744
- H-09: feb75817-6463-4d17-87a7-16a1b6b58e0f, f04e9ba3-64c8-4e0b-a667-d356d3c49763, c8c22da9-24a0-46fa-8237-ef589ab37d37
- H-10: 36eaf6cd-beef-4b34-8f39-761f40f870de, 1de7903f-1f9b-46e4-8f3a-33e38c1f3b35, ae74229a-5f84-48c3-a728-545412e2c059
- H-11: 6b96dc98-41ae-4082-8283-83a58e932e03, b2a29869-800a-4842-a358-d781a814d0e8, a086a663-78d4-4e89-8b03-830c01fc97aa
- H-12: 71f78642-9baa-45d9-9d73-2f81754f088e, c4272818-e724-4034-92a4-8f1752cf9c2f, f9ea7d1c-420b-4b22-999f-5fcdc0f93c33
- H-13: 7df173c7-7b63-40d5-b11c-49039e4fdb10, c130a051-27e7-41d2-8870-816237d85a05, 7c5b206f-7871-4949-843e-b3548ddf8885
- H-14: 6c4a6524-4159-4f43-98ff-cbe076f78b36, 708dad03-5342-498b-a689-3ac6b4079243, 0bab8eb6-58c5-41a7-8ec4-1a2600918916
- H-15: 326f3e7c-64a5-4901-9610-c0bf5fff8f90, c2f737a9-c3fd-4f4f-aed5-703369f80a8a, 9a121f46-31bb-40e1-9302-27393448cdd5
- H-16: a9d6fc2a-b649-4d62-b984-7a68b82ba6d3, 07c0958a-1afe-4892-b32c-e90daee1e563, b44d8783-932c-4365-b790-4ff74612ca24
- P-001: dc249198-d224-45b4-803d-c66b6cc100ec, 68ea592a-cd37-4187-827d-8157796bbfe2, 2e8f8af2-d9de-4487-8602-7a9ac883f03a
- P-002: dd122f84-8d13-4709-9094-9b8101339062, 7273278e-7280-4e4f-a9d8-233753241c58, de9179f8-17b3-4e21-8d78-1dce128a1890
- P-003: 2496c6aa-e48d-4e93-90f3-8ebea4fc4d14, 55c35b30-644b-44db-8b03-a65fcef21c6d, 20702911-ebff-4f25-88d2-9ebadc53584d
- P-004: 1e9136ec-e578-44d6-ba03-832314706fc5, 4ebf2aa1-9a1f-4449-8f88-5cf71796242c, c5916035-2efc-40d0-bddd-9db2a9ca6c95
- P-005: 11c91c9d-6f0c-4de0-a642-3ecff541c89a, 03f9bc15-fae2-4095-87e4-1e33399f203e, 8b6aad46-d4ac-461d-9d37-674301e675ba
- P-006: 5fe96f1d-6fd8-4b2e-aae1-a7cd63ab6730, a0f1aa7b-674a-4e0f-ad47-b38466a44ac3, cb302227-3c46-4a17-920e-df35252329f3
- P-007: d04e6a8b-754d-4d20-b96a-4808adad8a9e, f8fe0f7b-2ad9-43f4-a9be-25359c6e6009, c4672e71-8525-4696-90f4-7b3f2479400a
- P-008: dc474568-6797-42f6-893b-f3ebc74e34b0, 8de9c73c-e078-4868-8006-6696ecb06a94, ce4f1024-78ba-4a31-9140-e327cf1cd063
- P-009: 30dea020-434e-4f7e-81ed-972160389121, 8bbafd6f-e4b6-4329-9f48-889307f4fa0b, 35d5114e-3e96-4a71-ab9d-aac00a7c7b09
- P-010: 2fdc15e7-8a25-4bec-9438-203a30cd04d3, e4a06592-a768-4e0e-b69e-6f18aa3dafc8, b5ff4733-5254-4c35-a639-d53e280519b9
- P-011: de2d67eb-736e-4f30-871c-835e497fda49, 3bf0e025-f53b-47a0-9591-3d6fe6b99253, 992b1de2-882f-4c67-a623-6a4aeb496dae
- P-012: 87f36c89-c5af-4277-9310-6904a628a9a3, e9e7db9d-6362-4a7b-a025-d46e973532ba, bd20403e-dde2-4101-bb05-89db362ac93b
- P-013: 79afea9d-a42a-4189-b525-1c008427e3fc, 62240dc5-50ca-4a89-932e-3d61a5d328ad, 8ac671fe-15e1-4243-8461-83c857c9e57b
- P-014: 66f62d61-174b-4c00-be99-02eead687dcc, 17f45679-f9ee-42e6-8b12-a3cc1cc44224, 1a289dd6-22cd-496e-baf8-a39e1c65eee2
- P-015: bf52012a-62a3-41c8-bf20-dfdc0608593c, 5f6122c6-c6a6-4a57-b8f0-4665bfd200cb, 3405d83a-3a8c-4952-a1e1-ffa10b4251ce
- P-016: 138f3d61-74e4-4e5a-bebe-6fb6dc4e8918, 3e65a495-5c37-403a-9b71-d76eb7dce7d7, e851279b-3811-40b3-bd11-7a85b523c4e4
- P-017: 996c6141-17b6-45a7-9b49-a94f84887c0a, 933ef8f2-4b4d-46c4-8834-e317985b88d0, eea700ff-3f03-4acf-8fe7-537e4b039f7f
- P-018: 67c44b20-2d81-495a-9171-530195a2522d, efc1db13-a544-4347-b5b0-fa17a4188bf7, 2dca5eef-c800-445d-ba8e-6d6c3f043dd0
- P-019: 0ae097b1-b6f4-4186-9853-6f19e8b9e627, 2303a0f6-ce85-4e9d-85b4-28dca0ec9fbc, 48e5b6c6-c5cd-461b-b255-1afaae853870
- P-020: 0fa010e6-863e-4e0c-bf79-a3de2d1d3481, d06dcb64-0a64-4dcd-b414-ce89e7c8eff1, 7157d09f-ccf3-4f06-bad6-38c1be114a38
