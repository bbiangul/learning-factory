# GDPval File-Aware V5/V7 Preregistration

Date: 2026-06-28

## Purpose

Run a cleaner, reviewer-grade file-aware GDPval attribution experiment after a
manual audit found false-positive and false-negative risks in the evaluator.

The key claim under test:

> A local whole-system factory lane beats base prompt-only on fresh attached-file
> GDPval tasks, and the measured gain can be attributed across attachment access,
> artifact tooling, and skill text.

## Why V5 Exists

Earlier v3/v4 preregistration attempts were demoted to development evidence after
manual audit:

- v3 used artifact signatures contaminated by reference filenames,
- v4 still had source/output ambiguity in several sampled prompts,
- the validator could overcredit readable but under-length PDF/PPTX decks.

V5 was generated after fixing those evaluator problems, but a further manual
audit found optional image-source wording and PNG/excel-document support issues.
V7 then exposed that PNG moodboards are not yet semantically supported by the
current artifact stack. V9 supersedes V5/V7 and is the active clean manifest for
supported artifacts only.

Manual audit record:

`docs/runs/gdpval_fileaware_v3_manual_eval_audit_20260628.md`

## Locked Manifest

- Active manifest:
  `docs/runs/gdpval_fileaware_manifest_20260628_v9_preregistered_supported_artifacts.json`
- Model: `google/gemma-4-E4B-it`
- Selection mode: stratified random
- Seed: `20260628`
- Candidate pool after exclusions: 45 unused attached-file GDPval tasks
- Excluded prior/contaminated task IDs: 80
- Selected cases: 30
- Occupations: 24
- Artifact signatures represented: 3

Selected artifact signature counts:

| signature | cases |
|---|---:|
| `docx` | 17 |
| `pdf` | 4 |
| `xlsx` | 9 |

The corrected candidate pool is less artifact-diverse than v3 because many
multi-artifact signatures were artifacts of the old parser reading reference
file names as requested deliverables.

## Lanes

| lane | definition |
|---|---|
| `base` | prompt only; no attachment extracts; no artifact tools |
| `attachment_only` | prompt plus extracted attachment context; no artifact tools |
| `attachment_artifact` | prompt plus extracted attachment context plus minimal artifact wrapper/tools |
| `full_fileaware` | prompt plus extracted attachment context plus generic document skill plus artifact tools |

## Evaluator Fixes Before V5

- `requested_artifacts()` strips concrete source filenames before output-format
  detection.
- Source phrases such as "using the attached Word document" and "attached PDF
  file contains" are ignored for output artifact detection.
- Output phrases such as "deliver in word" and "deliver in excel" are detected.
- Output phrases such as "excel document" and "PNG format" are detected.
- Optional open-source image language no longer forces URL/source failures.
- PNG is excluded from the promotion-grade manifest until a real moodboard/image
  renderer exists; the current table-image renderer is insufficient for
  moodboard tasks.
- Deep artifact validation opens generated DOCX/XLSX/PDF/PPTX files.
- Deep artifact validation flags PDF/PPTX count mismatches when prompt/rubric
  specifies slide/page counts.

Focused tests:

```bash
.venv/bin/python -m pytest tests/test_gdpval_factory_batch.py tests/test_gdpval_fileaware_batch.py -q
```

Current result: `21 passed`.

## Frozen Commands

Generate:

```bash
PYTHONPATH=src .venv/bin/python scripts/gdpval_fileaware_batch.py \
  --manifest docs/runs/gdpval_fileaware_manifest_20260628_v9_preregistered_supported_artifacts.json \
  --out-dir docs/runs/gdpval_fileaware_gemma4_20260628_v9_preregistered \
  --stage generate
```

Judge:

```bash
LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src \
  .venv/bin/python scripts/gdpval_fileaware_batch.py \
  --manifest docs/runs/gdpval_fileaware_manifest_20260628_v9_preregistered_supported_artifacts.json \
  --out-dir docs/runs/gdpval_fileaware_gemma4_20260628_v9_preregistered \
  --stage judge
```

## Pass Criteria

Primary full-system gate:

- `full_fileaware` mean judge delta vs base > 0
- `full_fileaware` median judge delta vs base > 0
- `full_fileaware` loss fraction <= 0.25
- severe missing-file failures: 0
- artifact failures <= 1/30

Attribution read:

- `attachment_only` vs `base`: value of file access.
- `attachment_artifact` vs `attachment_only`: value of file-writing/tool wrapper.
- `full_fileaware` vs `attachment_artifact`: value of reusable document skill.

## Manual Audit Requirement

Before treating v5 as a proof result, manually inspect:

- at least 5 generated cases across DOCX, XLSX, PDF, and PPTX,
- every artifact-validation failure,
- at least 3 apparent high-scoring wins for false-positive risk,
- at least 3 apparent losses for false-negative risk,
- all cases where local judge and structural/artifact checks disagree.

Manual inspection should look for:

- wrong requested format,
- under-length decks/reports,
- empty or unreadable files,
- missing required sections,
- hallucinated values from attachments,
- false source/image URL failures,
- judge overcrediting due to fluent but shallow content.

## Status

- V9 manifest locked.
- Evaluator parser tests passed.
- Clean generation not yet complete at preregistration time.
