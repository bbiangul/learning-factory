# Domain Learning Proof Matrix

## Aggregate

- Runs: `5`
- Cases: `20`
- Base mean: `0.358`
- User-selected mean: `0.952`
- User-selected delta vs base: `+0.595`
- User-selected wins vs base: `20/20`
- Production-clean runs: `3/5`
- Production-clean cases: `12/20`
- Production-clean delta vs base: `+0.642`
- Weights-promoted runs: `0/5`

## Runs

| domain | cases | base | user selected | delta | wins | production clean | weights gate | source delta | tools delta | repair/selection delta | adapter+tools delta | full+adapter delta |
|---|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| `architect_studio_v1` | 4 | 0.406 | 0.786 | +0.380 | 4/4 | False | False | +0.243 | +0.020 | +0.057 | -0.067 | -0.013 |
| `analytics_sql_v1` | 4 | 0.309 | 0.976 | +0.667 | 4/4 | False | False | n/a | +0.099 | +0.262 | -0.025 | -0.036 |
| `member_benefits_v4_noisy_manual` | 4 | 0.318 | 1.000 | +0.682 | 4/4 | True | False | +0.297 | +0.035 | +0.240 | +0.016 | +0.000 |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4 | 0.271 | 1.000 | +0.729 | 4/4 | True | False | +0.259 | +0.024 | +0.409 | -0.026 | +0.000 |
| `founder_comms_v2_augmented_style` | 4 | 0.485 | 1.000 | +0.515 | 4/4 | True | False | +0.220 | +0.006 | +0.209 | +0.057 | +0.022 |

## Selection Sources

- `architect_studio_v1`: user selected from {"full": 2, "full_repaired": 2}
- `analytics_sql_v1`: user selected from {"full_sql_tool": 4}
- `member_benefits_v4_noisy_manual`: user selected from {"full_extracted_decision_tool": 4}
- `field_ops_v5_adversarial_scanned_pdf_sources`: user selected from {"full_extracted_decision_tool": 4}
- `founder_comms_v2_augmented_style`: user selected from {"full_selected": 2, "full_with_adapter_selected": 2}
