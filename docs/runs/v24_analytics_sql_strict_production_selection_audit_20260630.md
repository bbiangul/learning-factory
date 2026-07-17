# V24 Analytics SQL Strict Production Selection Audit

Date: 2026-06-30

Run:

`docs/runs/domain_analytics_sql_v1_gemma4_v5_strict_production_selection`

Gate:

`docs/runs/domain_analytics_sql_v1_gemma4_v5_strict_production_selection/domain_gate.json`

Updated matrix:

`docs/runs/v24_domain_learning_proof_matrix_20260630.json`

Readable matrix:

`docs/runs/v24_domain_learning_proof_matrix_20260630.md`

## Purpose

V24 targets the most tractable non-production-clean domain from the V23 matrix:
`analytics_sql_v1`. The goal is to make the user-facing route strict-clean
without weakening the validator and without promoting weights.

The change is deliberately product-shaped:

- prefer strict-passing candidates over higher-scoring invalid candidates,
- rebuild SQL-tool lanes during revalidation,
- remove placeholder table scaffold from SQL-tool outputs,
- keep nested selection provenance so contribution attribution names the real
  leaf layer, such as `full_sql_tool`.

## Code Changes

- `scripts/domain_learning_trial.py`
  - selection now prefers strict-passing candidates before raw score;
  - selection records `selected_leaf_from` for nested provenance;
  - revalidation rebuilds SQL-tool lanes from constrained source lanes;
  - SQL-tool cleanup removes placeholder table rows and fixes the inventory
    urgency phrase using prompt-visible language.
- `scripts/domain_learning_gate.py`
  - gate-side lane selection now uses the same strict-aware ranking.
- `scripts/domain_learning_proof_matrix.py`
  - selection-source counts now use `selected_leaf_from` when present.

## Analytics Result

| metric | value |
|---|---:|
| cases | 4 |
| base mean | 0.309 |
| user-selected mean | 1.000 |
| production delta vs base | +0.691 |
| wins vs base | 4/4 |
| artifact failure tasks | 0 |
| executable failure tasks | 0 |
| production strict failure tasks | 0 |
| meta failure tasks | 0 |
| production quality gate | passed |
| weights gate | failed |

All four analytics production-selected outputs trace to `full_sql_tool`.

The adapter path still has strict failures in 3 of 4 cases, and the same-surface
weights comparisons remain negative:

- adapter+tools vs tools: -0.025,
- full+adapter vs full: -0.043.

That is the desired attribution boundary: analytics production value comes from
SQL-tool repair/validation and strict selection, not LoRA.

Focused verification suite: 109 passed.

## Updated Cross-Domain Matrix

| metric | V23 | V24 |
|---|---:|---:|
| runs | 5 | 5 |
| held-out cases | 20 | 20 |
| base mean | 0.358 | 0.358 |
| user-selected mean | 0.952 | 0.957 |
| user-selected delta vs base | +0.595 | +0.599 |
| user-selected wins vs base | 20/20 | 20/20 |
| production-clean runs | 3/5 | 4/5 |
| production-clean cases | 12/20 | 16/20 |
| production-clean delta vs base | +0.642 | +0.654 |
| weights-promoted runs | 0/5 | 0/5 |

## What This Proves

V24 proves a new production-clean domain surface: analytics SQL. The factory can
take a weak local base, route through executable SQL repair and validation, and
select a strict-clean user-visible answer across four frozen held-out analytics
cases.

It also proves a better attribution mechanism. The matrix now reports the leaf
contributor, so analytics is counted as `full_sql_tool`, not an opaque selected
wrapper.

## What This Does Not Prove

- It does not prove generic SQL synthesis across arbitrary databases.
- It does not prove weights learning.
- It does not add real user data.
- It does not make the architect domain production-clean.
- It relies on the existing synthetic analytics task validators and canonical
  SQL repair path, so it should be treated as production-routing evidence, not
  broad SQL-agent generalization.

## Safe Claim After V24

The learning factory now has synthetic cross-domain system proof with 20/20
selected wins and 16/20 production-clean held-out cases across four clean
domains: analytics SQL, member benefits, adversarial scanned/OCR field ops, and
founder comms.

Unsafe claims:

- The weights learned SQL.
- The factory is production-clean in all domains.
- The analytics SQL tool generalizes beyond the current synthetic benchmark.
- The result is proven on real user material.

## Next Gate

The remaining synthetic production-clean target is `architect_studio_v1`.
Beyond that, the proof needs real or anonymized user material, blind human/expert
review, or a weights-positive result that survives same-surface controls.
