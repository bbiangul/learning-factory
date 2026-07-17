# Domain Learning Trial

Domain: `analytics_sql_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.309 | - | - |
| `source_grounded` | pending | pending | 0 |
| `skill_only` | pending | pending | 0 |
| `tools_only` | 0.408 | +0.099 | 4 |
| `adapter_only` | 0.326 | +0.017 | 1 |
| `adapter_tools` | 0.383 | +0.074 | 3 |
| `full` | 0.714 | +0.405 | 4 |
| `full_repaired` | 0.815 | +0.506 | 4 |
| `full_constrained_repaired` | 0.815 | +0.506 | 4 |
| `full_sql_tool` | 1.000 | +0.691 | 4 |
| `full_decision_tool` | pending | pending | 0 |
| `full_extracted_decision_tool` | pending | pending | 0 |
| `full_selected` | 1.000 | +0.691 | 4 |
| `full_with_adapter` | 0.712 | +0.403 | 4 |
| `full_with_adapter_repaired` | 0.727 | +0.418 | 4 |
| `full_with_adapter_constrained_repaired` | 0.727 | +0.418 | 4 |
| `full_with_adapter_sql_tool` | 0.957 | +0.648 | 4 |
| `full_with_adapter_decision_tool` | pending | pending | 0 |
| `full_with_adapter_extracted_decision_tool` | pending | pending | 0 |
| `full_with_adapter_selected` | 0.957 | +0.648 | 4 |
| `production_selected` | 1.000 | +0.691 | 4 |

## Cases

| task | `base` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_constrained_repaired` | `full_sql_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_constrained_repaired` | `full_with_adapter_sql_tool` | `full_with_adapter_selected` | `production_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `analytics_holdout_001_activation_channel` | 0.296 | 0.407 | 0.333 | 0.370 | 0.704 | 0.778 | 0.778 | 1.000 | 1.000 | 0.778 | 0.704 | 0.704 | 0.963 | 0.963 | 1.000 |
| `analytics_holdout_002_revenue_plan_channel` | 0.281 | 0.391 | 0.333 | 0.417 | 0.688 | 0.688 | 0.688 | 1.000 | 1.000 | 0.656 | 0.742 | 0.742 | 1.000 | 1.000 | 1.000 |
| `analytics_holdout_003_support_sla` | 0.370 | 0.435 | 0.304 | 0.391 | 0.852 | 0.889 | 0.889 | 1.000 | 1.000 | 0.815 | 0.963 | 0.963 | 0.963 | 0.963 | 1.000 |
| `analytics_holdout_004_inventory_reorder` | 0.290 | 0.400 | 0.333 | 0.355 | 0.613 | 0.903 | 0.903 | 1.000 | 1.000 | 0.600 | 0.500 | 0.500 | 0.900 | 0.900 | 1.000 |
