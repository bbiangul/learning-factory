# Domain Learning Trial

Domain: `analytics_sql_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.332 | - | - |
| `source_grounded` | 0.633 | +0.301 | 4 |
| `skill_only` | 0.571 | +0.239 | 4 |
| `tools_only` | 0.368 | +0.036 | 2 |
| `adapter_only` | 0.355 | +0.023 | 2 |
| `adapter_tools` | 0.452 | +0.120 | 4 |
| `full` | 0.791 | +0.459 | 4 |
| `full_repaired` | 0.825 | +0.493 | 4 |
| `full_sql_tool` | 1.000 | +0.668 | 4 |
| `full_selected` | 1.000 | +0.668 | 4 |
| `full_with_adapter` | 0.786 | +0.454 | 4 |
| `full_with_adapter_repaired` | 0.846 | +0.514 | 4 |
| `full_with_adapter_sql_tool` | 0.992 | +0.660 | 4 |
| `full_with_adapter_selected` | 0.992 | +0.660 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_sql_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_sql_tool` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `analytics_holdout_001_activation_channel` | 0.318 | 0.630 | 0.536 | 0.357 | 0.321 | 0.481 | 0.741 | 0.741 | 1.000 | 1.000 | 0.741 | 0.778 | 1.000 | 1.000 |
| `analytics_holdout_002_revenue_plan_channel` | 0.281 | 0.581 | 0.531 | 0.355 | 0.375 | 0.406 | 0.742 | 0.742 | 1.000 | 1.000 | 0.677 | 0.710 | 1.000 | 1.000 |
| `analytics_holdout_003_support_sla` | 0.429 | 0.741 | 0.667 | 0.407 | 0.370 | 0.522 | 0.815 | 0.815 | 1.000 | 1.000 | 0.889 | 0.926 | 1.000 | 1.000 |
| `analytics_holdout_004_inventory_reorder` | 0.300 | 0.581 | 0.548 | 0.355 | 0.355 | 0.400 | 0.867 | 1.000 | 1.000 | 1.000 | 0.839 | 0.968 | 0.968 | 0.968 |
