# V13 Field Ops Extracted Constraints Audit

Date: 2026-06-29

## Run

Pack:

`docs/domain_packs/field_ops_v2_extracted_constraints`

Manifest:

`docs/runs/domain_field_ops_v2_extracted_constraints_manifest_20260629.json`

Run:

`docs/runs/domain_field_ops_v2_extracted_constraints_gemma4_v1`

Model:

`google/gemma-4-E4B-it`

## Purpose

V13 tests whether extracted executable rules generalize beyond benefits policy
claims. The new field-ops pack asks the factory to derive an `ops_state` JSON
block from field-operations constraint cards for staffing, triage, throughput,
and turnover plans.

This is the second extracted-rule domain after member benefits.

## Design

- Created `field_ops_v2_extracted_constraints` from `field_ops_v1`.
- Preserved the four field-ops held-out tasks.
- Added machine-checkable `ops_state` validation rows to each held-out task.
- Added a field-ops extractor that reads constraint-card sections and produces
  rows with `workstream`, `metric`, `decision`, `owner`, `risk`, and `reason`.
- Kept weights isolated through `adapter_only`, `adapter_tools`, and
  `full_with_adapter` lanes.

## First Gate

The first V13 gate passed system learning but failed production quality.

First-gate issues:

- Cafe: one conflicting generated rate remained.
- Returns: exact `Queue Triage Table` and `Decisions Needed` headings were
  missing.
- Pick-pack: exact sections/table and a conflicting order-count fact remained.
- Housekeeping: exact sections/table were missing.

Repair added:

- Remove lines containing known forbidden source-conflicting facts.
- For `ops_state` tasks, add missing required field-ops sections from extracted
  rows.
- For `ops_state` tasks, add missing required field-ops tables from extracted
  rows.
- Keep benefits-specific payment/denial prose out of field-ops repairs.

## Final Gate

| lane | mean score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.275 | - | - |
| `source_grounded` | 0.600 | +0.325 | 4 |
| `skill_only` | 0.351 | +0.076 | 3 |
| `tools_only` | 0.309 | +0.034 | 3 |
| `adapter_only` | 0.245 | -0.030 | 0 |
| `adapter_tools` | 0.277 | +0.002 | 0 |
| `full` | 0.649 | +0.374 | 4 |
| `full_repaired` | 0.682 | +0.407 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.725 | 4 |
| `full_selected` | 1.000 | +0.725 | 4 |
| `full_with_adapter` | 0.589 | +0.314 | 4 |
| `full_with_adapter_repaired` | 0.666 | +0.391 | 4 |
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

The manual audit did not find a false positive in the selected V13 lane.

## What This Proves

- The extracted-rule layer is no longer benefits-only.
- A weak local base can be upgraded by a factory layer that reads user source
  constraints, extracts executable operational state, validates rows, creates
  artifacts, repairs surface defects, and selects the reliable lane.
- The user-visible win came from source extraction and verification, not LoRA.

## What This Does Not Prove

- It still uses synthetic source documents and held-out tasks.
- It does not prove arbitrary PDF/scanned-document ingestion.
- It does not prove ambiguous human-expert judgment for open-ended operations
  quality.
- LoRA remains unpromoted; `adapter_tools` did not beat `tools_only` on average.

## Next Gate

- Run one anonymized real user pack.
- Add arbitrary PDF extraction for source documents.
- Add a third extracted-rule domain or an independent semantic judge for
  architecture/field-ops quality.
