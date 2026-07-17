# Tool-Call LoRA Probe Aggregate

Runs: `3`
Seed-cases: `72`

## Aggregate

| lane | mean | clean cases | wins vs base_tool |
|---|---:|---:|---:|
| `base_tool` | 0.338 | 0/72 | - |
| `base_tool_repaired` | 0.393 | 0/72 | 21 |
| `source_tool` | 0.795 | 41/72 | 64 |
| `source_tool_repaired` | 0.956 | 58/72 | 72 |
| `adapter_tool` | 0.489 | 5/72 | 43 |
| `adapter_tool_repaired` | 0.489 | 5/72 | 43 |
| `adapter_source_tool` | 0.976 | 63/72 | 72 |
| `adapter_source_tool_repaired` | 0.976 | 63/72 | 72 |
| `source_tool_numeric_guard` | 1.000 | 72/72 | 72 |
| `adapter_source_tool_numeric_guard` | 1.000 | 72/72 | 72 |

## By Contract

### mira_capacity

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.312 | 0/36 |
| `base_tool_repaired` | 0.366 | 0/36 |
| `source_tool` | 0.644 | 13/36 |
| `source_tool_repaired` | 0.965 | 30/36 |
| `adapter_tool` | 0.430 | 0/36 |
| `adapter_tool_repaired` | 0.430 | 0/36 |
| `adapter_source_tool` | 0.995 | 34/36 |
| `adapter_source_tool_repaired` | 0.995 | 34/36 |
| `source_tool_numeric_guard` | 1.000 | 36/36 |
| `adapter_source_tool_numeric_guard` | 1.000 | 36/36 |

### novastock_reorder

| lane | mean | clean cases |
|---|---:|---:|
| `base_tool` | 0.364 | 0/36 |
| `base_tool_repaired` | 0.419 | 0/36 |
| `source_tool` | 0.947 | 28/36 |
| `source_tool_repaired` | 0.947 | 28/36 |
| `adapter_tool` | 0.548 | 5/36 |
| `adapter_tool_repaired` | 0.548 | 5/36 |
| `adapter_source_tool` | 0.957 | 29/36 |
| `adapter_source_tool_repaired` | 0.957 | 29/36 |
| `source_tool_numeric_guard` | 1.000 | 36/36 |
| `adapter_source_tool_numeric_guard` | 1.000 | 36/36 |

## Adapter+Source Failures

### mira_capacity_holdout_010

- `v30_tool_call_lora_probe_gemma4_v1_seed2606_numeric_guard` score `0.917` failed input_m9
- `v30_tool_call_lora_probe_gemma4_v3_seed123_numeric_guard` score `0.917` failed input_m9

### novastock_reorder_holdout_005

- `v30_tool_call_lora_probe_gemma4_v1_seed2606_numeric_guard` score `0.636` failed input_a8, result_order_units, result_order_packs, result_post_order_units
- `v30_tool_call_lora_probe_gemma4_v3_seed123_numeric_guard` score `0.636` failed input_a8, result_order_units, result_order_packs, result_post_order_units

### novastock_reorder_holdout_006

- `v30_tool_call_lora_probe_gemma4_v1_seed2606_numeric_guard` score `0.909` failed input_k5
- `v30_tool_call_lora_probe_gemma4_v3_seed123_numeric_guard` score `0.909` failed input_k5

### novastock_reorder_holdout_007

- `v30_tool_call_lora_probe_gemma4_v1_seed2606_numeric_guard` score `0.818` failed input_a8, result_order_units
- `v30_tool_call_lora_probe_gemma4_v3_seed123_numeric_guard` score `0.818` failed input_a8, result_order_units

### novastock_reorder_holdout_009

- `v30_tool_call_lora_probe_gemma4_v3_seed123_numeric_guard` score `0.727` failed input_n3, result_order_units, result_post_order_units
