# Domain Learning Trial

Domain: `founder_comms_v2_augmented_style`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.457 | - | - |
| `source_grounded` | 0.739 | +0.282 | 4 |
| `skill_only` | 0.685 | +0.228 | 4 |
| `tools_only` | 0.499 | +0.042 | 2 |
| `adapter_only` | 0.530 | +0.073 | 3 |
| `adapter_tools` | 0.521 | +0.064 | 2 |
| `full` | 0.777 | +0.320 | 4 |
| `full_repaired` | 0.846 | +0.389 | 4 |
| `full_selected` | 0.846 | +0.389 | 4 |
| `full_with_adapter` | 0.781 | +0.324 | 4 |
| `full_with_adapter_repaired` | 0.778 | +0.321 | 4 |
| `full_with_adapter_selected` | 0.813 | +0.356 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `founder_holdout_001_churn_spike` | 0.441 | 0.794 | 0.618 | 0.500 | 0.559 | 0.559 | 0.765 | 0.853 | 0.853 | 0.853 | 0.882 | 0.882 |
| `founder_holdout_002_pricing_pilot` | 0.457 | 0.743 | 0.771 | 0.472 | 0.556 | 0.571 | 0.857 | 0.971 | 0.971 | 0.743 | 0.714 | 0.743 |
| `founder_holdout_003_mobile_reliability` | 0.415 | 0.585 | 0.659 | 0.415 | 0.439 | 0.415 | 0.707 | 0.780 | 0.780 | 0.585 | 0.683 | 0.683 |
| `founder_holdout_004_hiring_tradeoff` | 0.514 | 0.833 | 0.694 | 0.611 | 0.568 | 0.541 | 0.778 | 0.778 | 0.778 | 0.944 | 0.833 | 0.944 |
