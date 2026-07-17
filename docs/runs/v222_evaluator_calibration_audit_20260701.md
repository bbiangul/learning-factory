# Evaluator Calibration Audit

- Status: `evaluator_calibration_passed`
- Passed: `True`
- Runs: `9`
- Cases: `96`
- Positive controls passed: `288/288`
- Negative controls rejected: `328/328`
- Original selected validation failures: `0`
- Caveat: This calibrates the current deterministic validators with conservative positive controls and harmful negative controls. It reduces false-negative and false-positive risk but does not replace blind human/domain review.

## Control Types

- Positive: `harmless_review_footer`, `normalized_blank_lines`, `numeric_float_equivalent`, `pretty_json_plan`, `reordered_json_plan`, `trailing_whitespace`
- Negative: `corrupt_executable_block`, `drop_artifacts`, `inject_forbidden_token`, `inject_placeholder_meta`, `invalid_json_plan`, `remove_required_token`, `wrong_numeric_or_schema_input`, `wrong_tool_name`

## Checks

| check | passed |
|---|---:|
| `calibration_matches_matrix` | `True` |
| `original_selected_outputs_pass` | `True` |
| `positive_controls_do_not_false_negative` | `True` |
| `negative_controls_do_not_false_positive` | `True` |
| `positive_and_negative_controls_cover_all_cases` | `True` |

## Runs

| domain | cases | positive passed | negative rejected |
|---|---:|---:|---:|
| `architect_studio_v1` | 4 | 12/12 | 16/16 |
| `analytics_sql_v1` | 4 | 12/12 | 20/20 |
| `member_benefits_v4_noisy_manual` | 4 | 12/12 | 20/20 |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4 | 12/12 | 20/20 |
| `founder_comms_v2_augmented_style` | 4 | 12/12 | 16/16 |
| `finance_recon_v1` | 4 | 12/12 | 20/20 |
| `tool_call_lora_probe_v2_seed2606` | 24 | 72/72 | 72/72 |
| `tool_call_lora_probe_v2_seed99` | 24 | 72/72 | 72/72 |
| `tool_call_lora_probe_v2_seed123` | 24 | 72/72 | 72/72 |
