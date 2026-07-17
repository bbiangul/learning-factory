# Tool-Call LoRA Probe

Model: `google/gemma-4-E4B-it`
Held-out cases: `4`

## Mean Scores

| lane | mean | delta vs base_tool | wins vs base_tool |
|---|---:|---:|---:|
| `base_tool` | 0.333 | - | - |
| `source_tool` | 0.500 | +0.167 | 3 |
| `adapter_tool` | 0.625 | +0.292 | 3 |
| `adapter_source_tool` | 1.000 | +0.667 | 4 |

## Cases

| case | base_tool | source_tool | adapter_tool | adapter_source_tool |
|---|---:|---:|---:|---:|
| `holdout_001` | 0.000 | 0.250 | 1.000 | 1.000 |
| `holdout_002` | 0.417 | 0.500 | 0.500 | 1.000 |
| `holdout_003` | 0.333 | 0.750 | 0.500 | 1.000 |
| `holdout_004` | 0.583 | 0.500 | 0.500 | 1.000 |
