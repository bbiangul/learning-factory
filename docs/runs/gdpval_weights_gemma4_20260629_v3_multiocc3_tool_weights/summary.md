# GDPval Factory Batch

Model: `google/gemma-4-E4B-it`
Cases run: `3` of `3`
Artifact validation failures: `tools_only`=1, `adapter_tools`=1, `full`=1

## Mean Structural Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.083 | - | - |
| `tools_only` | 0.363 | +0.280 | 2 |
| `skill_only` | 0.083 | +0.000 | 0 |
| `adapter_only` | 0.083 | +0.000 | 0 |
| `adapter_tools` | 0.446 | +0.363 | 2 |
| `retrieval_only` | 0.181 | +0.098 | 1 |
| `adapter_retrieval` | 0.083 | +0.000 | 0 |
| `full` | 0.667 | +0.584 | 2 |
| `full_with_adapter` | 0.446 | +0.363 | 2 |

## Cases

| occupation | task | base | tools | adapter | adapter+tools | full | full+adapter |
|---|---|---:|---:|---:|---:|---:|---:|
| Lawyers | `cd9efc18-d14a-4f69-8531-5d178a08084d` | 0.000 | 0.588 | 0.000 | 0.588 | 1.000 | 0.588 |
| Concierges | `fccaa4a1-1c39-49ac-b701-55361a19966b` | 0.250 | 0.500 | 0.250 | 0.750 | 1.000 | 0.750 |
| Software Developers | `854f3814-681c-4950-91ac-55b0db0e3781` | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

## Reading

- `tools_only` is the raw model output passed through artifact/file tools.
- `adapter_only` is the weights-only check.
- `adapter_tools` checks learned weights with artifact/file tools but without skill text or retrieval.
- `retrieval_only` checks source grounding without learned adapter or skill text.
- `full` includes retrieval, skill text, and real file artifacts requested by the task.
- `full_with_adapter` adds the LoRA adapter to the same full-factory surface.
- If `full_adapter_policy=on`, legacy `full` also includes the LoRA adapter; otherwise adapter impact is isolated in adapter lanes and `full_with_adapter`.
- Treat structural scores as a fast prescreen; 12B rubric judging is the next pass.
