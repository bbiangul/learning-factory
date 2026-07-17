# GDPval Clean v3 + v4 Pairwise Full-vs-Base Summary

Date: 2026-06-27
Judge: `unsloth/gemma-3-12b-it`
Lane compared against base: `full`

Input records:

- `docs/runs/gdpval_clean_v3_pairwise_full_vs_base.jsonl`
- `docs/runs/gdpval_clean_v4_pairwise_full_vs_base.jsonl`

## Result

| Batch | Cases | Factory wins | Base wins | Ties | Factory win frac | Factory win+tie frac | Agreement |
|---|---:|---:|---:|---:|---:|---:|---:|
| Clean v3 | 14 | 10 | 0 | 4 | 0.714 | 1.000 | 0.714 |
| Clean v4 | 10 | 7 | 0 | 3 | 0.700 | 1.000 | 0.700 |
| Combined | 24 | 17 | 0 | 7 | 0.708 | 1.000 | 0.708 |

## Interpretation

The dual-order pairwise check corroborates the scalar rubric gate: across 24
clean held-out cases, the pairwise judge never produced a position-consistent
base win. It produced 17 position-consistent factory wins and 7 ties caused by
order disagreement.

This is a second measurement view, not a fully independent external judge. It
uses the same local 12B model family as the scalar rubric judge, but it changes
the prompt shape and applies the stricter dual-order tie rule to reduce
position-bias false positives.
