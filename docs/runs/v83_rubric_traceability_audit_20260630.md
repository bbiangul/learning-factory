# Rubric Traceability Audit

- Status: `rubric_traceability_verified`
- Passed: `True`
- Goal complete: `False`
- Non-tool cases: `24`
- Rubric items: `167`
- Traceable rubric items: `167`
- Untraced rubric items: `0`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `rubric_traceability_non_tool_breadth` | `True` | `{"families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "min_non_tool_cases": 24, "min_non_tool_families": 6, "non_tool_cases": 24}` |  |
| `selected_outputs_clean_for_traceability` | `True` | `{"failures": [], "non_tool_cases": 24, "selected_passed": 24}` |  |
| `rubric_item_depth_present` | `True` | `{"cases_without_rubric": [], "min_rubric_items": 120, "rubric_items": 167}` |  |
| `all_rubric_items_have_validator_or_schema_trace` | `True` | `{"rubric_items": 167, "traceable_rubric_items": 167, "untraced_cases": []}` | This is rubric-to-machine-hook traceability; it is not a substitute for blind human quality judgment. |
| `required_trace_categories_fully_evidenced` | `True` | `{"category_evidenced_counts": {"artifact": 24, "decision_execution": 26, "safety_forbidden": 5, "source_fact": 117, "spreadsheet_execution": 4, "sql_execution": 4, "structure": 36}, "category_expected_counts": {"artifact": 24, "decision_execution": 26, "safety_forbidden": 5, "source_fact": 117, "...` |  |

## Category Counts

| category | expected | evidenced |
|---|---:|---:|
| `artifact` | `24` | `24` |
| `decision_execution` | `26` | `26` |
| `safety_forbidden` | `5` | `5` |
| `source_fact` | `117` | `117` |
| `spreadsheet_execution` | `4` | `4` |
| `sql_execution` | `4` | `4` |
| `structure` | `36` | `36` |

## Runs

- `architect_studio_v1`: `32/32` rubric items traced
- `analytics_sql_v1`: `27/27` rubric items traced
- `member_benefits_v4_noisy_manual`: `24/24` rubric items traced
- `field_ops_v5_adversarial_scanned_pdf_sources`: `29/29` rubric items traced
- `founder_comms_v2_augmented_style`: `32/32` rubric items traced
- `finance_recon_v1`: `23/23` rubric items traced

## Caveat

This audit traces each non-tool held-out rubric item to validator categories and task-schema hooks. It reduces false-positive risk from uncovered rubric promises, but qualitative quality still needs blind human/domain review.
