# Domain Learning Trial

Domain: `member_benefits_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.315 | - | - |
| `source_grounded` | 0.587 | +0.272 | 4 |
| `skill_only` | 0.545 | +0.230 | 4 |
| `tools_only` | 0.348 | +0.033 | 2 |
| `adapter_only` | 0.272 | -0.043 | 0 |
| `adapter_tools` | 0.386 | +0.071 | 2 |
| `full` | 0.758 | +0.443 | 4 |
| `full_repaired` | 0.785 | +0.470 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.685 | 4 |
| `full_selected` | 1.000 | +0.685 | 4 |
| `full_with_adapter` | 0.707 | +0.392 | 4 |
| `full_with_adapter_repaired` | 0.747 | +0.432 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.685 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.685 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_extracted_decision_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_extracted_decision_tool` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `benefits_holdout_001_travel_delay` | 0.310 | 0.621 | 0.567 | 0.379 | 0.241 | 0.379 | 0.724 | 0.886 | 1.000 | 1.000 | 0.700 | 0.767 | 1.000 | 1.000 |
| `benefits_holdout_002_device_repair` | 0.367 | 0.586 | 0.629 | 0.379 | 0.276 | 0.367 | 0.800 | 0.767 | 1.000 | 1.000 | 0.700 | 0.733 | 1.000 | 1.000 |
| `benefits_holdout_003_caregiver_backup` | 0.323 | 0.688 | 0.484 | 0.323 | 0.281 | 0.323 | 0.719 | 0.750 | 1.000 | 1.000 | 0.750 | 0.812 | 1.000 | 1.000 |
| `benefits_holdout_004_learning_stipend` | 0.258 | 0.452 | 0.500 | 0.312 | 0.290 | 0.474 | 0.789 | 0.737 | 1.000 | 1.000 | 0.677 | 0.677 | 1.000 | 1.000 |
