# Domain Learning Trial

Domain: `analytics_sql_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.320 | - | - |
| `source_grounded` | 0.630 | +0.310 | 4 |
| `skill_only` | 0.567 | +0.247 | 4 |
| `tools_only` | 0.364 | +0.044 | 3 |
| `adapter_only` | 0.350 | +0.030 | 2 |
| `adapter_tools` | 0.433 | +0.113 | 3 |
| `full` | 0.766 | +0.446 | 4 |
| `full_repaired` | 0.800 | +0.480 | 4 |
| `full_selected` | 0.800 | +0.480 | 4 |
| `full_with_adapter` | 0.769 | +0.449 | 4 |
| `full_with_adapter_repaired` | 0.829 | +0.509 | 4 |
| `full_with_adapter_selected` | 0.829 | +0.509 | 4 |

## Cases

| task | base | source | skill | tools | adapter+tools | full | full repaired | full selected | full+adapter | full+adapter repaired | full+adapter selected |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `analytics_holdout_001_activation_channel` | 0.286 | 0.630 | 0.536 | 0.370 | 0.481 | 0.741 | 0.741 | 0.741 | 0.741 | 0.778 | 0.778 |
| `analytics_holdout_002_revenue_plan_channel` | 0.281 | 0.581 | 0.531 | 0.355 | 0.419 | 0.710 | 0.710 | 0.710 | 0.645 | 0.677 | 0.677 |
| `analytics_holdout_003_support_sla` | 0.444 | 0.741 | 0.667 | 0.407 | 0.464 | 0.815 | 0.815 | 0.815 | 0.889 | 0.926 | 0.926 |
| `analytics_holdout_004_inventory_reorder` | 0.267 | 0.567 | 0.533 | 0.323 | 0.367 | 0.800 | 0.933 | 0.933 | 0.800 | 0.933 | 0.933 |
