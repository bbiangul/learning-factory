# Tool-Call LoRA Probe

Model: `google/gemma-4-E4B-it`
Held-out cases: `1`

## Mean Scores

| lane | mean | delta vs base_tool | wins vs base_tool |
|---|---:|---:|---:|
| `base_tool` | 0.000 | - | - |
| `source_tool` | 1.000 | +1.000 | 1 |
| `adapter_tool` | 0.333 | +0.333 | 1 |
| `adapter_source_tool` | 1.000 | +1.000 | 1 |

## Cases

| case | base_tool | source_tool | adapter_tool | adapter_source_tool |
|---|---:|---:|---:|---:|
| `holdout_001` | 0.000 | 1.000 | 0.333 | 1.000 |
