# GDPval Factory Batch

Model: `google/gemma-4-E4B-it`
Cases run: `1` of `1`
Full-lane artifact validation failures: `0`

## Mean Structural Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.000 | - | - |
| `skill_only` | 0.412 | +0.412 | 1 |
| `adapter_only` | 0.294 | +0.294 | 1 |
| `retrieval_only` | 0.294 | +0.294 | 1 |
| `adapter_retrieval` | 0.000 | +0.000 | 0 |
| `full` | 1.000 | +1.000 | 1 |

## Cases

| occupation | task | base | full | full delta |
|---|---|---:|---:|---:|
| Lawyers | `cd9efc18-d14a-4f69-8531-5d178a08084d` | 0.000 | 1.000 | +1.000 |

## Reading

- `adapter_only` is the weights-only check.
- `retrieval_only` checks source grounding without learned adapter or skill text.
- `full` includes retrieval, skill text, and real file artifacts requested by the task.
- If `full_adapter_policy=on`, `full` also includes the LoRA adapter; otherwise the adapter is measured only in adapter lanes.
- Treat structural scores as a fast prescreen; 12B rubric judging is the next pass.
