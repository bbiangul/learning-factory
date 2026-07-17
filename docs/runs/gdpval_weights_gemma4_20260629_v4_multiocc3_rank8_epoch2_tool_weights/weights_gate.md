# GDPval Weights Promotion Gate

Run: `docs/runs/gdpval_weights_gemma4_20260629_v4_multiocc3_rank8_epoch2_tool_weights`

## Aggregate

- Cases: `3`
- Adapter+tools vs tools mean delta: `+0.339`
- Adapter+tools wins/losses/ties: `2/1/0`
- Full+adapter vs full mean delta: `-0.037`
- Full+adapter wins/losses/ties: `0/1/2`
- Artifact failure count: `2`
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
| `cd9efc18-d14a-4f69-8531-5d178a08084d` | Lawyers | +0.607 | -0.079 | -0.050 | - | - |
| `fccaa4a1-1c39-49ac-b701-55361a19966b` | Concierges | +0.592 | +0.000 | -0.056 | adapter_tools: missing_inline_source_or_image_url; full_with_adapter: missing_inline_source_or_image_url | - |
| `854f3814-681c-4950-91ac-55b0db0e3781` | Software Developers | -0.182 | -0.031 | +0.091 | full_with_adapter: meta_or_refusal_language | adapter_tools: overpassql: corrupted_selector, malformed_out_header, missing_i40_safe_selector, missing_relation_selector, missing_timeout, missing_valid_out_json_header, placeholder_marker, unbalanced_brackets; full_with_adapter: overpassql: corrupted_i40, corrupted_selector, malformed_out_header, missing_valid_out_json_header, placeholder_marker, timeout_below_120, unbalanced_brackets |
