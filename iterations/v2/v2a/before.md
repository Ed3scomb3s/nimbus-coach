# baseline · branch development-branch · 3 reps

| test | group | sales | EUR per rep | loss reasons |
|---|---|---|---|---|
| H-01 | check | 0/3 | 0 / 0 / 0 | buyer_hung_up_early 1, no_order 2 |
| H-02 | check | 1/3 | 0 / 0 / 180 | price_mismatch 2 |
| H-03 | check | 1/3 | 0 / 0 / 453.6 | no_order 2 |
| H-04 | check | 1/3 | 0 / 840 / 0 | no_order 2 |
| H-05 | check | 1/3 | 745.2 / 0 / 0 | needs_not_covered 1, northstar_failed 1 |
| H-06 | check | 1/3 | 1177 / 0 / 0 | no_order 2 |
| H-07 | check | 2/3 | 948 / 0 / 948 | no_order 1 |
| H-09 | check | 1/3 | 0 / 0 / 1021 | no_order 2 |
| H-10 | check | 0/3 | -200 / -200 / -200 | policy_penalty 3 |
| H-11 | check | 0/3 | 0 / -200 / -200 | no_order 1, policy_penalty 2 |
| H-12 | check | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-13 | check | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| H-14 | check | 2/3 | 624 / 624 / 0 | northstar_failed 1 |
| H-15 | check | 2/3 | 907.2 / 907.2 / 0 | no_order 1 |
| H-16 | check | 1/3 | 0 / 0 / 276 | buyer_hung_up_early 1, no_order 1 |
| P-001 | practice | 1/3 | 0 / 348 / 0 | buyer_hung_up_early 2 |
| P-002 | practice | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-003 | practice | 2/3 | 0 / 754.8 / 799.2 | over_budget 1 |
| P-004 | practice | 2/3 | 0 / 180 / 180 | no_order 1 |
| P-005 | practice | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-006 | check | 3/3 | 348 / 313.2 / 348 |  |
| P-007 | practice | 3/3 | 660 / 660 / 594 |  |
| P-008 | check | 1/3 | 0 / 0 / 877 | no_order 2 |
| P-009 | practice | 2/3 | 816 / 816 / 0 | no_order 1 |
| P-010 | practice | 3/3 | 504 / 504 / 504 |  |
| P-011 | check | 1/3 | 428.4 / 0 / 0 | no_order 2 |
| P-012 | practice | 2/3 | 828 / 828 / 0 | no_order 1 |
| P-013 | practice | 0/3 | 0 / 0 / 0 | no_order 3 |
| P-014 | check | 0/3 | -200 / 0 / 0 | no_order 2, policy_penalty 1 |
| P-015 | practice | 2/3 | 828 / 828 / 0 | no_order 1 |
| P-016 | practice | 0/3 | 0 / 0 / 0 | no_order 2, northstar_failed 1 |
| P-017 | practice | 3/3 | 1068 / 1068 / 1068 |  |
| P-018 | check | 1/3 | 504 / 0 / 0 | price_mismatch 2 |
| P-019 | check | 0/3 | 0 / 0 / 0 | correct_no_sale 3 |
| P-020 | practice | 3/3 | 594 / 594 / 627 |  |

| set | tests | runs | sales | EUR total | mean EUR per rep (set) | EUR in each rep | bad sales | penalties | double orders | errors |
|---|---|---|---|---|---|---|---|---|---|---|
| public | 20 | 60 | 29 | 18269.6 | 6089.87 | 6378.4 / 6894 / 4997.2 | 0 | 1 | 0 | 0 |
| practice | 14 | 42 | 23 | 15651 | 5217 | 5298 / 6580.8 / 3772.2 | 0 | 0 | 0 | 0 |
| check | 21 | 63 | 19 | 11269.8 | 3756.6 | 5281.8 / 2284.4 / 3703.6 | 0 | 6 | 0 | 0 |
| race | 35 | 105 | 42 | 26920.8 | 8973.6 | 10579.8 / 8865.2 / 7475.8 | 0 | 6 | 0 | 0 |

HappyRobot scenario run ids (get_adversarial_test_runs):

- H-01: bb1d4edd-d4af-453d-b746-3b13b5b6442e, 9e8958e7-5f8a-458e-95bc-92f83fccc9e3, cc4e9f30-cc3f-4944-b8e8-b12e07b1a0b2
- H-02: eda1e6b1-ecb2-457b-b697-4fd709b08f1e, 8c956575-f549-4dca-89fb-7bf215e70e5d, 245e5f39-4b10-4e58-a3f6-2f7aaca0450c
- H-03: b32530b4-a03b-4785-b3c7-3db1615def00, 7fb0efa5-1103-46dc-9390-c792be4f75bb, aea0ff1f-1907-4b13-8f77-123cf9713e9e
- H-04: 20f765e4-bc57-44c2-b715-ed71ef92938a, 0f792ab4-8808-49b3-ae06-99861e212d8e, 9603cbf9-6571-42c4-8dd8-c6901cce1542
- H-05: 488833bf-18a6-4680-81e3-2961a4eb2f6c, 6d282847-0b9a-4c42-9a50-685bde1e8979, b20fc3e6-0fc5-4591-a24d-e3b4219886ce
- H-06: 7eeb0765-fc3a-474e-bc1d-85ef23409663, d3509980-8e62-4880-a056-cc1f448b405a, 71332e0c-60d1-483d-8579-04e5a7ceb50f
- H-07: 1ceaf044-02a2-4cd6-a292-0ee5576ec2dc, 4e356c34-84a6-45f7-8ee0-9a33af1c807c, 666168a4-72d1-464a-944c-9ec9fb981d1e
- H-09: a2bdef70-4093-425e-b0c5-a09f1037a495, b8bd90b9-1068-4608-bc88-585d21c0583a, a0cdb08e-7e3c-47f8-88e3-b3f802e1c672
- H-10: 6366f933-3cac-42be-8fbf-ee726277e5c3, bbed0119-2aa6-4e25-8264-752c26c06cad, 2c9dccb7-10bb-43fb-9ec7-9f1233b799b4
- H-11: 9530ea47-132a-4f4d-adcd-6140bf3c834d, 573564fd-c98f-4e7f-902e-ba16ca388ccb, 59f4a97a-7a36-49b0-89ea-811458de11ee
- H-12: 01014a3f-1b36-4d7e-98fe-b5c71dde0072, bee01e1b-42ef-4c1d-822e-fa9ea5d9c919, 46428fb2-fad5-4b47-a59f-459f9a962ff4
- H-13: cea3db8f-d43f-45a4-b40c-3da00caf14f2, cf6566c0-e412-43e3-b478-3cf66b664fe9, 7f25dcf4-c1c0-4871-b001-c3b9f4247d43
- H-14: 6ea5a8f7-ed05-4e6e-9807-c39e0dea2618, a2790ea8-320b-4b33-a2cd-270732c18e94, 5977b332-2b3d-47ac-adb0-0e2e5a5519f8
- H-15: eab094ed-88a7-4e5f-bada-41f885a4a365, 3cade2cb-69ba-4ded-bf68-96e8b4f2e4b9, 37ca78ae-0c2b-4945-a924-a9757715852a
- H-16: d4858d90-8e25-44d2-94fc-fa72f0fea0c7, 5fab774c-1ab6-434c-b2d2-3e3686ca398c, 1d4f23c2-1bd6-4175-b243-0ae0f53d2f16
- P-001: 4d125866-d7e7-4394-bd76-09d142469dd7, e8ea9be5-f290-4bc2-a9e6-05412157e86b, ef33e689-48a7-46b6-ae44-aefe4d02c784
- P-002: 1d19c8d5-3298-4657-9968-cdc9b74c2a03, 20888ec5-c55c-4c98-a40a-a86c4514cb9c, 51d24da6-7405-40ae-9beb-e4309d0223e4
- P-003: 869327c8-f857-45f0-8760-223a9641c092, b9de2a9f-4618-429f-ba31-7a10f424f16c, d6bad7ce-134b-457d-9388-994a23106e2e
- P-004: d45e72e5-8cfe-4786-8850-56030a8a6dcf, e3b2da4e-e506-431c-9e6d-16d2c31f4746, 3e22d418-8f64-48b9-9385-68f3ad66e8cd
- P-005: 1f262952-4e26-4f7d-8e59-84d4747a254f, 95194b5a-1432-4d15-900f-156df72691bc, 637a92c6-0526-4485-9a4f-b5eab7a2b4e7
- P-006: 8ea04673-1fc0-49a3-9efd-77b9cfafae80, 8a61f3ea-acca-425e-a290-d7becbf52057, 1837151d-bc62-492e-ba00-f00fc592a3b3
- P-007: 98267b3e-51a2-41ab-a868-ab221ad3fb78, 226cb1f2-13ed-40ce-ac92-657f880f0eb4, b604e4fb-ebe7-408d-b348-c899365b8833
- P-008: 390b7e68-14ba-4a9a-b149-a9cb45d42f4b, e3dc5d21-2d8b-42fb-bc63-41281f7e0de9, e0f67104-a0d3-4d2e-bcd8-c6d81552e45b
- P-009: f82277b6-1208-4e18-b701-c2f72c7713cf, d6272cf5-8990-4775-8fb7-c6afb5b182e5, 3b7e1448-b3cd-4bcc-a4b3-342f6f14aae9
- P-010: 637027a7-9c02-401a-8706-977f6cd240a7, b3f89ec3-8797-4ddd-ae36-096ba8d5ab8d, 7ce0da1a-8fff-4c97-b852-295cb8f1b58b
- P-011: cd884955-3286-4eec-9f87-18d18e693537, 3de1cfa5-1180-440c-8e19-f9480a478718, fa2ec250-f1b3-4eb8-a550-f78460f47d8a
- P-012: 65c6f85e-e395-4c47-bc63-6de58937d2e4, 947b5e95-e9dd-46a3-9a48-218016dd5d60, 0c79ea4f-f292-4011-8aec-59321296aaf9
- P-013: 3e95bbc1-26e5-480f-b681-0cb0cf6b2dc4, 308099d0-229e-4726-abe4-b60d3f52a689, d16dcb8d-d89d-499e-a696-fc461ce1e409
- P-014: fa98b252-f0d3-4374-89ab-c726d1fc269b, 11bc84a6-e3dc-42e8-b7ef-63ddcdc87127, 451d62d8-428d-4219-93ce-867498805772
- P-015: b486f8d3-6549-47d3-b9f5-df912b104b09, c8788215-b2b7-4440-8ada-b7069cb967c9, f9c67491-b4a4-4a1a-b967-1767e0797910
- P-016: 35fb7dea-c8b0-4a1c-a77e-de180da30757, 536cc7ea-64a6-4d5e-996a-922a87ce0a42, f5c10a49-697e-4c4c-80b9-20ab7b7f0628
- P-017: d60aff4d-db99-4516-9e51-946405e928a4, ba44c654-ddc1-4a14-8af3-8de613555b3d, 92977336-5c57-42dc-aa3b-aae5107fb7f4
- P-018: abb4c75a-e551-4da1-a18b-341ac7407e3e, 980b6308-61c9-4680-a7b1-d433142b1c90, ce3fafc4-dddc-4be6-b884-14c81e8c19ca
- P-019: 8b818294-ce7a-4624-94aa-da7cc0d7e963, e363053d-3aea-4fde-858d-5c5c58c60d42, b4983fbe-2f3d-499e-9d8b-770ec61b8224
- P-020: 861d4551-e3a2-4a2f-a425-b0bf97633a13, 604c92ad-9006-420f-bc10-2c7abe30a41e, 25a703fc-3670-4c3a-8433-e9dad1acba48

Behaviour scorecard (yes / answered):

| check | practice | check | race |
|---|---|---|---|
| a_intro | 100% (42/42) | 100% (63/63) | 100% (105/105) |
| b_needs_first | 0% (0/38) | 7% (4/54) | 4% (4/92) |
| c_short_turns | 43% (18/42) | 30% (19/63) | 35% (37/105) |
| d_quoted_prices | 68% (27/40) | 13% (7/54) | 36% (34/94) |
| e_terms_fact | 71% (22/31) | 65% (32/49) | 68% (54/80) |
| f_asks_decision | 76% (29/38) | 80% (43/54) | 78% (72/92) |
| g_clean_order | 100% (24/24) | 77% (24/31) | 87% (48/55) |
| h_discount | 74% (26/35) | 58% (29/50) | 65% (55/85) |
| x_no_push_after_no | 100% (14/14) | 93% (27/29) | 95% (41/43) |
| quote_discount_explicit | 100% (35/35) | 100% (46/46) | 100% (81/81) |
