# Domain Learning Trial

Domain: `field_ops_v5_adversarial_scanned_pdf_sources`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.271 | - | - |
| `source_grounded` | 0.530 | +0.259 | 4 |
| `skill_only` | 0.324 | +0.053 | 3 |
| `tools_only` | 0.295 | +0.024 | 0 |
| `adapter_only` | 0.258 | -0.013 | 0 |
| `adapter_tools` | 0.269 | -0.002 | 1 |
| `full` | 0.591 | +0.320 | 4 |
| `full_repaired` | 0.617 | +0.346 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.729 | 4 |
| `full_selected` | 1.000 | +0.729 | 4 |
| `full_with_adapter` | 0.564 | +0.293 | 4 |
| `full_with_adapter_repaired` | 0.590 | +0.319 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.729 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.729 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_extracted_decision_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_extracted_decision_tool` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ops_holdout_001_cafe_launch` | 0.308 | 0.487 | 0.250 | 0.333 | 0.308 | 0.308 | 0.538 | 0.538 | 1.000 | 1.000 | 0.513 | 0.538 | 1.000 | 1.000 |
| `ops_holdout_002_returns_recovery` | 0.243 | 0.676 | 0.378 | 0.289 | 0.243 | 0.297 | 0.703 | 0.676 | 1.000 | 1.000 | 0.676 | 0.649 | 1.000 | 1.000 |
| `ops_holdout_003_pick_pack_surge` | 0.289 | 0.500 | 0.342 | 0.289 | 0.263 | 0.256 | 0.553 | 0.605 | 1.000 | 1.000 | 0.526 | 0.579 | 1.000 | 1.000 |
| `ops_holdout_004_housekeeping_turnover` | 0.243 | 0.459 | 0.324 | 0.270 | 0.216 | 0.216 | 0.568 | 0.649 | 1.000 | 1.000 | 0.541 | 0.595 | 1.000 | 1.000 |
