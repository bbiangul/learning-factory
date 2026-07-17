# GDPval File-Aware V3 Preregistration

Date: 2026-06-28

## Purpose

Turn the file-aware GDPval result from a bundled system win into an attribution
experiment that can survive skeptical review.

The central question is no longer only:

> Does the factory beat base prompt-only?

The central question is:

> Which factory component explains the gain: attachment access, artifact tools,
> skill text, or the full combination?

## Locked Manifest

- Manifest:
  `docs/runs/gdpval_fileaware_manifest_20260627_v3_preregistered.json`
- Model: `google/gemma-4-E4B-it`
- Selection mode: stratified random
- Seed: `20260627`
- Candidate pool: 109 unused attached-file GDPval tasks
- Excluded prior file-aware cases: 16
- Selected cases: 30
- Occupations: 20
- Artifact signatures represented: 13

Selected artifact signature counts:

| signature | cases |
|---|---:|
| `xlsx` | 8 |
| `pdf+docx` | 4 |
| `docx+xlsx` | 3 |
| `pdf` | 3 |
| `docx` | 2 |
| `pdf+docx+xlsx` | 2 |
| `xlsx+pptx` | 2 |
| `docx+xlsx+pptx` | 1 |
| `pdf+docx+pptx` | 1 |
| `pdf+pptx` | 1 |
| `pptx` | 1 |
| `pdf+xlsx` | 1 |
| `pdf+xlsx+pptx` | 1 |

## Lanes

| lane | definition |
|---|---|
| `base` | prompt only; no attachment extracts; no artifact tools |
| `attachment_only` | prompt plus extracted attachment context; no artifact tools |
| `attachment_artifact` | prompt plus extracted attachment context plus minimal artifact wrapper/tools |
| `full_fileaware` | prompt plus extracted attachment context plus generic document skill plus artifact tools |

## Frozen Commands

Generate:

```bash
PYTHONPATH=src .venv/bin/python scripts/gdpval_fileaware_batch.py \
  --manifest docs/runs/gdpval_fileaware_manifest_20260627_v3_preregistered.json \
  --out-dir docs/runs/gdpval_fileaware_gemma4_20260628_v3_preregistered \
  --stage generate
```

Judge:

```bash
LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src \
  .venv/bin/python scripts/gdpval_fileaware_batch.py \
  --manifest docs/runs/gdpval_fileaware_manifest_20260627_v3_preregistered.json \
  --out-dir docs/runs/gdpval_fileaware_gemma4_20260628_v3_preregistered \
  --stage judge
```

Pairwise:

```bash
PYTHONPATH=src .venv/bin/python scripts/gdpval_factory_pairwise.py \
  --run-dir docs/runs/gdpval_fileaware_gemma4_20260628_v3_preregistered \
  --lane full_fileaware \
  --out-jsonl docs/runs/gdpval_fileaware_v3_pairwise_full_vs_base.jsonl \
  --out-summary docs/runs/gdpval_fileaware_v3_pairwise_full_vs_base.summary.md
```

## Pass Criteria

Primary full-system gate:

- `full_fileaware` mean judge delta vs base > 0
- `full_fileaware` median judge delta vs base > 0
- `full_fileaware` loss fraction <= 0.25
- severe missing-file failures: 0
- artifact failures <= 1/30

Attribution read:

- If `attachment_only` explains most of the gain, the novelty is that GDPval
  attached-file performance is primarily an information-access bottleneck.
- If `attachment_artifact` explains most of the remaining gain, the novelty is
  that deliverable format/tooling is a distinct bottleneck from reasoning.
- If `full_fileaware` beats `attachment_artifact`, the generic document skill is
  adding capability beyond file access and tooling.
- If all non-base lanes fail, the prior file-aware v2 result was likely too
  small or selection-sensitive.

## Deep Artifact Validation

The v3 runner uses deep artifact validation by default. In addition to checking
requested file existence, it opens generated artifacts and records:

- DOCX paragraphs, tables, table cells, and text characters
- XLSX sheets, nonempty cells, and formula cells
- PDF pages and extracted text characters
- PPTX slides and text characters

This still does not prove semantic correctness. It prevents empty or unreadable
artifacts from passing.

## Status

- Manifest locked.
- Control-lane plumbing smoke passed on an old, previously used file-aware case:
  `docs/runs/gdpval_fileaware_controls_smoke_20260628/summary.md`.
- Clean v3 generation and judging not yet completed at preregistration time.
