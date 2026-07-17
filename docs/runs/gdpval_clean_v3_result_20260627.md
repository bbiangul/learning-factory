# GDPval Clean V3 Result

Date: 2026-06-27
Model: `google/gemma-4-E4B-it`
Judge: `unsloth/gemma-3-12b-it`

## Setup

This run used a fresh manifest after the earlier proof, diagnostic, and clean-v2
failure sets had become dev evidence.

- Manifest: `docs/runs/gdpval_batch_manifest_20260627_clean_v3.json`
- Run directory: `docs/runs/gdpval_batch_gemma4_clean_v3_policy_off`
- Occupations: 7 unused GDPval occupations.
- Held-out cases: 14.
- Sibling train tasks: 1 per occupation.
- Full factory adapter policy: `off`; adapters were trained and measured, but
  not promoted into the full factory lane.

## Structural Prescreen

| Lane | Mean structural | Delta vs base | Wins vs base |
|---|---:|---:|---:|
| `base` | 0.244 | - | - |
| `adapter_only` | 0.173 | -0.071 | 1 |
| `full` | 0.790 | +0.546 | 13 |

Structural scoring is only a prescreen; the 12B rubric judge is the content gate.

## 12B Rubric Judge

| Lane | Mean judge score | Delta vs base | Wins vs base |
|---|---:|---:|---:|
| `base` | 0.393 | - | - |
| `adapter_only` | 0.479 | +0.086 | 4 |
| `full` | 0.538 | +0.145 | 11 |

Full-factory judge deltas:

- Mean delta: `+0.144`
- Median delta: `+0.148`
- Wins: `11/14`
- Losses: `3/14`
- Loss fraction: `0.214`

Adapter-only judge deltas:

- Mean delta: `+0.085`
- Median delta: `0.000`
- Wins: `4/14`
- Losses: `1/14`

## Gate Verdict

Content gate for `full`: **passed**.

- Mean delta is positive.
- Median delta is positive.
- Loss fraction is below the `0.25` threshold.

Artifact gate for `full`: **failed**.

- Artifact validation failures: `6/14`.
- Most failures were missing inline source/image URLs.
- One failure still contained meta/refusal language.

Promotion gate for `full`: **failed for production**, because content passed
but artifact hygiene did not.

Weights-only gate for `adapter_only`: **failed**.

- The adapter-only mean improved, but median was zero and the lane won only
  `4/14` cases.

## Honest Claim

The clean v3 run proves a meaningful system-level capability gain on fresh
held-out GDPval cases under the local 12B judge: the post-learning factory lane
beats the base model on mean, median, and win rate.

It does **not** yet prove reliable weights-only learning, and it does **not** yet
meet the production artifact gate.

## Next Work

1. Tighten artifact/source fulfillment so full outputs pass validation.
2. Add a source/image URL injector for tasks that explicitly request links,
   photos, sources, or verifiability.
3. Add this gate logic to `Engine.learn()` so harmful adapters are not promoted.
4. Run pairwise/reference judging on the clean v3 artifacts, or use an official
   GDPval-style grader if available.
