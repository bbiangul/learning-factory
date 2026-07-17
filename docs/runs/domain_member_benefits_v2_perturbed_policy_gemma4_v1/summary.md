# Domain Learning Trial

Domain: `member_benefits_v2_perturbed_policy`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.346 | - | - |
| `source_grounded` | 0.624 | +0.278 | 4 |
| `skill_only` | 0.591 | +0.245 | 4 |
| `tools_only` | 0.396 | +0.050 | 2 |
| `adapter_only` | 0.352 | +0.006 | 0 |
| `adapter_tools` | 0.410 | +0.064 | 2 |
| `full` | 0.750 | +0.404 | 4 |
| `full_repaired` | 0.813 | +0.467 | 4 |
| `full_extracted_decision_tool` | 1.000 | +0.654 | 4 |
| `full_selected` | 1.000 | +0.654 | 4 |
| `full_with_adapter` | 0.723 | +0.377 | 4 |
| `full_with_adapter_repaired` | 0.839 | +0.493 | 4 |
| `full_with_adapter_extracted_decision_tool` | 1.000 | +0.654 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.654 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_extracted_decision_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_extracted_decision_tool` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `benefits_holdout_001_travel_delay` | 0.310 | 0.448 | 0.621 | 0.448 | 0.333 | 0.414 | 0.690 | 0.889 | 1.000 | 1.000 | 0.759 | 0.943 | 1.000 | 1.000 |
| `benefits_holdout_002_device_repair` | 0.367 | 0.724 | 0.600 | 0.310 | 0.345 | 0.414 | 0.857 | 0.700 | 1.000 | 1.000 | 0.767 | 0.829 | 1.000 | 1.000 |
| `benefits_holdout_003_caregiver_backup` | 0.290 | 0.677 | 0.562 | 0.375 | 0.312 | 0.375 | 0.742 | 0.742 | 1.000 | 1.000 | 0.656 | 0.710 | 1.000 | 1.000 |
| `benefits_holdout_004_learning_stipend` | 0.419 | 0.645 | 0.581 | 0.452 | 0.419 | 0.438 | 0.710 | 0.921 | 1.000 | 1.000 | 0.710 | 0.872 | 1.000 | 1.000 |
