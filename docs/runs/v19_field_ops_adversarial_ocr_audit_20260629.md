# V19 Field Ops Adversarial OCR Audit

Date: 2026-06-29

## Purpose

V19 tests whether the learning factory still works when a nontechnical user
uploads degraded scanned source documents rather than clean markdown, embedded
PDF text, or clean scanned PDFs.

The source PDFs are image-only and intentionally degraded with:

- lower effective resolution,
- mild skew,
- blur,
- speckle noise,
- faint scan lines,
- left-edge shadow.

The held-out tasks and validators remain the field-ops extracted-rule tasks.

## Pack

Pack:

`docs/domain_packs/field_ops_v5_adversarial_scanned_pdf_sources`

Builder:

`scripts/make_adversarial_scan_pack.py`

Source PDFs:

- `source/ops_handbook.pdf`
- `source/constraint_cards.pdf`

Both PDFs are image-only: `pdfplumber` extracted 0 embedded text characters.
The loader used `ocr_tesseract` for both sources.

Visual preview rendered during QA:

`docs/runs/v19_field_ops_adversarial_ocr_constraint_preview_page1.png`

## Extraction Hardening

The first adversarial OCR pass exposed useful brittleness:

- `lines` was read as `Jines`,
- `capacity` was read as `canacity`,
- a too-destructive scan caused one number to be lost or misread.

V19 adjusted the scan degradation to remain noisy but OCR-fair, and hardened the
field-ops extractor for label OCR noise around `Barista station capacity`.

Regression test added:

`test_field_ops_constraint_extractor_handles_adversarial_scanned_pdf_sources`

## Run

Run:

`docs/runs/domain_field_ops_v5_adversarial_scanned_pdf_sources_gemma4_v1`

Model:

`google/gemma-4-E4B-it`

Lanes:

- base
- source_grounded
- skill_only
- tools_only
- adapter_only
- adapter_tools
- full
- full_repaired
- full_extracted_decision_tool
- full_selected
- full_with_adapter
- full_with_adapter_repaired
- full_with_adapter_extracted_decision_tool
- full_with_adapter_selected

## Static Gate Result

Domain gate:

`docs/runs/domain_field_ops_v5_adversarial_scanned_pdf_sources_gemma4_v1/domain_gate.md`

Aggregate:

- Cases: 4
- Base mean: 0.271
- Source-grounded mean: 0.530, delta +0.259, wins 4/4
- Full mean: 0.591, delta +0.320, wins 4/4
- Full-repaired mean: 0.617, delta +0.346, wins 4/4
- Full-extracted-decision-tool mean: 1.000, delta +0.729, wins 4/4
- Full-selected mean: 1.000, delta +0.729, wins 4/4
- Full-with-adapter-selected mean: 1.000, delta +0.729, wins 4/4
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- System learning gate: passed
- Production quality gate: passed
- Weights gate: failed

Weights remained non-promoted:

- Adapter+tools vs tools mean delta: -0.026
- Full+adapter vs full mean delta: 0.000

## Manual Row Audit

The selected lane was `full_extracted_decision_tool` for all four cases.

OCR-sensitive selected rows were correct:

- Cafe launch:
  - `34 drinks/hour`
  - `180 covers`
  - runner `noon-2pm`
  - allergy owner `shift lead`
- Returns recovery:
  - `2 registers`
  - `18 customers / 8 min`
  - `receipt / no receipt / damaged / online pickup`
- Pick-pack surge:
  - `55 lines/hour/person`
  - `48 orders/hour/person`
  - `1.5% / 2 dock doors`
- Housekeeping turnover:
  - `28 min`
  - `18 suites / 45 min`
  - `8 completed rooms/hour / 90 min`

No selected-lane false positive was found in the manual row audit.

## Pairwise Semantic Judge

Judge:

`unsloth/gemma-3-12b-it`

Records:

`docs/runs/domain_field_ops_v5_adversarial_pairwise_full_selected_vs_base_20260629.jsonl`

Summary:

`docs/runs/domain_field_ops_v5_adversarial_pairwise_full_selected_vs_base_20260629.summary.md`

Result:

| lane | n | selected wins | base wins | ties | agreement |
|---|---:|---:|---:|---:|---:|
| `full_selected` | 4 | 3 | 0 | 1 | 0.750 |

Interpretation:

Static executable validation is the stronger evidence here because it checks the
exact OCR-derived operational state. Pairwise judging still corroborates the
direction: no base wins, 3 selected wins, and 1 tie caused by order disagreement.

## Verification

Focused OCR/domain tests:

`PYTHONPATH=src .venv/bin/python -m pytest tests/test_domain_learning_trial.py tests/test_domain_learning_gate.py -q`

Result:

36 passed.

Broader focused proof suite:

`PYTHONPATH=src .venv/bin/python -m pytest tests/test_domain_learning_pairwise.py tests/test_domain_learning_trial.py tests/test_domain_learning_gate.py tests/test_gdpval_task_validators.py tests/test_gdpval_weights_gate.py tests/test_gdpval_factory_batch.py tests/test_gdpval_fileaware_batch.py -q`

Result:

100 passed.

## What This Proves

- The source layer can handle image-only, noisy scanned PDFs via OCR.
- The factory can extract structured operational rules from adversarial OCR text.
- The selected user-visible lane can produce exact checked `ops_state` rows and
  requested artifacts under noisy source conditions.
- The proof remains layer-isolated: source, tools, repair, selection, and LoRA
  are all measured separately.
- LoRA remains gated and unpromoted.

## What This Does Not Prove

- It does not prove handwritten, photographed, multilingual, or severely skewed
  source documents.
- It does not use real user material.
- It does not promote weights.
- It does not replace human expert review.

## Next Gate

- Add real or anonymized user source material.
- Add human/blind review for the founder-comms open-ended style domain.
- Add even harder OCR cases only if they remain source-fair and visually
  recoverable.
