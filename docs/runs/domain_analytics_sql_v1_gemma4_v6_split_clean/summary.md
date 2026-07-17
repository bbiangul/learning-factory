# Domain Learning Trial

Domain: `analytics_sql_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.351 | - | - |
| `source_grounded` | 0.647 | +0.296 | 4 |
| `skill_only` | 0.550 | +0.199 | 4 |
| `tools_only` | 0.442 | +0.091 | 4 |
| `adapter_only` | 0.333 | -0.018 | 0 |
| `adapter_tools` | 0.395 | +0.044 | 1 |
| `full` | 0.767 | +0.416 | 4 |
| `full_repaired` | 0.863 | +0.512 | 4 |
| `full_constrained_repaired` | 0.863 | +0.512 | 4 |
| `full_sql_tool` | 0.991 | +0.640 | 4 |
| `full_selected` | 0.991 | +0.640 | 4 |
| `full_with_adapter` | 0.753 | +0.402 | 4 |
| `full_with_adapter_repaired` | 0.803 | +0.452 | 4 |
| `full_with_adapter_constrained_repaired` | 0.803 | +0.452 | 4 |
| `full_with_adapter_sql_tool` | 0.976 | +0.625 | 4 |
| `full_with_adapter_selected` | 0.976 | +0.625 | 4 |
| `production_selected` | 1.000 | +0.649 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_constrained_repaired` | `full_sql_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_constrained_repaired` | `full_with_adapter_sql_tool` | `full_with_adapter_selected` | `production_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `analytics_holdout_001_activation_channel` | 0.357 | 0.778 | 0.556 | 0.444 | 0.370 | 0.407 | 0.704 | 0.926 | 0.926 | 1.000 | 1.000 | 0.741 | 0.778 | 0.778 | 1.000 | 1.000 | 1.000 |
| `analytics_holdout_002_revenue_plan_channel` | 0.391 | 0.613 | 0.583 | 0.458 | 0.292 | 0.435 | 0.742 | 0.742 | 0.742 | 1.000 | 1.000 | 0.688 | 0.719 | 0.719 | 0.969 | 0.969 | 1.000 |
| `analytics_holdout_003_support_sla` | 0.364 | 0.630 | 0.593 | 0.500 | 0.364 | 0.348 | 0.815 | 0.815 | 0.815 | 0.963 | 0.963 | 0.852 | 0.815 | 0.815 | 1.000 | 1.000 | 1.000 |
| `analytics_holdout_004_inventory_reorder` | 0.292 | 0.567 | 0.467 | 0.367 | 0.304 | 0.391 | 0.806 | 0.968 | 0.968 | 1.000 | 1.000 | 0.733 | 0.900 | 0.900 | 0.933 | 0.933 | 1.000 |
