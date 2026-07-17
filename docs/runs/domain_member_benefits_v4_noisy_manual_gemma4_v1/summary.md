# Domain Learning Trial

Domain: `member_benefits_v4_noisy_manual`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.318 | - | - |
| `source_grounded` | 0.615 | +0.297 | 4 |
| `skill_only` | 0.545 | +0.227 | 4 |
| `tools_only` | 0.353 | +0.035 | 1 |
| `adapter_only` | 0.282 | -0.036 | 0 |
| `adapter_tools` | 0.369 | +0.051 | 3 |
| `full` | 0.760 | +0.442 | 4 |
| `full_repaired` | 0.731 | +0.413 | 4 |
| `full_with_adapter` | 0.718 | +0.400 | 4 |
| `full_with_adapter_repaired` | 0.755 | +0.437 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.682 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.682 | 4 |
| `full_selected` | 1.000 | +0.682 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.682 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_with_adapter` | `full_with_adapter_repaired` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | `full_selected` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `benefits_holdout_001_travel_delay` | 0.310 | 0.600 | 0.567 | 0.367 | 0.241 | 0.367 | 0.700 | 0.667 | 0.724 | 0.733 | 1.000 | 1.000 | 1.000 | 1.000 |
| `benefits_holdout_002_device_repair` | 0.367 | 0.686 | 0.629 | 0.379 | 0.276 | 0.367 | 0.886 | 0.771 | 0.700 | 0.800 | 1.000 | 1.000 | 1.000 | 1.000 |
| `benefits_holdout_003_caregiver_backup` | 0.312 | 0.613 | 0.469 | 0.355 | 0.355 | 0.387 | 0.742 | 0.774 | 0.710 | 0.750 | 1.000 | 1.000 | 1.000 | 1.000 |
| `benefits_holdout_004_learning_stipend` | 0.281 | 0.562 | 0.516 | 0.312 | 0.258 | 0.355 | 0.711 | 0.711 | 0.737 | 0.737 | 1.000 | 1.000 | 1.000 | 1.000 |
