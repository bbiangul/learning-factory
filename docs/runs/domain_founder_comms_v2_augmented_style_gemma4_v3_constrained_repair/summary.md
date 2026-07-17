# Domain Learning Trial

Domain: `founder_comms_v2_augmented_style`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.485 | - | - |
| `source_grounded` | 0.705 | +0.220 | 4 |
| `skill_only` | 0.662 | +0.177 | 4 |
| `tools_only` | 0.491 | +0.006 | 1 |
| `adapter_only` | 0.485 | +0.000 | 1 |
| `adapter_tools` | 0.548 | +0.063 | 3 |
| `full` | 0.791 | +0.306 | 4 |
| `full_repaired` | 0.792 | +0.307 | 4 |
| `full_constrained_repaired` | 0.971 | +0.486 | 4 |
| `full_selected` | 0.971 | +0.486 | 4 |
| `full_with_adapter` | 0.729 | +0.244 | 4 |
| `full_with_adapter_repaired` | 0.833 | +0.348 | 4 |
| `full_with_adapter_constrained_repaired` | 0.993 | +0.508 | 4 |
| `full_with_adapter_selected` | 0.993 | +0.508 | 4 |
| `production_selected` | 1.000 | +0.515 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_constrained_repaired` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_constrained_repaired` | `full_with_adapter_selected` | `production_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `founder_holdout_001_churn_spike` | 0.441 | 0.794 | 0.618 | 0.500 | 0.559 | 0.559 | 0.765 | 0.794 | 0.941 | 0.941 | 0.765 | 0.824 | 1.000 | 1.000 | 1.000 |
| `founder_holdout_002_pricing_pilot` | 0.528 | 0.694 | 0.722 | 0.429 | 0.486 | 0.611 | 0.750 | 0.861 | 1.000 | 1.000 | 0.657 | 0.857 | 0.971 | 0.971 | 1.000 |
| `founder_holdout_003_mobile_reliability` | 0.415 | 0.610 | 0.585 | 0.439 | 0.381 | 0.357 | 0.732 | 0.707 | 1.000 | 1.000 | 0.659 | 0.732 | 1.000 | 1.000 | 1.000 |
| `founder_holdout_004_hiring_tradeoff` | 0.556 | 0.722 | 0.722 | 0.595 | 0.514 | 0.667 | 0.917 | 0.806 | 0.944 | 0.944 | 0.833 | 0.917 | 1.000 | 1.000 | 1.000 |
