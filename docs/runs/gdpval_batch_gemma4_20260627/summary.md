# GDPval Factory Batch

Model: `google/gemma-4-E4B-it`
Cases run: `2` of `12`

## Mean Structural Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.250 | - | - |
| `skill_only` | 0.500 | +0.250 | 1 |
| `adapter_only` | 0.250 | +0.000 | 0 |
| `retrieval_only` | 0.250 | +0.000 | 0 |
| `adapter_retrieval` | 0.500 | +0.250 | 1 |
| `full` | 0.500 | +0.250 | 1 |

## Cases

| occupation | task | base | full | full delta |
|---|---|---:|---:|---:|
| Concierges | `f5d428fd-b38e-41f0-8783-35423dab80f6` | 0.000 | 0.000 | +0.000 |
| Concierges | `fccaa4a1-1c39-49ac-b701-55361a19966b` | 0.500 | 1.000 | +0.500 |

## Reading

- `adapter_only` is the weights-only check.
- `retrieval_only` checks source grounding without learned adapter or skill text.
- `full` includes adapter, retrieval, skill text, and a real `.docx` tool artifact.
- Treat structural scores as a fast prescreen; 12B rubric judging is the next pass.
