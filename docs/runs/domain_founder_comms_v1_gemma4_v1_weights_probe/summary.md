# Domain Learning Trial

Domain: `founder_comms_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.456 | - | - |
| `source_grounded` | 0.732 | +0.276 | 4 |
| `skill_only` | 0.738 | +0.282 | 4 |
| `tools_only` | 0.480 | +0.024 | 1 |
| `adapter_only` | 0.422 | -0.034 | 0 |
| `adapter_tools` | 0.479 | +0.023 | 0 |
| `full` | 0.880 | +0.424 | 4 |
| `full_repaired` | 0.888 | +0.432 | 4 |
| `full_selected` | 0.896 | +0.440 | 4 |
| `full_with_adapter` | 0.801 | +0.345 | 4 |
| `full_with_adapter_repaired` | 0.897 | +0.441 | 4 |
| `full_with_adapter_selected` | 0.897 | +0.441 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `founder_holdout_001_churn_spike` | 0.531 | 0.781 | 0.750 | 0.500 | 0.500 | 0.515 | 0.906 | 0.906 | 0.906 | 0.781 | 0.875 | 0.875 |
| `founder_holdout_002_pricing_pilot` | 0.438 | 0.750 | 0.742 | 0.438 | 0.438 | 0.484 | 0.839 | 0.903 | 0.903 | 0.839 | 0.935 | 0.935 |
| `founder_holdout_003_mobile_reliability` | 0.387 | 0.645 | 0.710 | 0.419 | 0.387 | 0.419 | 0.839 | 0.806 | 0.839 | 0.742 | 0.839 | 0.839 |
| `founder_holdout_004_hiring_tradeoff` | 0.469 | 0.750 | 0.750 | 0.562 | 0.364 | 0.500 | 0.938 | 0.938 | 0.938 | 0.844 | 0.938 | 0.938 |
