# v8 result and v9 freeze (last three leaves)

Completed/frozen: 2026-07-15 (America/Sao_Paulo); v9 frozen before its
database existed.

## v8 result — promotion PASSED, two ladder items short

Rank 64 + doubled count signal produced the second-ever promotion pass, this
time surviving fresh-process reproduction with the count leaf fixed:

- **promotion: 8/8 exact both lanes (1.0)**, fresh-reproduced 8/8 in 31.5 s;
- **H1R2: 7/8** — only task 14 remains (0.57): the champion now uses the
  declared uppercase labels but assigns them to the wrong fields
  (anexo_i="NÃO" instead of "SOMENTE CAPA"); per-field label judgment, not
  copying, is the residual;
- **long gate: 0.976/0.976, 0/2 exact** — the audit counts are now correct
  at 13k and 33k; the single remaining miss on each is the sentence
  `<metric>` placeholder filled with the reading instead of the metric name
  (18.8 s and 44.2 s, far inside the time limits; clean base 0/2);
- retention 12/12, peak under guard, deployed by the product gate.

Retired per the unrelaxed ladder. Three leaves now stand between this
system and a complete pass.

## v9 freeze — rank 128 + per-field label assignment

1. **Rank 128, one tail layer** (probe footprint 10.8 GiB): rank 64 fixed
   far-context numeric binding where rank 32 could not; rank 128 targets
   the one remaining far-context binding (metric NAME vs value in the
   sentence at 13k+).
2. **Contract finals restructured to mirror the H1R2 task-14 shape
   generically**: seven keys with two file-state fields labeled from the
   same declared set (judged separately, including unequal states), a
   YES/NO content field, risk and action sets — all copy-byte-exact, all
   states covered across two vocabularies.

- generator: `generate_production_scale_v9_training.py`, SHA-256
  `d38c22b50abd231215d505440887982e8fb6a67f32ec64501a813b6b9c3a22c2`;
- training: `production_scale_v9_training.json`, SHA-256
  `8e4e5628345cb223fdef593dd3ff240410c188fe4b19f8a13a9138d89eed326d`,
  canonical `557db60062537ad91e2c785944cd783411eba4954607416f6744f3770650bb15`;
- config (rank 128):
  `configs/govmachine_challenge_qwen35_4b_production_scale_v9_1l_r128.yaml`,
  SHA-256 `82b4d3fd1b11159181fc8925c78a2deeaf1e6412e159af7f34c8a49e54526f10`;
- new empty database ending
  `backbone_campaign_qwen35_4b_production_scale_v9_1l_r128`.

UI-only flow, single Practice start, gates byte-locked, ladder unrelaxed.
