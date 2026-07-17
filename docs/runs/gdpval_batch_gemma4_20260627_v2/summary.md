# GDPval Factory Batch

Model: `google/gemma-4-E4B-it`
Cases run: `2` of `12`

## Mean Structural Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.125 | - | - |
| `skill_only` | 0.250 | +0.125 | 1 |
| `adapter_only` | 0.125 | +0.000 | 0 |
| `retrieval_only` | 0.250 | +0.125 | 1 |
| `adapter_retrieval` | 0.125 | +0.000 | 0 |
| `full` | 0.800 | +0.675 | 2 |

## Cases

| occupation | task | base | full | full delta |
|---|---|---:|---:|---:|
| Concierges | `f5d428fd-b38e-41f0-8783-35423dab80f6` | 0.000 | 0.600 | +0.600 |
| Concierges | `fccaa4a1-1c39-49ac-b701-55361a19966b` | 0.250 | 1.000 | +0.750 |

## Reading

- `adapter_only` is the weights-only check.
- `retrieval_only` checks source grounding without learned adapter or skill text.
- `full` includes adapter, retrieval, skill text, and real file artifacts requested by the task.
- Treat structural scores as a fast prescreen; 12B rubric judging is the next pass.
