# POWERED knowledge-injection study (data-scale axis: small vs EntiGraph-augmented)

unsloth/gemma-3-4b-it | judge google/gemma-3-12b-it x3 samples | 10 pooled held-out tasks (fixed base, multi-sample)

| condition | mean score | Δ vs base | 95% CI of Δ |
|---|---:|---:|---|
| base | 0.402 | +0.000 | [+0.000, +0.000] |
| adapter_small | 0.395 | -0.007 | [-0.059, +0.046] ~noise (CI spans 0) |
| adapter_aug | 0.438 | +0.036 | [-0.049, +0.121] ~noise (CI spans 0) |
| rag | 0.407 | +0.005 | [-0.077, +0.087] ~noise (CI spans 0) |

**Key test (user's hypothesis):** if `adapter_aug` Δ > 0 with CI excluding 0, then the
adapter failure WAS a data-scale problem (fixable by EntiGraph augmentation), not adapters
themselves. If `adapter_aug` ≈ `adapter_small` ≈ noise while `rag` > 0, retrieval stays the
lever at this (still-modest) augmentation scale.

## n=10 verdict (honest walk-back) — facts-augmentation NOT confirmed
At n=10 the augmented-adapter Δ regressed to **+0.036 (95% CI [−0.05,+0.12], spans 0)** — the n=4
+0.110 was inflated by one dominant task. **Facts-into-weights via ~120-example augmentation does not
reliably improve held-out at 4B.** (Same "small-n regresses" lesson as the seed study; I over-read n=4.)
- RAG was also weak here (+0.005) — grounding likely thin for these specific tasks; a caveat, not a
  win for weights.
- **Crucially this is the FACTS-in-weights test (the WRONG lane).** Facts not internalizing is exactly
  what the routing thesis predicts (facts→RAG). The decisive test is **skill/way-of-working in weights**
  (gdpval_weights_lane.py), now running — that is the North Star (does the model GROW on the right content).
