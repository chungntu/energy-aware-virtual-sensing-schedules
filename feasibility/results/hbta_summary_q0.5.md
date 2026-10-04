
**hbta_joint_q0.5_nug0.01.json**: q = 0.5, nugget = 0.01, 15 segments, 8 energetic (E/E0 >= 0.05)

| Pattern | segments | full FIR | CS-DCT + FIR | joint Gaussian | r_cs | GJ better than CS in | median CS/GJ |
|---|---|---|---|---|---|---|---|
| random_k18 | all (15) | 0.185 | 0.194 | **0.229** | 0.009 | 5/15 | 0.99× |
| random_k18 | energetic (8) | 0.043 | 0.049 | **0.054** | 0.009 | 4/8 | 0.98× |
| blob_k18 | all (15) | 0.854 | 0.896 | **0.736** | 0.015 | 15/15 | 1.21× |
| blob_k18 | energetic (8) | 0.447 | 0.469 | **0.175** | 0.015 | 8/8 | 1.30× |
| side_wall | all (15) | 0.205 | 0.217 | **0.166** | 0.014 | 15/15 | 1.12× |
| side_wall | energetic (8) | 0.073 | 0.087 | **0.044** | 0.014 | 8/8 | 1.18× |
| deck_row | all (15) | 0.139 | 0.149 | **0.240** | 0.005 | 0/15 | 0.87× |
| deck_row | energetic (8) | 0.032 | 0.040 | **0.044** | 0.005 | 0/8 | 0.89× |

Missing samples of the surviving nodes (NMSE, median, all segments): random_k18: CS-DCT 0.043, GJ 0.069; blob_k18: CS-DCT 0.040, GJ 0.095; side_wall: CS-DCT 0.058, GJ 0.097; deck_row: CS-DCT 0.043, GJ 0.067
