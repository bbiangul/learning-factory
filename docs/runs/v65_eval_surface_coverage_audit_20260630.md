# Eval Surface Coverage Audit

- Status: `eval_surface_coverage_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: This audit verifies machine-validator coverage over the formal matrix. It strengthens false-positive/false-negative discipline but does not replace external human/domain review.

## Summary

- Runs: `8`
- Cases: `92`
- Selected passed: `92`
- Min selected checks: `11`
- Mean selected checks: `16.554`
- Rubric cases: `20`
- Rubric surface complete: `20`
- Executable cases: `84`
- Base substantive failures: `92`

## Category Counts

- `artifact`: `20`
- `decision_execution`: `8`
- `safety_forbidden`: `20`
- `source_fact`: `20`
- `sql_execution`: `4`
- `structure`: `20`
- `tool_contract_execution`: `72`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `coverage_audit_matches_matrix` | `True` | `{"base_substantive_failures": 92, "cases": 92, "category_counts": {"artifact": 20, "decision_execution": 8, "safety_forbidden": 20, "source_fact": 20, "sql_execution": 4, "structure": 20, "tool_contract_execution": 72}, "executable_cases": 84, "matrix_cases": 92, "matrix_runs": 8, "mean_selected_checks": 16.554, "mi...` |  |
| `selected_outputs_pass_full_validator_surface` | `True` | `{"cases": 92, "failures": [], "selected_passed": 92}` |  |
| `validator_depth_is_not_shallow` | `True` | `{"mean_selected_checks": 16.554, "min_selected_checks": 11, "shallow_cases": []}` |  |
| `rubric_tasks_cover_artifact_structure_source_and_safety` | `True` | `{"failures": [], "rubric_cases": 20, "rubric_surface_complete": 20}` | This checks validator surface categories against task schemas; it does not replace blind human quality review. |
| `executable_surfaces_present_for_tool_sql_and_decision_cases` | `True` | `{"decision_execution": 8, "executable_cases": 84, "sql_execution": 4, "tool_contract_execution": 72}` |  |
| `base_failures_are_substantive_not_artifact_only` | `True` | `{"base_substantive_failures": 92, "cases": 92, "non_substantive": []}` |  |

## Runs

| domain | cases | min checks | rubric cases | executable cases | categories |
|---|---:|---:|---:|---:|---|
| `architect_studio_v1` | 4 | 24 | 4 | 0 | `{"artifact": 4, "safety_forbidden": 4, "source_fact": 4, "structure": 4}` |
| `analytics_sql_v1` | 4 | 27 | 4 | 4 | `{"artifact": 4, "safety_forbidden": 4, "source_fact": 4, "sql_execution": 4, "structure": 4}` |
| `member_benefits_v4_noisy_manual` | 4 | 35 | 4 | 4 | `{"artifact": 4, "decision_execution": 4, "safety_forbidden": 4, "source_fact": 4, "structure": 4}` |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4 | 41 | 4 | 4 | `{"artifact": 4, "decision_execution": 4, "safety_forbidden": 4, "source_fact": 4, "structure": 4}` |
| `founder_comms_v2_augmented_style` | 4 | 34 | 4 | 0 | `{"artifact": 4, "safety_forbidden": 4, "source_fact": 4, "structure": 4}` |
| `tool_call_lora_probe_v2_seed2606` | 24 | 11 | 0 | 24 | `{"tool_contract_execution": 24}` |
| `tool_call_lora_probe_v2_seed99` | 24 | 11 | 0 | 24 | `{"tool_contract_execution": 24}` |
| `tool_call_lora_probe_v2_seed123` | 24 | 11 | 0 | 24 | `{"tool_contract_execution": 24}` |
