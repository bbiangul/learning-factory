# Artifact Rubric Evidence Audit

- Status: `artifact_rubric_evidence_verified`
- Passed: `True`
- Goal complete: `False`
- Non-tool cases: `24`
- Artifact-readable cases: `24`
- Rubric items: `167`
- Artifact-evidenced rubric items: `167`
- Unevidenced rubric items: `0`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `artifact_evidence_non_tool_breadth` | `True` | `{"families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "min_non_tool_cases": 24, "min_non_tool_families": 6, "non_tool_cases": 24}` |  |
| `selected_outputs_clean_for_artifact_evidence` | `True` | `{"failures": [], "non_tool_cases": 24, "selected_passed": 24}` |  |
| `selected_artifacts_exist_and_are_readable` | `True` | `{"artifact_readable_cases": 24, "non_tool_cases": 24, "unreadable_cases": []}` |  |
| `rubric_artifact_evidence_depth_present` | `True` | `{"cases_without_rubric": [], "min_rubric_items": 120, "rubric_items": 167}` |  |
| `all_rubric_items_have_visible_artifact_evidence` | `True` | `{"artifact_evidenced_rubric_items": 167, "rubric_items": 167, "unevidenced_cases": []}` | This checks visible artifact evidence; it does not replace human review of artifact usefulness. |
| `required_artifact_evidence_kinds_present` | `True` | `{"evidence_counts": {"artifact_type": 28, "decision_execution": 26, "safety_forbidden": 4, "schema_or_check_terms": 92, "source_label": 20, "spreadsheet_execution": 8, "sql_execution": 4, "structure_sections": 24, "structure_table": 12}, "missing_evidence_kinds": []}` |  |

## Evidence Counts

| evidence kind | count |
|---|---:|
| `artifact_type` | `28` |
| `decision_execution` | `26` |
| `safety_forbidden` | `4` |
| `schema_or_check_terms` | `92` |
| `source_label` | `20` |
| `spreadsheet_execution` | `8` |
| `sql_execution` | `4` |
| `structure_sections` | `24` |
| `structure_table` | `12` |

## Runs

- `architect_studio_v1`: `32/32` rubric items artifact-evidenced
- `analytics_sql_v1`: `27/27` rubric items artifact-evidenced
- `member_benefits_v4_noisy_manual`: `24/24` rubric items artifact-evidenced
- `field_ops_v5_adversarial_scanned_pdf_sources`: `29/29` rubric items artifact-evidenced
- `founder_comms_v2_augmented_style`: `32/32` rubric items artifact-evidenced
- `finance_recon_v1`: `23/23` rubric items artifact-evidenced

## Caveat

This audit verifies selected artifact files are readable and visibly carry rubric evidence. It strengthens false-positive resistance, but blind human/domain review is still needed for usefulness.
