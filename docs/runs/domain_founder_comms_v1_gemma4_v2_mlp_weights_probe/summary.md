# Domain Learning Trial

Domain: `founder_comms_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.488 | - | - |
| `source_grounded` | 0.787 | +0.299 | 4 |
| `skill_only` | 0.730 | +0.242 | 4 |
| `tools_only` | 0.471 | -0.017 | 2 |
| `adapter_only` | 0.365 | -0.123 | 0 |
| `adapter_tools` | 0.473 | -0.015 | 1 |
| `full` | 0.841 | +0.353 | 4 |
| `full_repaired` | 0.873 | +0.385 | 4 |
| `full_selected` | 0.873 | +0.385 | 4 |
| `full_with_adapter` | 0.754 | +0.266 | 4 |
| `full_with_adapter_repaired` | 0.826 | +0.338 | 4 |
| `full_with_adapter_selected` | 0.826 | +0.338 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `founder_holdout_001_churn_spike` | 0.485 | 0.781 | 0.719 | 0.562 | 0.250 | 0.500 | 0.812 | 0.844 | 0.844 | 0.781 | 0.781 | 0.781 |
| `founder_holdout_002_pricing_pilot` | 0.516 | 0.844 | 0.806 | 0.438 | 0.323 | 0.344 | 0.839 | 0.903 | 0.903 | 0.839 | 0.871 | 0.871 |
| `founder_holdout_003_mobile_reliability` | 0.452 | 0.742 | 0.677 | 0.323 | 0.387 | 0.484 | 0.774 | 0.806 | 0.806 | 0.742 | 0.806 | 0.806 |
| `founder_holdout_004_hiring_tradeoff` | 0.500 | 0.781 | 0.719 | 0.562 | 0.500 | 0.562 | 0.938 | 0.938 | 0.938 | 0.656 | 0.844 | 0.844 |
