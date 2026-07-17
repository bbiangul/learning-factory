# Tool-Call LoRA Probe

Model: `google/gemma-4-E4B-it`
Contracts: `mira_capacity, novastock_reorder`
Held-out cases: `24`

## Mean Scores

| lane | mean | clean cases | delta vs base_tool | wins vs base_tool |
|---|---:|---:|---:|---:|
| `base_tool` | 0.299 | 0/24 | - | - |
| `base_tool_repaired` | 0.382 | 0/24 | +0.083 | 12 |
| `source_tool` | 1.000 | 24/24 | +0.701 | 24 |
| `source_tool_repaired` | 1.000 | 24/24 | +0.701 | 24 |
| `adapter_tool` | 0.451 | 1/24 | +0.152 | 17 |
| `adapter_tool_repaired` | 0.451 | 1/24 | +0.152 | 17 |
| `adapter_source_tool` | 1.000 | 24/24 | +0.701 | 24 |
| `adapter_source_tool_repaired` | 1.000 | 24/24 | +0.701 | 24 |
| `source_tool_numeric_guard` | 1.000 | 24/24 | +0.701 | 24 |
| `adapter_source_tool_numeric_guard` | 1.000 | 24/24 | +0.701 | 24 |

## By Contract

### mira_capacity

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.347 | 0/12 |
| `base_tool_repaired` | 0.347 | 0/12 |
| `source_tool` | 1.000 | 12/12 |
| `source_tool_repaired` | 1.000 | 12/12 |
| `adapter_tool` | 0.423 | 0/12 |
| `adapter_tool_repaired` | 0.423 | 0/12 |
| `adapter_source_tool` | 1.000 | 12/12 |
| `adapter_source_tool_repaired` | 1.000 | 12/12 |
| `source_tool_numeric_guard` | 1.000 | 12/12 |
| `adapter_source_tool_numeric_guard` | 1.000 | 12/12 |

### novastock_reorder

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.250 | 0/12 |
| `base_tool_repaired` | 0.417 | 0/12 |
| `source_tool` | 1.000 | 12/12 |
| `source_tool_repaired` | 1.000 | 12/12 |
| `adapter_tool` | 0.478 | 1/12 |
| `adapter_tool_repaired` | 0.478 | 1/12 |
| `adapter_source_tool` | 1.000 | 12/12 |
| `adapter_source_tool_repaired` | 1.000 | 12/12 |
| `source_tool_numeric_guard` | 1.000 | 12/12 |
| `adapter_source_tool_numeric_guard` | 1.000 | 12/12 |

## Cases

| case | contract | `base_tool` | `base_tool_repaired` | `source_tool` | `source_tool_repaired` | `adapter_tool` | `adapter_tool_repaired` | `adapter_source_tool` | `adapter_source_tool_repaired` | `source_tool_numeric_guard` | `adapter_source_tool_numeric_guard` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mira_capacity_holdout_001` | `mira_capacity` | 0.333 | 0.333 | 1.000 | 1.000 | 0.333 | 0.333 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_002` | `mira_capacity` | 0.000 | 0.000 | 1.000 | 1.000 | 0.500 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_003` | `mira_capacity` | 0.333 | 0.333 | 1.000 | 1.000 | 0.167 | 0.167 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_004` | `mira_capacity` | 0.500 | 0.500 | 1.000 | 1.000 | 0.500 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_005` | `mira_capacity` | 0.500 | 0.500 | 1.000 | 1.000 | 0.333 | 0.333 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_006` | `mira_capacity` | 0.500 | 0.500 | 1.000 | 1.000 | 0.333 | 0.333 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_007` | `mira_capacity` | 0.500 | 0.500 | 1.000 | 1.000 | 0.583 | 0.583 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_008` | `mira_capacity` | 0.583 | 0.583 | 1.000 | 1.000 | 0.583 | 0.583 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_009` | `mira_capacity` | 0.583 | 0.583 | 1.000 | 1.000 | 0.667 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_010` | `mira_capacity` | 0.000 | 0.000 | 1.000 | 1.000 | 0.417 | 0.417 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_011` | `mira_capacity` | 0.333 | 0.333 | 1.000 | 1.000 | 0.333 | 0.333 | 1.000 | 1.000 | 1.000 | 1.000 |
| `mira_capacity_holdout_012` | `mira_capacity` | 0.000 | 0.000 | 1.000 | 1.000 | 0.333 | 0.333 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_001` | `novastock_reorder` | 0.182 | 0.364 | 1.000 | 1.000 | 0.455 | 0.455 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_002` | `novastock_reorder` | 0.273 | 0.364 | 1.000 | 1.000 | 0.455 | 0.455 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_003` | `novastock_reorder` | 0.273 | 0.364 | 1.000 | 1.000 | 0.364 | 0.364 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_004` | `novastock_reorder` | 0.273 | 0.364 | 1.000 | 1.000 | 0.364 | 0.364 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_005` | `novastock_reorder` | 0.273 | 0.727 | 1.000 | 1.000 | 0.455 | 0.455 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_006` | `novastock_reorder` | 0.182 | 0.273 | 1.000 | 1.000 | 0.455 | 0.455 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_007` | `novastock_reorder` | 0.273 | 0.364 | 1.000 | 1.000 | 0.455 | 0.455 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_008` | `novastock_reorder` | 0.364 | 0.455 | 1.000 | 1.000 | 0.455 | 0.455 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_009` | `novastock_reorder` | 0.182 | 0.273 | 1.000 | 1.000 | 0.273 | 0.273 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_010` | `novastock_reorder` | 0.273 | 0.364 | 1.000 | 1.000 | 0.364 | 0.364 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_011` | `novastock_reorder` | 0.182 | 0.455 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `novastock_reorder_holdout_012` | `novastock_reorder` | 0.273 | 0.636 | 1.000 | 1.000 | 0.636 | 0.636 | 1.000 | 1.000 | 1.000 | 1.000 |
