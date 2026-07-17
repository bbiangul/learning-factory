# Domain Learning Proof Matrix

## Aggregate

- Runs: `9`
- Cases: `96`
- Base mean: `0.342`
- User-selected mean: `1.000`
- User-selected delta vs base: `+0.658`
- User-selected wins vs base: `96/96`
- Production-clean runs: `9/9`
- Production-clean cases: `96/96`
- Production-clean delta vs base: `+0.658`
- Weights-promoted runs: `0/9`

## Runs

| domain | cases | base | user selected | delta | wins | production clean | weights gate | source delta | tools delta | repair/selection delta | adapter+tools delta | full+adapter delta |
|---|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| `architect_studio_v1` | 4 | 0.410 | 1.000 | +0.590 | 4/4 | True | False | +0.240 | +0.021 | +0.289 | -0.064 | +0.000 |
| `analytics_sql_v1` | 4 | 0.351 | 1.000 | +0.649 | 4/4 | True | False | +0.296 | +0.091 | +0.233 | -0.047 | -0.015 |
| `member_benefits_v4_noisy_manual` | 4 | 0.318 | 1.000 | +0.682 | 4/4 | True | False | +0.297 | +0.035 | +0.240 | +0.016 | +0.000 |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4 | 0.271 | 1.000 | +0.729 | 4/4 | True | False | +0.259 | +0.024 | +0.409 | -0.026 | +0.000 |
| `founder_comms_v2_augmented_style` | 4 | 0.485 | 1.000 | +0.515 | 4/4 | True | False | +0.220 | +0.006 | +0.209 | +0.057 | +0.022 |
| `finance_recon_v1` | 4 | 0.293 | 1.000 | +0.707 | 4/4 | True | False | +0.131 | +0.159 | +0.368 | +0.001 | +0.000 |
| `tool_call_lora_probe_v2_seed2606` | 24 | 0.347 | 1.000 | +0.653 | 24/24 | True | False | +0.337 | +0.653 | +0.066 | +0.000 | +0.000 |
| `tool_call_lora_probe_v2_seed99` | 24 | 0.299 | 1.000 | +0.701 | 24/24 | True | False | +0.701 | +0.701 | +0.000 | +0.000 | +0.000 |
| `tool_call_lora_probe_v2_seed123` | 24 | 0.368 | 1.000 | +0.632 | 24/24 | True | False | +0.334 | +0.632 | +0.066 | +0.000 | +0.000 |

## Selection Sources

- `architect_studio_v1`: user selected from {"full_constrained_repaired": 4}
- `analytics_sql_v1`: user selected from {"full_sql_tool": 3, "full_with_adapter_sql_tool": 1}
- `member_benefits_v4_noisy_manual`: user selected from {"full_extracted_decision_tool": 4}
- `field_ops_v5_adversarial_scanned_pdf_sources`: user selected from {"full_extracted_decision_tool": 4}
- `founder_comms_v2_augmented_style`: user selected from {"full_constrained_repaired": 2, "full_with_adapter_constrained_repaired": 2}
- `finance_recon_v1`: user selected from {"full_decision_tool": 4}
- `tool_call_lora_probe_v2_seed2606`: user selected from {"source_tool_induced_guard": 24}
- `tool_call_lora_probe_v2_seed99`: user selected from {"source_tool_induced_guard": 24}
- `tool_call_lora_probe_v2_seed123`: user selected from {"source_tool_induced_guard": 24}
