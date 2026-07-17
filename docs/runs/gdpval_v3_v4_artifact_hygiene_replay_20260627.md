# GDPval v3 + v4 Artifact Hygiene Replay

Date: 2026-06-27
Runs checked:

- `docs/runs/gdpval_batch_gemma4_clean_v3_policy_off`
- `docs/runs/gdpval_batch_gemma4_clean_v4_policy_off`

## Purpose

The official clean v3 and v4 runs failed the artifact gate. After hardening
`clean_artifact_markdown()` and source URL insertion, this replay checks whether
the current code handles the observed failure classes without modifying the
frozen run records.

## Result

| Run | Official artifact failures | Current-code replay passes |
|---|---:|---:|
| Clean v3 | 6 | 6 |
| Clean v4 | 2 | 2 |
| Combined | 8 | 8 |

Failure classes covered:

- `missing_inline_source_or_image_url`
- `meta_or_refusal_language`

## Interpretation

The known artifact failure classes are addressed by the current cleaner and URL
insertion path. This does not retroactively promote clean v3 or clean v4 because
their official records were produced before the patch. The next promotion-grade
artifact result must come from a fresh run or a new owned domain pack using the
current code.
