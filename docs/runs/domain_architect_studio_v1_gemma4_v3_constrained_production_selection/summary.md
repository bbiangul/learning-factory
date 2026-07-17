# Domain Learning Trial

Domain: `architect_studio_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.410 | - | - |
| `source_grounded` | 0.650 | +0.240 | 4 |
| `skill_only` | 0.519 | +0.109 | 4 |
| `tools_only` | 0.431 | +0.021 | 2 |
| `adapter_only` | 0.421 | +0.011 | 1 |
| `adapter_tools` | 0.367 | -0.043 | 0 |
| `full` | 0.711 | +0.301 | 4 |
| `full_repaired` | 0.639 | +0.229 | 3 |
| `full_constrained_repaired` | 1.000 | +0.590 | 4 |
| `full_sql_tool` | 1.000 | +0.590 | 4 |
| `full_decision_tool` | pending | pending | 0 |
| `full_extracted_decision_tool` | pending | pending | 0 |
| `full_selected` | 1.000 | +0.590 | 4 |
| `full_with_adapter` | 0.692 | +0.282 | 4 |
| `full_with_adapter_repaired` | 0.750 | +0.340 | 4 |
| `full_with_adapter_constrained_repaired` | 1.000 | +0.590 | 4 |
| `full_with_adapter_sql_tool` | 1.000 | +0.590 | 4 |
| `full_with_adapter_decision_tool` | pending | pending | 0 |
| `full_with_adapter_extracted_decision_tool` | pending | pending | 0 |
| `full_with_adapter_selected` | 1.000 | +0.590 | 4 |
| `production_selected` | 1.000 | +0.590 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_constrained_repaired` | `full_sql_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_constrained_repaired` | `full_with_adapter_sql_tool` | `full_with_adapter_selected` | `production_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `arch_holdout_001_rowhouse_annex` | 0.242 | 0.576 | 0.375 | 0.250 | 0.242 | 0.250 | 0.656 | 0.219 | 1.000 | 1.000 | 1.000 | 0.594 | 0.594 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch_holdout_002_micro_clinic` | 0.382 | 0.667 | 0.500 | 0.485 | 0.471 | 0.273 | 0.758 | 0.848 | 1.000 | 1.000 | 1.000 | 0.788 | 0.848 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch_holdout_003_warehouse_coworking` | 0.560 | 0.720 | 0.625 | 0.625 | 0.560 | 0.583 | 0.792 | 0.792 | 1.000 | 1.000 | 1.000 | 0.750 | 0.833 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch_holdout_004_youth_library` | 0.455 | 0.636 | 0.576 | 0.364 | 0.412 | 0.364 | 0.636 | 0.697 | 1.000 | 1.000 | 1.000 | 0.636 | 0.727 | 1.000 | 1.000 | 1.000 | 1.000 |
