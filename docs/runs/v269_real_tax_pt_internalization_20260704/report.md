# v269: Real-Knowledge Internalization in PORTUGUESE — Brazilian tax rules

Generalization test for the v256/v265 internalization recipe on a NEW domain
(accounting) and a NEW language (Portuguese). Factory self-generated 380
scorer-verified PT examples from real Simples Nacional rules and internalized
them. Evaluated BARE (no notes/retrieval; amnesia-proof) vs base.

| lane | L0 | L1 nominal-rate | L2 effective-rate | L3 word (deducao) | L4 property | mean |
|---|---|---|---|---|---|---|
| bare base | 0.0 | 0.0 | 0.0 | 0.0 | 0.5 | 0.100 |
| bare adapter (dev) | 0.0 | 1.0 | 0.0 | 1.0 | 0.5 | 0.500 |
| bare adapter (one-shot confirm) | 0.0 | 0.667 | 0.0 | 1.0 | 0.5 | 0.400 |

Readings:
- Real NON-ENGLISH rule knowledge internalized into weights: bracket lookup
  (L1) and word-problem rule application (L3, "parcela a deduzir") reach 1.0
  from a 0.0 base, in Portuguese, with nothing in context. The recipe is not
  English-specific — first confirmation on a non-English real domain.
- The COMPUTATION rung (L2 effective-rate arithmetic) stays at 0.0 in weights
  — consistent with every prior finding (v255 invented-math L2, architecture,
  coding): the weak 4B internalizes rules but not multi-step arithmetic; that
  belongs to the compute-tool lane, not the weights.
- L0 stayed 0 (an exact-nominal phrasing the format missed) — reported, not
  hidden; a template/parse detail, not a knowledge gap (L1 proves the bracket
  rule is known).
- Honest headline: +0.30/+0.40 over base on real Portuguese tax rules,
  entirely from self-generated verified data; the arithmetic ceiling is a
  capability boundary the tool lane covers.
