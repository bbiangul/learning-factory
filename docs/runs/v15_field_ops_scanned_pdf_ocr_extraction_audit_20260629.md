# V15 Field Ops Scanned PDF OCR Extraction Audit

Date: 2026-06-29

## Run

Pack:

`docs/domain_packs/field_ops_v4_scanned_pdf_sources`

Manifest:

`docs/runs/domain_field_ops_v4_scanned_pdf_sources_manifest_20260629.json`

Run:

`docs/runs/domain_field_ops_v4_scanned_pdf_sources_gemma4_v1`

Model:

`google/gemma-4-E4B-it`

## Purpose

V15 tests whether the extracted-rule path survives image-only scanned-style PDF
sources. V14 used PDFs with embedded text. V15 stores the field-ops handbook and
constraint cards as rasterized PDFs, forcing the source loader to use OCR before
the factory can extract operational state.

## OCR Checks

Scanned PDF sources:

- `docs/domain_packs/field_ops_v4_scanned_pdf_sources/source/constraint_cards.pdf`
- `docs/domain_packs/field_ops_v4_scanned_pdf_sources/source/ops_handbook.pdf`

Rendering:

- Rendered with Poppler `pdftoppm`.
- Visual spot check confirmed readable scanned-style source facts.

Extraction:

- `constraint_cards.pdf`: `ocr_tesseract`, 2,290 extracted characters.
- `ops_handbook.pdf`: `ocr_tesseract`, 1,647 extracted characters.
- Extractor found all four field-ops sections and produced expected workstreams.

## Final Gate

| lane | mean score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.275 | - | - |
| `source_grounded` | 0.597 | +0.322 | 4 |
| `skill_only` | 0.351 | +0.076 | 3 |
| `tools_only` | 0.309 | +0.034 | 3 |
| `adapter_only` | 0.245 | -0.030 | 0 |
| `adapter_tools` | 0.277 | +0.002 | 0 |
| `full` | 0.616 | +0.341 | 4 |
| `full_repaired` | 0.636 | +0.361 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.725 | 4 |
| `full_selected` | 1.000 | +0.725 | 4 |
| `full_with_adapter` | 0.642 | +0.367 | 4 |
| `full_with_adapter_repaired` | 0.616 | +0.341 | 4 |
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

The manual audit did not find a false positive in the selected V15 lane.

## What This Proves

- The source layer can fall back from embedded PDF text extraction to OCR for
  scanned-style PDFs in this proof path.
- OCR text can feed the same extracted operational-state layer and still pass
  strict production quality.
- The factory remains materially stronger than the weak base under a harder
  ingestion condition.

## What This Does Not Prove

- The scanned PDFs are generated synthetic scans, not arbitrary real user scans.
- It does not prove handwritten documents, low-resolution photos, skewed pages,
  noisy backgrounds, or multilingual OCR.
- It still does not prove real-user material or independent expert semantic
  quality.
- LoRA remains unpromoted.

## Next Gate

- Add one real or anonymized user source pack.
- Add adversarial OCR noise, skew, or low-resolution scans.
- Add an independent semantic/professional judge for open-ended quality.
