# Tool-Call LoRA Probe

Model: `google/gemma-4-E4B-it`
Contracts: `mira_capacity, novastock_reorder`
Held-out cases: `24`

## Mean Scores

| lane | mean | clean cases | delta vs base_tool | wins vs base_tool |
|---|---:|---:|---:|---:|
| `base_tool` | 0.347 | 0/24 | - | - |
| `base_tool_repaired` | 0.382 | 0/24 | +0.035 | 3 |
| `source_tool` | 0.684 | 8/24 | +0.337 | 21 |
| `source_tool_repaired` | 0.934 | 17/24 | +0.587 | 24 |
| `adapter_tool` | 0.587 | 3/24 | +0.240 | 16 |
| `adapter_tool_repaired` | 0.587 | 3/24 | +0.240 | 16 |
| `adapter_source_tool` | 0.970 | 20/24 | +0.623 | 24 |
| `adapter_source_tool_repaired` | 0.970 | 20/24 | +0.623 | 24 |
| `source_tool_numeric_guard` | 1.000 | 24/24 | +0.653 | 24 |
| `adapter_source_tool_numeric_guard` | 1.000 | 24/24 | +0.653 | 24 |

## By Contract

### mira_capacity

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.278 | 0/12 |
| `base_tool_repaired` | 0.347 | 0/12 |
| `source_tool` | 0.451 | 0/12 |
| `source_tool_repaired` | 0.951 | 9/12 |
| `adapter_tool` | 0.500 | 0/12 |
| `adapter_tool_repaired` | 0.500 | 0/12 |
| `adapter_source_tool` | 0.993 | 11/12 |
| `adapter_source_tool_repaired` | 0.993 | 11/12 |
| `source_tool_numeric_guard` | 1.000 | 12/12 |
| `adapter_source_tool_numeric_guard` | 1.000 | 12/12 |

### novastock_reorder

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.417 | 0/12 |
| `base_tool_repaired` | 0.417 | 0/12 |
| `source_tool` | 0.917 | 8/12 |
| `source_tool_repaired` | 0.917 | 8/12 |
| `adapter_tool` | 0.674 | 3/12 |
| `adapter_tool_repaired` | 0.674 | 3/12 |
| `adapter_source_tool` | 0.947 | 9/12 |
| `adapter_source_tool_repaired` | 0.947 | 9/12 |
| `source_tool_numeric_guard` | 1.000 | 12/12 |
| `adapter_source_tool_numeric_guard` | 1.000 | 12/12 |

## Cases

| case | contract | `base_tool` | `base_tool_repaired` | `source_tool` | `source_tool_repaired` | `adapter_tool` | `adapter_tool_repaired` | `adapter_source_tool` | `adapter_source_tool_repaired` | `source_tool_numeric_guard` | `adapter_source_tool_numeric_guard` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mira_capacity_holdout_001` | `mira_capacity` | 0.333 | 0.333 | 0.000 | 0.750 | 0.333 | 0.333 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_002` | `mira_capacity` | 0.167 | 0.417 | 0.500 | 1.000 | 0.417 | 0.417 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_003` | `mira_capacity` | 0.500 | 0.500 | 0.500 | 0.750 | 0.250 | 0.250 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_004` | `mira_capacity` | 0.500 | 0.500 | 0.500 | 1.000 | 0.500 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_005` | `mira_capacity` | 0.167 | 0.167 | 0.500 | 1.000 | 0.917 | 0.917 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_006` | `mira_capacity` | 0.417 | 0.417 | 0.500 | 1.000 | 0.250 | 0.250 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_007` | `mira_capacity` | 0.000 | 0.000 | 0.500 | 1.000 | 0.667 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_008` | `mira_capacity` | 0.167 | 0.583 | 0.500 | 1.000 | 0.833 | 0.833 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_009` | `mira_capacity` | 0.250 | 0.250 | 0.500 | 1.000 | 0.667 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_010` | `mira_capacity` | 0.333 | 0.333 | 0.417 | 0.917 | 0.333 | 0.333 | 0.917 | 0.917 | 1.000 | 1.000 |
| `mira_capacity_holdout_011` | `mira_capacity` | 0.333 | 0.333 | 0.500 | 1.000 | 0.500 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_012` | `mira_capacity` | 0.167 | 0.333 | 0.500 | 1.000 | 0.333 | 0.333 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_001` | `novastock_reorder` | 0.364 | 0.364 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_002` | `novastock_reorder` | 0.364 | 0.364 | 1.000 | 1.000 | 0.818 | 0.818 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_003` | `novastock_reorder` | 0.364 | 0.364 | 1.000 | 1.000 | 0.455 | 0.455 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_004` | `novastock_reorder` | 0.364 | 0.364 | 1.000 | 1.000 | 0.364 | 0.364 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_005` | `novastock_reorder` | 0.545 | 0.545 | 0.636 | 0.636 | 0.364 | 0.364 | 0.636 | 0.636 | 1.000 | 1.000 |
| `novastock_reorder_holdout_006` | `novastock_reorder` | 0.545 | 0.545 | 0.818 | 0.818 | 0.909 | 0.909 | 0.909 | 0.909 | 1.000 | 1.000 |
| `novastock_reorder_holdout_007` | `novastock_reorder` | 0.364 | 0.364 | 0.818 | 0.818 | 0.455 | 0.455 | 0.818 | 0.818 | 1.000 | 1.000 |
| `novastock_reorder_holdout_008` | `novastock_reorder` | 0.455 | 0.455 | 1.000 | 1.000 | 0.455 | 0.455 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_009` | `novastock_reorder` | 0.273 | 0.273 | 0.727 | 0.727 | 0.636 | 0.636 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_010` | `novastock_reorder` | 0.364 | 0.364 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_011` | `novastock_reorder` | 0.455 | 0.455 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_012` | `novastock_reorder` | 0.545 | 0.545 | 1.000 | 1.000 | 0.636 | 0.636 | 1.000 | 1.000 | 1.000 | 1.000 |
