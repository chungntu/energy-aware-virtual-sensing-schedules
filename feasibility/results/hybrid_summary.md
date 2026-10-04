
**q = 0.25** (8 energetic segments; max |cs_fir8 - stored cs_dct_fir| = 3.7e-13)

| Pattern | cs_fir8 | cs_fir8_fill | cs_fir8_nz | cs_fir32 | cs_fir32_nz | gj | hybrid | hybrid < CS-DCT+FIR8 | hybrid < GJ | CS8/hybrid | GJ/hybrid |
|---|---|---|---|---|---|---|---|---|---|---|---|
| random_k18 | 0.083 | 0.082 | 0.065 | 0.068 | 0.064 | 0.097 | 0.072 | 6/8 | 8/8 | 1.32× | 1.29× |
| blob_k18 | 0.688 | 0.684 | 0.196 | 0.327 | 0.161 | 0.335 | 0.255 | 7/8 | 8/8 | 2.09× | 1.19× |
| side_wall | 0.172 | 0.171 | 0.066 | 0.077 | 0.056 | 0.084 | 0.064 | 7/8 | 8/8 | 1.83× | 1.27× |
| deck_row | 0.087 | 0.087 | 0.060 | 0.064 | 0.056 | 0.091 | 0.054 | 6/8 | 8/8 | 1.55× | 1.24× |

Self-validated CS error (median over nodes, segments) eps/var = 0.105; true missing-sample error/var = 0.072.

**q = 0.5** (8 energetic segments; max |cs_fir8 - stored cs_dct_fir| = 2.3e-13)

| Pattern | cs_fir8 | cs_fir8_fill | cs_fir8_nz | cs_fir32 | cs_fir32_nz | gj | hybrid | hybrid < CS-DCT+FIR8 | hybrid < GJ | CS8/hybrid | GJ/hybrid |
|---|---|---|---|---|---|---|---|---|---|---|---|
| random_k18 | 0.049 | 0.047 | 0.045 | 0.047 | 0.048 | 0.060 | 0.054 | 6/8 | 8/8 | 1.07× | 1.08× |
| blob_k18 | 0.469 | 0.472 | 0.157 | 0.171 | 0.141 | 0.272 | 0.243 | 6/8 | 8/8 | 1.27× | 1.08× |
| side_wall | 0.088 | 0.083 | 0.044 | 0.040 | 0.038 | 0.051 | 0.046 | 7/8 | 8/8 | 1.48× | 1.09× |
| deck_row | 0.040 | 0.039 | 0.038 | 0.036 | 0.036 | 0.043 | 0.037 | 5/8 | 8/8 | 1.06× | 1.14× |

Self-validated CS error (median over nodes, segments) eps/var = 0.018; true missing-sample error/var = 0.017.