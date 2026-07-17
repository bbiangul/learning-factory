# GDPval Factory Batch

Model: `google/gemma-4-E4B-it`
Cases run: `1` of `3`
Artifact validation failures: `none`

## Mean Structural Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.000 | - | - |
| `skill_only` | 0.412 | +0.412 | 1 |
| `adapter_only` | 0.294 | +0.294 | 1 |
| `retrieval_only` | 0.294 | +0.294 | 1 |
| `adapter_retrieval` | 0.000 | +0.000 | 0 |
| `full` | 1.000 | +1.000 | 1 |
| `full_with_adapter` | 0.588 | +0.588 | 1 |

## Cases

| occupation | task | base | full | full delta | full+adapter | full+adapter delta |
|---|---|---:|---:|---:|---:|---:|
| Lawyers | `cd9efc18-d14a-4f69-8531-5d178a08084d` | 0.000 | 1.000 | +1.000 | 0.588 | +0.588 |

## Reading

- `adapter_only` is the weights-only check.
- `retrieval_only` checks source grounding without learned adapter or skill text.
- `full` includes retrieval, skill text, and real file artifacts requested by the task.
- `full_with_adapter` adds the LoRA adapter to the same full-factory surface.
- If `full_adapter_policy=on`, legacy `full` also includes the LoRA adapter; otherwise adapter impact is isolated in adapter lanes and `full_with_adapter`.
- Treat structural scores as a fast prescreen; 12B rubric judging is the next pass.
