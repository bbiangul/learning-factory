# Domain Learning Trial

Domain: `analytics_sql_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.328 | - | - |
| `source_grounded` | 0.686 | +0.358 | 4 |
| `skill_only` | 0.517 | +0.189 | 4 |
| `tools_only` | 0.357 | +0.029 | 3 |
| `adapter_only` | 0.289 | -0.039 | 0 |
| `adapter_tools` | 0.421 | +0.093 | 3 |
| `full` | 0.750 | +0.422 | 4 |
| `full_repaired` | 0.750 | +0.422 | 4 |
| `full_selected` | 0.775 | +0.447 | 4 |
| `full_with_adapter` | 0.774 | +0.446 | 4 |
| `full_with_adapter_repaired` | 0.852 | +0.524 | 4 |
| `full_with_adapter_selected` | 0.852 | +0.524 | 4 |

## Cases

| task | base | source | skill | tools | adapter+tools | full | full repaired | full selected | full+adapter | full+adapter repaired | full+adapter selected |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `analytics_holdout_001_activation_channel` | 0.318 | 0.741 | 0.556 | 0.370 | 0.476 | 0.741 | 0.741 | 0.741 | 0.741 | 0.778 | 0.778 |
| `analytics_holdout_002_revenue_plan_channel` | 0.281 | 0.548 | 0.406 | 0.355 | 0.419 | 0.677 | 0.742 | 0.742 | 0.742 | 0.839 | 0.839 |
| `analytics_holdout_003_support_sla` | 0.455 | 0.778 | 0.607 | 0.370 | 0.455 | 0.815 | 0.852 | 0.852 | 0.815 | 0.889 | 0.889 |
| `analytics_holdout_004_inventory_reorder` | 0.258 | 0.677 | 0.500 | 0.333 | 0.333 | 0.767 | 0.667 | 0.767 | 0.800 | 0.900 | 0.900 |
