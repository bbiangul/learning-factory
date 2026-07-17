# GDPval Factory Batch

Model: `google/gemma-4-E4B-it`
Cases run: `2` of `12`

## Mean Structural Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.062 | - | - |
| `skill_only` | 0.143 | +0.081 | 1 |
| `adapter_only` | 0.205 | +0.143 | 1 |
| `retrieval_only` | 0.205 | +0.143 | 1 |
| `adapter_retrieval` | 0.062 | +0.000 | 0 |
| `full` | 0.500 | +0.438 | 1 |

## Cases

| occupation | task | base | full | full delta |
|---|---|---:|---:|---:|
| Financial and Investment Analysts | `c7d83f01-2874-4876-b7fd-52582ec99e1a` | 0.125 | 0.000 | -0.125 |
| Financial and Investment Analysts | `e21cd746-404d-4602-b9d2-01d2812c5b87` | 0.000 | 1.000 | +1.000 |

## Reading

- `adapter_only` is the weights-only check.
- `retrieval_only` checks source grounding without learned adapter or skill text.
- `full` includes adapter, retrieval, skill text, and real file artifacts requested by the task.
- Treat structural scores as a fast prescreen; 12B rubric judging is the next pass.
