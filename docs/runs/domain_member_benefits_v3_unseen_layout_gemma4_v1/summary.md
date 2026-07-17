# Domain Learning Trial

Domain: `member_benefits_v3_unseen_layout`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.312 | - | - |
| `source_grounded` | 0.648 | +0.336 | 4 |
| `skill_only` | 0.510 | +0.198 | 4 |
| `tools_only` | 0.356 | +0.044 | 2 |
| `adapter_only` | 0.278 | -0.034 | 0 |
| `adapter_tools` | 0.356 | +0.044 | 2 |
| `full` | 0.786 | +0.474 | 4 |
| `full_repaired` | 0.777 | +0.465 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.688 | 4 |
| `full_selected` | 1.000 | +0.688 | 4 |
| `full_with_adapter` | 0.746 | +0.434 | 4 |
| `full_with_adapter_repaired` | 0.701 | +0.389 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.688 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.688 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_extracted_decision_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_extracted_decision_tool` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `benefits_holdout_001_travel_delay` | 0.310 | 0.743 | 0.567 | 0.379 | 0.241 | 0.379 | 0.800 | 0.886 | 1.000 | 1.000 | 0.733 | 0.767 | 1.000 | 1.000 |
| `benefits_holdout_002_device_repair` | 0.367 | 0.483 | 0.629 | 0.379 | 0.276 | 0.367 | 0.771 | 0.733 | 1.000 | 1.000 | 0.800 | 0.700 | 1.000 | 1.000 |
| `benefits_holdout_003_caregiver_backup` | 0.312 | 0.656 | 0.500 | 0.323 | 0.312 | 0.387 | 0.838 | 0.844 | 1.000 | 1.000 | 0.742 | 0.625 | 1.000 | 1.000 |
| `benefits_holdout_004_learning_stipend` | 0.258 | 0.711 | 0.344 | 0.344 | 0.281 | 0.290 | 0.737 | 0.645 | 1.000 | 1.000 | 0.711 | 0.711 | 1.000 | 1.000 |
