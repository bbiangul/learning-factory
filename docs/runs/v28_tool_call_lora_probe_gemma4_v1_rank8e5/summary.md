# Tool-Call LoRA Probe

Model: `google/gemma-4-E4B-it`
Held-out cases: `4`

## Mean Scores

| lane | mean | delta vs base_tool | wins vs base_tool |
|---|---:|---:|---:|
| `base_tool` | 0.312 | - | - |
| `source_tool` | 0.688 | +0.376 | 3 |
| `adapter_tool` | 0.291 | -0.021 | 1 |
| `adapter_source_tool` | 0.812 | +0.500 | 4 |

## Cases

| case | base_tool | source_tool | adapter_tool | adapter_source_tool |
|---|---:|---:|---:|---:|
| `holdout_001` | 0.333 | 1.000 | 0.333 | 1.000 |
| `holdout_002` | 0.250 | 0.000 | 0.000 | 0.750 |
| `holdout_003` | 0.333 | 0.750 | 0.333 | 0.500 |
| `holdout_004` | 0.333 | 1.000 | 0.500 | 1.000 |
