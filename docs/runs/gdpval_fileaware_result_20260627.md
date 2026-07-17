# GDPval File-Aware Clean Result

Date: 2026-06-27
Model: `google/gemma-4-E4B-it`
Judge: `unsloth/gemma-3-12b-it`

## Question

Can the post-factory system beat the base model on fresh held-out GDPval tasks
while preserving artifact quality, when the tasks require attached files?

## Method

Two clean file-aware manifests were frozen before generation:

- v1 manifest: `docs/runs/gdpval_fileaware_manifest_20260627.json`
- v2 manifest: `docs/runs/gdpval_fileaware_manifest_20260627_v2.json`

The base lane received only the GDPval prompt. The full factory lane received:

- the GDPval prompt,
- extracted text/table context from the attached reference file,
- the generic artifact-ready document skill,
- document tools for DOCX/PDF/XLSX creation.

No adapter training was used in this file-aware batch. The proof target here is
whole-system factory capability, not weights-only internalization.

## Clean v1

Run: `docs/runs/gdpval_fileaware_gemma4_20260627`

| Cases | Base mean | Full mean | Mean delta | Median delta | Wins | Losses | Ties | Artifact failures | Promotion |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 8 | 0.297 | 0.558 | +0.261 | +0.232 | 5 | 2 | 1 | 1 | failed |

Interpretation: v1 passed the content gate but failed artifact promotion because
one prompt required a disclosures link that the generated PDF omitted.

## Clean v2

Run: `docs/runs/gdpval_fileaware_gemma4_20260627_v2`

| Cases | Base mean | Full mean | Mean delta | Median delta | Wins | Losses | Ties | Artifact failures | Promotion |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 8 | 0.250 | 0.449 | +0.199 | +0.100 | 6 | 1 | 1 | 0 | passed |

Structural prescreen for v2:

- Base structural mean: `0.173`
- Full structural mean: `0.957`
- Structural delta: `+0.784`
- Artifact failures: `0/8`

Requested artifacts in v2:

- XLSX: 5 tasks
- DOCX: 2 tasks
- PDF + DOCX: 1 task

The run created all requested artifacts:

- `docs/runs/gdpval_fileaware_gemma4_20260627_v2/artifacts/`

## Pairwise Check

Pairwise report:
`docs/runs/gdpval_fileaware_v2_pairwise_full_vs_base.summary.md`

| Cases | Factory wins | Base wins | Ties | Factory win frac | Factory win+tie frac | Agreement |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 4 | 0 | 4 | 0.500 | 1.000 | 0.500 |

The dual-order pairwise check is conservative: order disagreements are demoted to
ties. It produced no position-consistent base wins on the clean v2 file-aware
batch.

## Interpretation

Clean file-aware v2 is the first promotion-grade local GDPval proof in this
campaign where the full factory lane passes both gates together:

- content gate passed under the local 12B rubric judge,
- artifact gate passed with `0/8` failures,
- pairwise check produced no base wins.

This proves a local whole-system learning-factory claim: a base model seeing only
the prompt is meaningfully weaker than the post-factory system that can extract
attached reference files and produce the required deliverables.

Limits:

- This is not an official GDPval leaderboard result.
- This is not a weights-only/internalization proof.
- The judge is local and automated; pairwise corroboration helps but is not an
  independent human or official grader.
