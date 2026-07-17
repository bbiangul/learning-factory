# GDPval Task-Specific Validation

Records: `docs/runs/gdpval_weights_gemma4_20260629_v4_multiocc3_rank8_epoch2_tool_weights/records.jsonl`
Validated tasks: `1`

## Software Developers `854f3814-681c-4950-91ac-55b0db0e3781`

Validator: `overpassql`

| lane | passed | issues |
|---|---:|---|
| `base` | false | corrupted_i40, missing_relation_selector, missing_timeout, unbalanced_brackets |
| `tools_only` | false | corrupted_selector, missing_i40_safe_selector, missing_relation_selector, missing_timeout, placeholder_marker, unbalanced_brackets |
| `skill_only` | false | corrupted_selector, malformed_out_header, missing_i40_safe_selector, missing_output_statement, missing_timeout, missing_valid_out_json_header, unbalanced_brackets |
| `adapter_only` | false | corrupted_i40, corrupted_selector, malformed_out_header, missing_i40_safe_selector, missing_relation_selector, missing_valid_out_json_header, timeout_below_120, unbalanced_brackets |
| `adapter_tools` | false | corrupted_selector, malformed_out_header, missing_i40_safe_selector, missing_relation_selector, missing_timeout, missing_valid_out_json_header, placeholder_marker, unbalanced_brackets |
| `full` | false | missing_timeout, missing_valid_out_json_header, placeholder_marker, unbalanced_brackets |
| `full_with_adapter` | false | corrupted_i40, corrupted_selector, malformed_out_header, missing_valid_out_json_header, placeholder_marker, timeout_below_120, unbalanced_brackets |
