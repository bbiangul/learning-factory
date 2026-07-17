# GDPval Artifact Smoke Result

Date: 2026-06-27
Model: `google/gemma-4-E4B-it`
Purpose: artifact/tooling validation only

## Setup

- Manifest: `docs/runs/gdpval_artifact_smoke_manifest_20260627.json`
- Fresh text-only GDPval prompts selected from task IDs not used in the original
  two-case proof or the 2026-06-27 batch manifests.
- No adapter training.
- No base-vs-factory content judgement.
- Full lane only: retrieval, generic document skill, cleanup, source URL
  insertion, and document tools.

## First Smoke Run

- Run directory: `docs/runs/gdpval_artifact_smoke_20260627`
- Cases: 16
- Requested artifacts: DOCX `5`, PDF `8`, XLSX `5`, PPTX `1`
- Artifact failures: `2/16`
- Failure type: `meta_or_refusal_language`
- New failure patterns found:
  - photo placeholder line, e.g. "Imagine a photo here"
  - Markdown code fences in a software README-style deliverable

## Patch

The artifact cleaner now strips insert/place/imagine image/photo/placeholder
lines before validation. Regression coverage was added in
`tests/test_gdpval_factory_batch.py` for photo placeholders and code fences.

## Repair Validation

- Run directory: `docs/runs/gdpval_artifact_smoke_20260627_v2_repair`
- Cases: 16
- Requested artifacts: DOCX `5`, PDF `8`, XLSX `5`, PPTX `1`
- Artifact failures: `0/16`
- Artifact gate: passed
- Mean structural score: `0.740`

## Repair-Validation Content Check

- Summary:
  `docs/runs/gdpval_artifact_smoke_20260627_v2_repair/content_judge_summary.md`
- Base outputs:
  `docs/runs/gdpval_artifact_smoke_20260627_v2_repair/base_outputs.jsonl`
- Judge records:
  `docs/runs/gdpval_artifact_smoke_20260627_v2_repair/content_judge.jsonl`

| Cases | Base mean | Full mean | Mean delta | Median delta | Wins | Losses | Ties | Artifact failures | Gate |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 16 | 0.400 | 0.475 | +0.076 | +0.072 | 9 | 3 | 4 | 0 | passed |

This check generated fresh base outputs for the same 16 prompts and judged those
against the repaired full outputs with `unsloth/gemma-3-12b-it`. It passed the
same mean/median/loss-fraction content gate and had zero artifact failures.

## Interpretation

The current document/tooling path can produce requested artifacts cleanly across
the remaining GDPval text-only artifact prompts. This validates the artifact
hygiene patch end to end, and the repaired full lane still beats fresh base
outputs on this tail set under the local 12B judge.

This is not a new clean promotion proof because the v2 repair run used the same
prompts after the first smoke run exposed two cleaner gaps.
