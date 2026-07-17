# Domain Learning Trial

Domain: `founder_comms_v2_augmented_style`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.475 | - | - |
| `source_grounded` | 0.764 | +0.289 | 4 |
| `skill_only` | 0.715 | +0.240 | 4 |
| `tools_only` | 0.535 | +0.060 | 3 |
| `adapter_only` | 0.486 | +0.011 | 1 |
| `adapter_tools` | 0.507 | +0.032 | 2 |
| `full` | 0.833 | +0.358 | 4 |
| `full_repaired` | 0.905 | +0.430 | 4 |
| `full_selected` | 0.905 | +0.430 | 4 |
| `full_with_adapter` | 0.786 | +0.311 | 4 |
| `full_with_adapter_repaired` | 0.881 | +0.406 | 4 |
| `full_with_adapter_selected` | 0.881 | +0.406 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `founder_holdout_001_churn_spike` | 0.469 | 0.844 | 0.656 | 0.531 | 0.531 | 0.562 | 0.812 | 0.875 | 0.875 | 0.844 | 0.844 | 0.844 |
| `founder_holdout_002_pricing_pilot` | 0.452 | 0.719 | 0.774 | 0.516 | 0.452 | 0.452 | 0.935 | 0.935 | 0.935 | 0.839 | 0.935 | 0.935 |
| `founder_holdout_003_mobile_reliability` | 0.387 | 0.742 | 0.710 | 0.516 | 0.387 | 0.438 | 0.774 | 0.871 | 0.871 | 0.710 | 0.806 | 0.806 |
| `founder_holdout_004_hiring_tradeoff` | 0.594 | 0.750 | 0.719 | 0.576 | 0.576 | 0.576 | 0.812 | 0.938 | 0.938 | 0.750 | 0.938 | 0.938 |
