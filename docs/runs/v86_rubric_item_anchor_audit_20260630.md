# Rubric Item Anchor Audit

- Status: `rubric_item_anchors_verified`
- Passed: `True`
- Goal complete: `False`
- Non-tool cases: `24`
- Rubric items: `167`
- Anchored rubric items: `167`
- Unanchored rubric items: `0`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `rubric_anchor_non_tool_breadth` | `True` | `{"families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "min_non_tool_cases": 24, "min_non_tool_families": 6, "non_tool_cases": 24}` |  |
| `selected_outputs_clean_for_anchor_audit` | `True` | `{"failures": [], "non_tool_cases": 24, "selected_passed": 24}` |  |
| `rubric_anchor_depth_present` | `True` | `{"cases_without_rubric": [], "min_rubric_items": 120, "rubric_items": 167}` |  |
| `all_rubric_items_have_item_specific_anchor` | `True` | `{"anchored_rubric_items": 167, "rubric_items": 167, "unanchored_cases": []}` | This checks machine-readable anchors for rubric promises; it still does not judge qualitative usefulness. |
| `required_anchor_kinds_present` | `True` | `{"anchor_counts": {"artifact_type": 28, "decision_execution": 26, "safety_forbidden": 4, "schema_or_check_terms": 92, "source_label": 20, "spreadsheet_execution": 8, "sql_execution": 4, "structure_sections": 24, "structure_table": 12}, "missing_required_kind_counts": {}, "required_anchor_counts":...` |  |

## Anchor Counts

| anchor kind | count |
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

- `architect_studio_v1`: `32/32` rubric items anchored
- `analytics_sql_v1`: `27/27` rubric items anchored
- `member_benefits_v4_noisy_manual`: `24/24` rubric items anchored
- `field_ops_v5_adversarial_scanned_pdf_sources`: `29/29` rubric items anchored
- `founder_comms_v2_augmented_style`: `32/32` rubric items anchored
- `finance_recon_v1`: `23/23` rubric items anchored

## Caveat

This audit verifies item-specific machine anchors for rubric items. It is stricter than category traceability, but qualitative quality still requires blind human/domain review.
