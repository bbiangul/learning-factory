# GDPval Factory Batch Judge

Records: `docs/runs/gdpval_weights_gemma4_20260629_v4_multiocc3_rank8_epoch2_tool_weights/records.jsonl`
Judge: `unsloth/gemma-3-12b-it`
Tasks judged: `3`

| lane | mean judge score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.415 | - | - |
| `tools_only` | 0.368 | -0.047 | 0 |
| `skill_only` | 0.470 | +0.055 | 2 |
| `adapter_only` | 0.410 | -0.005 | 1 |
| `adapter_tools` | 0.707 | +0.292 | 2 |
| `full` | 0.526 | +0.111 | 2 |
| `full_with_adapter` | 0.490 | +0.075 | 2 |
