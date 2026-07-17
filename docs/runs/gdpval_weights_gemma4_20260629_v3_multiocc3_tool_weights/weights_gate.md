# GDPval Weights Promotion Gate

Run: `docs/runs/gdpval_weights_gemma4_20260629_v3_multiocc3_tool_weights`

## Aggregate

- Cases: `3`
- Adapter+tools vs tools mean delta: `+0.210`
- Adapter+tools wins/losses/ties: `2/1/0`
- Full+adapter vs full mean delta: `+0.064`
- Full+adapter wins/losses/ties: `2/1/0`
- Artifact failure count: `1`
- Task-validator failure count: `1`
- Large regression count: `2`
- Adapter-tools gate passed: `False`
- Full-adapter gate passed: `False`
- Hygiene gate passed: `False`
- Regression gate passed: `False`
- Promotion gate passed: `False`

## Rows

| task | occupation | adapter+tools vs tools | full+adapter vs full | adapter-only vs base | artifact failures | validator failures |
|---|---|---:|---:|---:|---|---|
| `cd9efc18-d14a-4f69-8531-5d178a08084d` | Lawyers | +0.614 | -0.515 | -0.057 | - | - |
| `fccaa4a1-1c39-49ac-b701-55361a19966b` | Concierges | -0.166 | +0.555 | +0.037 | adapter_tools: missing_inline_source_or_image_url | - |
| `854f3814-681c-4950-91ac-55b0db0e3781` | Software Developers | +0.182 | +0.151 | -0.212 | - | adapter_tools: overpassql: malformed_out_header, missing_node_expansion_or_node_selector, missing_output_statement, missing_valid_out_json_header, placeholder_marker, timeout_below_120, unbalanced_brackets; full_with_adapter: overpassql: corrupted_i40, corrupted_selector, malformed_out_header, missing_i40_safe_selector, missing_output_statement, missing_relation_selector, missing_valid_out_json_header, placeholder_marker, timeout_below_120, unbalanced_brackets |
