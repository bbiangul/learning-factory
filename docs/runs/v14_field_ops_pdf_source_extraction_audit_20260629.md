# V14 Field Ops PDF Source Extraction Audit

Date: 2026-06-29

## Run

Pack:

`docs/domain_packs/field_ops_v3_pdf_sources`

Manifest:

`docs/runs/domain_field_ops_v3_pdf_sources_manifest_20260629.json`

Run:

`docs/runs/domain_field_ops_v3_pdf_sources_gemma4_v1`

Model:

`google/gemma-4-E4B-it`

## Purpose

V14 tests whether the field-ops extracted-rule proof survives PDF source
documents. V13 used markdown source files. V14 stores the field-ops handbook and
constraint cards as PDFs, extracts text with `pdfplumber`, then runs the same
factory lanes and production gate.

## PDF Checks

PDF sources:

- `docs/domain_packs/field_ops_v3_pdf_sources/source/constraint_cards.pdf`
- `docs/domain_packs/field_ops_v3_pdf_sources/source/ops_handbook.pdf`

Rendering:

- Rendered with Poppler `pdftoppm`.
- Constraint cards: 2 pages.
- Ops handbook: 2 pages.
- Visual spot check confirmed readable text and visible required source facts.

Extraction:

- `constraint_cards.pdf`: 2,242 extracted characters.
- `ops_handbook.pdf`: 1,682 extracted characters.
- Extractor found all four field-ops sections and produced expected workstreams.

## Final Gate

| lane | mean score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.275 | - | - |
| `source_grounded` | 0.564 | +0.289 | 4 |
| `skill_only` | 0.351 | +0.076 | 3 |
| `tools_only` | 0.309 | +0.034 | 3 |
| `adapter_only` | 0.245 | -0.030 | 0 |
| `adapter_tools` | 0.277 | +0.002 | 0 |
| `full` | 0.649 | +0.374 | 4 |
| `full_repaired` | 0.711 | +0.436 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.725 | 4 |
| `full_selected` | 1.000 | +0.725 | 4 |
| `full_with_adapter` | 0.582 | +0.307 | 4 |
| `full_with_adapter_repaired` | 0.651 | +0.376 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.725 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.725 | 4 |

Production gate:

- System learning gate: passed
- Production quality gate: passed
- Artifact failure tasks: 0
- Executable failure tasks: 0
- Strict domain failure tasks: 0
- Meta failure tasks: 0
- Weights gate: failed

## Manual Audit

The selected lane was `full_extracted_decision_tool` for all four tasks.

Manual row check:

- `ops_holdout_001_cafe_launch`: expected and actual `ops_state` rows matched
  for `barista station`, `runner coverage`, and `allergy escalation`; DOCX and
  XLSX artifacts exist.
- `ops_holdout_002_returns_recovery`: expected and actual rows matched for
  `damaged triage`, `queue control`, and `online pickup`; PDF artifact exists.
- `ops_holdout_003_pick_pack_surge`: expected and actual rows matched for
  `pick station`, `pack station`, and `quality and dock`; DOCX and XLSX
  artifacts exist.
- `ops_holdout_004_housekeeping_turnover`: expected and actual rows matched for
  `standard rooms`, `suites`, and `inspection and linen`; PDF artifact exists.

The manual audit did not find a false positive in the selected V14 lane.

## What This Proves

- The source layer now supports PDF source ingestion for this proof path.
- Extracted operational state can be built from PDF-extracted text, not only
  markdown files.
- The field-ops factory result still passes production quality after moving the
  source documents to PDF.

## What This Does Not Prove

- The PDFs are generated synthetic PDFs, not arbitrary user PDFs.
- This does not prove scanned/OCR documents, tables with complex layout, or
  badly formatted PDFs.
- It still does not prove real-user material.
- LoRA remains unpromoted.

## Next Gate

- Add one real or anonymized user source pack.
- Add OCR/scanned PDF ingestion or adversarial PDF layout.
- Add independent semantic/professional judging for open-ended quality.
