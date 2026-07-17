# POWERED knowledge-injection study (data-scale axis: small vs EntiGraph-augmented)

unsloth/gemma-3-4b-it | judge google/gemma-3-12b-it x3 samples | 4 pooled held-out tasks (fixed base, multi-sample)

| condition | mean score | Δ vs base | 95% CI of Δ |
|---|---:|---:|---|
| base | 0.420 | +0.000 | [+0.000, +0.000] |
| skill_weights | 0.371 | -0.049 | [-0.094, -0.005] HARMS (CI<0) |
| facts_weights | 0.427 | +0.007 | [-0.132, +0.145] ~noise (CI spans 0) |
| rag | 0.401 | -0.019 | [-0.128, +0.089] ~noise (CI spans 0) |
| skill_plus_rag | 0.332 | -0.088 | [-0.231, +0.055] ~noise (CI spans 0) |

**Key test (user's hypothesis):** if `adapter_aug` Δ > 0 with CI excluding 0, then the
adapter failure WAS a data-scale problem (fixable by EntiGraph augmentation), not adapters
themselves. If `adapter_aug` ≈ `adapter_small` ≈ noise while `rag` > 0, retrieval stays the
lever at this (still-modest) augmentation scale.
