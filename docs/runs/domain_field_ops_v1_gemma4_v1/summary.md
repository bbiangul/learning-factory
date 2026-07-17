# Domain Learning Trial

Domain: `field_ops_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.280 | - | - |
| `source_grounded` | 0.641 | +0.361 | 4 |
| `skill_only` | 0.360 | +0.080 | 4 |
| `tools_only` | 0.353 | +0.073 | 2 |
| `adapter_only` | 0.261 | -0.019 | 0 |
| `adapter_tools` | 0.353 | +0.073 | 2 |
| `full` | 0.671 | +0.391 | 4 |
| `full_repaired` | 0.677 | +0.397 | 4 |
| `full_selected` | 0.725 | +0.445 | 4 |
| `full_with_adapter` | 0.709 | +0.429 | 4 |
| `full_with_adapter_repaired` | 0.794 | +0.514 | 4 |
| `full_with_adapter_selected` | 0.802 | +0.522 | 4 |

## Cases

| task | base | source | skill | tools | adapter+tools | full | full repaired | full selected | full+adapter | full+adapter repaired | full+adapter selected |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ops_holdout_001_cafe_launch` | 0.265 | 0.647 | 0.324 | 0.394 | 0.364 | 0.636 | 0.727 | 0.727 | 0.727 | 0.818 | 0.818 |
| `ops_holdout_002_returns_recovery` | 0.323 | 0.677 | 0.419 | 0.323 | 0.290 | 0.903 | 0.806 | 0.903 | 0.806 | 0.774 | 0.806 |
| `ops_holdout_003_pick_pack_surge` | 0.273 | 0.625 | 0.375 | 0.406 | 0.469 | 0.469 | 0.594 | 0.594 | 0.656 | 0.812 | 0.812 |
| `ops_holdout_004_housekeeping_turnover` | 0.258 | 0.613 | 0.323 | 0.290 | 0.290 | 0.677 | 0.581 | 0.677 | 0.645 | 0.774 | 0.774 |
