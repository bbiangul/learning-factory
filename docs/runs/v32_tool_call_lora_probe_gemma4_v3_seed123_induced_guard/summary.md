# Tool-Call LoRA Probe Aggregate

Runs: `1`
Seed-cases: `24`

## Aggregate

| lane | mean | clean cases | wins vs base_tool |
|---|---:|---:|---:|
| `base_tool` | 0.368 | 0/24 | - |
| `base_tool_repaired` | 0.413 | 0/24 | 6 |
| `source_tool` | 0.702 | 9/24 | 19 |
| `source_tool_repaired` | 0.934 | 17/24 | 24 |
| `adapter_tool` | 0.430 | 1/24 | 10 |
| `adapter_tool_repaired` | 0.430 | 1/24 | 10 |
| `adapter_source_tool` | 0.959 | 19/24 | 24 |
| `adapter_source_tool_repaired` | 0.959 | 19/24 | 24 |
| `source_tool_induced_guard` | 1.000 | 24/24 | 24 |
| `adapter_source_tool_induced_guard` | 1.000 | 24/24 | 24 |

## By Contract

### mira_capacity

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.312 | 0/12 |
| `base_tool_repaired` | 0.403 | 0/12 |
| `source_tool` | 0.479 | 1/12 |
| `source_tool_repaired` | 0.944 | 9/12 |
| `adapter_tool` | 0.368 | 0/12 |
| `adapter_tool_repaired` | 0.368 | 0/12 |
| `adapter_source_tool` | 0.993 | 11/12 |
| `adapter_source_tool_repaired` | 0.993 | 11/12 |
| `source_tool_induced_guard` | 1.000 | 12/12 |
| `adapter_source_tool_induced_guard` | 1.000 | 12/12 |

### novastock_reorder

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.424 | 0/12 |
| `base_tool_repaired` | 0.424 | 0/12 |
| `source_tool` | 0.924 | 8/12 |
| `source_tool_repaired` | 0.924 | 8/12 |
| `adapter_tool` | 0.493 | 1/12 |
| `adapter_tool_repaired` | 0.493 | 1/12 |
| `adapter_source_tool` | 0.924 | 8/12 |
| `adapter_source_tool_repaired` | 0.924 | 8/12 |
| `source_tool_induced_guard` | 1.000 | 12/12 |
| `adapter_source_tool_induced_guard` | 1.000 | 12/12 |

## Adapter+Source Failures

### mira_capacity_holdout_010

- `v32_tool_call_lora_probe_gemma4_v3_seed123_induced_guard` score `0.917` failed input_m9

### novastock_reorder_holdout_005

- `v32_tool_call_lora_probe_gemma4_v3_seed123_induced_guard` score `0.636` failed input_a8, result_order_units, result_order_packs, result_post_order_units

### novastock_reorder_holdout_006

- `v32_tool_call_lora_probe_gemma4_v3_seed123_induced_guard` score `0.909` failed input_k5

### novastock_reorder_holdout_007

- `v32_tool_call_lora_probe_gemma4_v3_seed123_induced_guard` score `0.818` failed input_a8, result_order_units

### novastock_reorder_holdout_009

- `v32_tool_call_lora_probe_gemma4_v3_seed123_induced_guard` score `0.727` failed input_n3, result_order_units, result_post_order_units
