
**hardanger (storm)**: median NMSE ratio stag64 / schedule (higher = better); wake-ups per 64 samples (median)

| c | stagP P=128 | stagP P=256 | stagP P=512 | greedy P=64 | greedy P=128 | greedy P=256 | greedy P=512 | best P for greedy (count) | wake-ups/64 greedy (P=64, P=128, P=256, P=512) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.77× | 0.69× | 0.57× | 1.28× | 1.17× | 1.03× | 0.74× | P=64: 10, P=128: 2, P=256: 0, P=512: 0 | 10.0, 5.5, 3.0, 1.5 |
| 8 | 1.37× | 1.44× | 1.42× | 2.87× | 2.72× | 2.51× | 2.30× | P=64: 8, P=128: 2, P=256: 2, P=512: 0 | 2.0, 2.5, 2.2, 1.5 |
| 32 | 3.09× | 4.81× | 5.96× | 18.34× | 18.35× | 13.50× | 15.70× | P=64: 0, P=128: 4, P=256: 6, P=512: 2 | 1.0, 0.5, 0.4, 0.6 |

**hbta (NM)**: median NMSE ratio stag64 / schedule (higher = better); wake-ups per 64 samples (median)

| c | stagP P=128 | stagP P=256 | greedy P=64 | greedy P=128 | greedy P=256 | best P for greedy (count) | wake-ups/64 greedy (P=64, P=128, P=256) |
|---|---|---|---|---|---|---|---|
| 0 | 0.83× | 0.74× | 1.30× | 1.17× | 1.10× | P=64: 8, P=128: 0, P=256: 0 | 44.0, 22.0, 10.9 |
| 8 | 1.14× | 1.21× | 2.25× | 1.79× | 1.71× | P=64: 6, P=128: 2, P=256: 0 | 7.0, 8.5, 7.4 |
| 32 | 1.94× | 2.18× | 2.58× | 2.57× | 2.61× | P=64: 2, P=128: 2, P=256: 4 | 1.0, 0.5, 0.2 |

**hbta (SM)**: median NMSE ratio stag64 / schedule (higher = better); wake-ups per 64 samples (median)

| c | stagP P=128 | stagP P=256 | greedy P=64 | greedy P=128 | greedy P=256 | best P for greedy (count) | wake-ups/64 greedy (P=64, P=128, P=256) |
|---|---|---|---|---|---|---|---|
| 0 | 0.77× | 0.68× | 1.40× | 1.19× | 1.00× | P=64: 8, P=128: 0, P=256: 0 | 44.0, 22.0, 10.9 |
| 8 | 1.15× | 1.22× | 2.56× | 2.19× | 2.01× | P=64: 5, P=128: 1, P=256: 2 | 7.0, 8.5, 7.4 |
| 32 | 2.16× | 2.64× | 3.95× | 3.93× | 4.01× | P=64: 3, P=128: 1, P=256: 4 | 1.0, 0.5, 0.2 |