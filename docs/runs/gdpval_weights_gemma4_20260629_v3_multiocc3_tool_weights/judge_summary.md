# GDPval Factory Batch Judge

Records: `docs/runs/gdpval_weights_gemma4_20260629_v3_multiocc3_tool_weights/records.jsonl`
Judge: `unsloth/gemma-3-12b-it`
Tasks judged: `3`

| lane | mean judge score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.308 | - | - |
| `tools_only` | 0.339 | +0.031 | 1 |
| `skill_only` | 0.507 | +0.199 | 3 |
| `adapter_only` | 0.230 | -0.078 | 0 |
| `adapter_tools` | 0.549 | +0.241 | 2 |
| `retrieval_only` | 0.593 | +0.285 | 2 |
| `adapter_retrieval` | 0.285 | -0.023 | 1 |
| `full` | 0.540 | +0.232 | 2 |
| `full_with_adapter` | 0.603 | +0.295 | 3 |
