# Domain Learning Trial

Domain: `architect_studio_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.406 | - | - |
| `source_grounded` | 0.649 | +0.243 | 4 |
| `skill_only` | 0.521 | +0.115 | 4 |
| `tools_only` | 0.426 | +0.020 | 2 |
| `adapter_only` | 0.418 | +0.012 | 1 |
| `adapter_tools` | 0.359 | -0.047 | 0 |
| `full` | 0.729 | +0.323 | 4 |
| `full_repaired` | 0.677 | +0.271 | 3 |
| `full_with_adapter` | 0.719 | +0.313 | 4 |
| `full_with_adapter_repaired` | 0.773 | +0.367 | 4 |
| `full_selected` | 0.786 | +0.380 | 4 |
| `full_with_adapter_selected` | 0.773 | +0.367 | 4 |

## Cases

| task | `base` | `source_grounded` | `skill_only` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_with_adapter` | `full_with_adapter_repaired` | `full_selected` | `full_with_adapter_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `arch_holdout_001_rowhouse_annex` | 0.242 | 0.576 | 0.375 | 0.250 | 0.242 | 0.250 | 0.656 | 0.219 | 0.594 | 0.594 | 0.656 | 0.594 |
| `arch_holdout_002_micro_clinic` | 0.375 | 0.645 | 0.500 | 0.484 | 0.469 | 0.258 | 0.742 | 0.903 | 0.806 | 0.871 | 0.903 | 0.871 |
| `arch_holdout_003_warehouse_coworking` | 0.560 | 0.720 | 0.625 | 0.625 | 0.560 | 0.583 | 0.792 | 0.792 | 0.750 | 0.833 | 0.792 | 0.833 |
| `arch_holdout_004_youth_library` | 0.448 | 0.655 | 0.586 | 0.345 | 0.400 | 0.345 | 0.724 | 0.793 | 0.724 | 0.793 | 0.793 | 0.793 |
