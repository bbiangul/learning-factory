# Domain Learning Trial

Domain: `architect_studio_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.367 | - | - |
| `source_grounded` | 0.624 | +0.257 | 3 |
| `skill_only` | 0.550 | +0.183 | 4 |
| `tools_only` | 0.382 | +0.015 | 1 |
| `adapter_only` | 0.374 | +0.007 | 0 |
| `adapter_tools` | 0.404 | +0.037 | 0 |
| `full` | 0.739 | +0.372 | 4 |
| `full_with_adapter` | 0.764 | +0.397 | 4 |

## Cases

| task | base | source | skill | tools | adapter+tools | full | full+adapter |
|---|---:|---:|---:|---:|---:|---:|---:|
| `arch_holdout_001_rowhouse_annex` | 0.222 | 0.519 | 0.423 | 0.231 | 0.269 | 0.630 | 0.654 |
| `arch_holdout_002_micro_clinic` | 0.375 | 0.806 | 0.516 | 0.419 | 0.419 | 0.774 | 0.774 |
| `arch_holdout_003_warehouse_coworking` | 0.560 | 0.480 | 0.708 | 0.500 | 0.583 | 0.792 | 0.833 |
| `arch_holdout_004_youth_library` | 0.310 | 0.690 | 0.552 | 0.379 | 0.345 | 0.759 | 0.793 |
