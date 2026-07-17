# Tool-Call LoRA Probe

Model: `google/gemma-4-E4B-it`
Contracts: `mira_capacity`
Held-out cases: `2`

## Mean Scores

| lane | mean | clean cases | delta vs base_tool | wins vs base_tool |
|---|---:|---:|---:|---:|
| `base_tool` | 0.209 | 0/2 | - | - |
| `base_tool_repaired` | 0.333 | 0/2 | +0.124 | 2 |
| `source_tool` | 0.500 | 0/2 | +0.291 | 2 |
| `source_tool_repaired` | 1.000 | 2/2 | +0.791 | 2 |
| `adapter_tool` | 0.375 | 0/2 | +0.166 | 2 |
| `adapter_tool_repaired` | 0.375 | 0/2 | +0.166 | 2 |
| `adapter_source_tool` | 0.500 | 0/2 | +0.291 | 2 |
| `adapter_source_tool_repaired` | 1.000 | 2/2 | +0.791 | 2 |

## By Contract

### mira_capacity

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.209 | 0/2 |
| `base_tool_repaired` | 0.333 | 0/2 |
| `source_tool` | 0.500 | 0/2 |
| `source_tool_repaired` | 1.000 | 2/2 |
| `adapter_tool` | 0.375 | 0/2 |
| `adapter_tool_repaired` | 0.375 | 0/2 |
| `adapter_source_tool` | 0.500 | 0/2 |
| `adapter_source_tool_repaired` | 1.000 | 2/2 |

## Cases

| case | contract | `base_tool` | `base_tool_repaired` | `source_tool` | `source_tool_repaired` | `adapter_tool` | `adapter_tool_repaired` | `adapter_source_tool` | `adapter_source_tool_repaired` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `mira_capacity_holdout_001` | `mira_capacity` | 0.167 | 0.333 | 0.500 | 1.000 | 0.333 | 0.333 | 0.500 | 1.000 |
| `mira_capacity_holdout_002` | `mira_capacity` | 0.250 | 0.333 | 0.500 | 1.000 | 0.417 | 0.417 | 0.500 | 1.000 |
