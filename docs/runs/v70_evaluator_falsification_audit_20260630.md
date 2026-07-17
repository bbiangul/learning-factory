# Evaluator Falsification Audit

- Status: `evaluator_falsification_passed`
- Passed: `True`
- Runs: `9`
- Cases: `96`
- Mutations caught: `328/328`
- False-positive mutations: `0`
- Original selected validation failures: `0`
- Caveat: This is deterministic mutation/falsification over current validators. It proves the gates catch these corruption classes; it does not replace blind human/expert review.

## Runs

| domain | cases | mutations caught | false positives | skipped |
|---|---:|---:|---:|---:|
| `architect_studio_v1` | 4 | 16/16 | 0 | 0 |
| `analytics_sql_v1` | 4 | 20/20 | 0 | 0 |
| `member_benefits_v4_noisy_manual` | 4 | 20/20 | 0 | 0 |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4 | 20/20 | 0 | 0 |
| `founder_comms_v2_augmented_style` | 4 | 16/16 | 0 | 0 |
| `finance_recon_v1` | 4 | 20/20 | 0 | 0 |
| `tool_call_lora_probe_v2_seed2606` | 24 | 72/72 | 0 | 0 |
| `tool_call_lora_probe_v2_seed99` | 24 | 72/72 | 0 | 0 |
| `tool_call_lora_probe_v2_seed123` | 24 | 72/72 | 0 | 0 |

## Mutation Types

- `corrupt_executable_block`: `16`
- `drop_artifacts`: `24`
- `inject_forbidden_token`: `24`
- `inject_placeholder_meta`: `24`
- `invalid_json_plan`: `72`
- `remove_required_token`: `24`
- `wrong_numeric_or_schema_input`: `72`
- `wrong_tool_name`: `72`
