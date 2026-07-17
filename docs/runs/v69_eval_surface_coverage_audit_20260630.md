# Eval Surface Coverage Audit

- Status: `eval_surface_coverage_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: This audit verifies machine-validator coverage over the formal matrix. It strengthens false-positive/false-negative discipline but does not replace external human/domain review.

## Summary

- Runs: `9`
- Cases: `96`
- Selected passed: `96`
- Min selected checks: `11`
- Mean selected checks: `17.667`
- Rubric cases: `24`
- Rubric surface complete: `24`
- Executable cases: `88`
- Base substantive failures: `96`

## Category Counts

- `artifact`: `24`
- `decision_execution`: `12`
- `safety_forbidden`: `24`
- `source_fact`: `24`
- `spreadsheet_execution`: `4`
- `sql_execution`: `4`
- `structure`: `24`
- `tool_contract_execution`: `72`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `coverage_audit_matches_matrix` | `True` | `{"base_substantive_failures": 96, "cases": 96, "category_counts": {"artifact": 24, "decision_execution": 12, "safety_forbidden": 24, "source_fact": 24, "spreadsheet_execution": 4, "sql_execution": 4, "structure": 24, "tool_contract_execution": 72}, "executable_cases": 88, "matrix_cases": 96, "matrix_runs": 9, "mean_...` |  |
| `selected_outputs_pass_full_validator_surface` | `True` | `{"cases": 96, "failures": [], "selected_passed": 96}` |  |
| `validator_depth_is_not_shallow` | `True` | `{"mean_selected_checks": 17.667, "min_selected_checks": 11, "shallow_cases": []}` |  |
| `rubric_tasks_cover_artifact_structure_source_and_safety` | `True` | `{"failures": [], "rubric_cases": 24, "rubric_surface_complete": 24}` | This checks validator surface categories against task schemas; it does not replace blind human quality review. |
| `executable_surfaces_present_for_tool_sql_and_decision_cases` | `True` | `{"decision_execution": 12, "executable_cases": 88, "sql_execution": 4, "tool_contract_execution": 72}` |  |
| `base_failures_are_substantive_not_artifact_only` | `True` | `{"base_substantive_failures": 96, "cases": 96, "non_substantive": []}` |  |

## Runs

| domain | cases | min checks | rubric cases | executable cases | categories |
|---|---:|---:|---:|---:|---|
| `architect_studio_v1` | 4 | 24 | 4 | 0 | `{"artifact": 4, "safety_forbidden": 4, "source_fact": 4, "structure": 4}` |
| `analytics_sql_v1` | 4 | 27 | 4 | 4 | `{"artifact": 4, "safety_forbidden": 4, "source_fact": 4, "sql_execution": 4, "structure": 4}` |
| `member_benefits_v4_noisy_manual` | 4 | 35 | 4 | 4 | `{"artifact": 4, "decision_execution": 4, "safety_forbidden": 4, "source_fact": 4, "structure": 4}` |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4 | 41 | 4 | 4 | `{"artifact": 4, "decision_execution": 4, "safety_forbidden": 4, "source_fact": 4, "structure": 4}` |
| `founder_comms_v2_augmented_style` | 4 | 34 | 4 | 0 | `{"artifact": 4, "safety_forbidden": 4, "source_fact": 4, "structure": 4}` |
| `finance_recon_v1` | 4 | 43 | 4 | 4 | `{"artifact": 4, "decision_execution": 4, "safety_forbidden": 4, "source_fact": 4, "spreadsheet_execution": 4, "structure": 4}` |
| `tool_call_lora_probe_v2_seed2606` | 24 | 11 | 0 | 24 | `{"tool_contract_execution": 24}` |
| `tool_call_lora_probe_v2_seed99` | 24 | 11 | 0 | 24 | `{"tool_contract_execution": 24}` |
| `tool_call_lora_probe_v2_seed123` | 24 | 11 | 0 | 24 | `{"tool_contract_execution": 24}` |
