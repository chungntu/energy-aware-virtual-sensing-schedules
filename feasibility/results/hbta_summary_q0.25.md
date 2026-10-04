
**hbta_joint_q0.25_nug0.01.json**: q = 0.25, nugget = 0.01, 15 segments, 8 energetic (E/E0 >= 0.05)

| Pattern | segments | full FIR | CS-DCT + FIR | joint Gaussian | r_cs | GJ better than CS in | median CS/GJ |
|---|---|---|---|---|---|---|---|
| random_k18 | all (15) | 0.185 | 0.227 | **0.270** | 0.016 | 9/15 | 1.01× |
| random_k18 | energetic (8) | 0.043 | 0.083 | **0.075** | 0.016 | 6/8 | 1.09× |
| blob_k18 | all (15) | 0.854 | 1.387 | **0.808** | 0.025 | 15/15 | 1.82× |
| blob_k18 | energetic (8) | 0.447 | 0.688 | **0.223** | 0.025 | 8/8 | 2.18× |
| side_wall | all (15) | 0.205 | 0.337 | **0.217** | 0.023 | 15/15 | 1.19× |
| side_wall | energetic (8) | 0.073 | 0.172 | **0.068** | 0.023 | 8/8 | 1.74× |
| deck_row | all (15) | 0.139 | 0.185 | **0.271** | 0.011 | 7/15 | 0.98× |
| deck_row | energetic (8) | 0.032 | 0.087 | **0.072** | 0.011 | 6/8 | 1.05× |

Missing samples of the surviving nodes (NMSE, median, all segments): random_k18: CS-DCT 0.140, GJ 0.104; blob_k18: CS-DCT 0.136, GJ 0.128; side_wall: CS-DCT 0.181, GJ 0.140; deck_row: CS-DCT 0.140, GJ 0.099
