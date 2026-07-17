# GDPval Factory Batch Judge

Records: `docs/runs/gdpval_weights_gemma4_20260629_lawyers_smoke1_full_adapter_on/records.jsonl`
Judge: `unsloth/gemma-3-12b-it`
Tasks judged: `1`

| lane | mean judge score | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.250 | - | - |
| `skill_only` | 0.236 | -0.014 | 0 |
| `adapter_only` | 0.650 | +0.400 | 1 |
| `retrieval_only` | 0.043 | -0.207 | 0 |
| `adapter_retrieval` | 0.114 | -0.136 | 0 |
| `full` | 0.336 | +0.086 | 1 |
