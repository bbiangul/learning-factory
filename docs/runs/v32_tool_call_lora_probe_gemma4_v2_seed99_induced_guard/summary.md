# Tool-Call LoRA Probe Aggregate

Runs: `1`
Seed-cases: `24`

## Aggregate

| lane | mean | clean cases | wins vs base_tool |
|---|---:|---:|---:|
| `base_tool` | 0.299 | 0/24 | - |
| `base_tool_repaired` | 0.382 | 0/24 | 12 |
| `source_tool` | 1.000 | 24/24 | 24 |
| `source_tool_repaired` | 1.000 | 24/24 | 24 |
| `adapter_tool` | 0.451 | 1/24 | 17 |
| `adapter_tool_repaired` | 0.451 | 1/24 | 17 |
| `adapter_source_tool` | 1.000 | 24/24 | 24 |
| `adapter_source_tool_repaired` | 1.000 | 24/24 | 24 |
| `source_tool_induced_guard` | 1.000 | 24/24 | 24 |
| `adapter_source_tool_induced_guard` | 1.000 | 24/24 | 24 |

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
| `source_tool_induced_guard` | 1.000 | 12/12 |
| `adapter_source_tool_induced_guard` | 1.000 | 12/12 |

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
| `source_tool_induced_guard` | 1.000 | 12/12 |
| `adapter_source_tool_induced_guard` | 1.000 | 12/12 |

## Adapter+Source Failures

None.
