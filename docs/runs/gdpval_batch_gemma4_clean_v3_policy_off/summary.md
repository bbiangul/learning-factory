# GDPval Factory Batch

Model: `google/gemma-4-E4B-it`
Cases run: `14` of `14`
Full-lane artifact validation failures: `6`

## Mean Structural Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.244 | - | - |
| `skill_only` | 0.200 | -0.044 | 2 |
| `adapter_only` | 0.173 | -0.071 | 1 |
| `retrieval_only` | 0.201 | -0.043 | 2 |
| `adapter_retrieval` | 0.166 | -0.078 | 0 |
| `full` | 0.790 | +0.546 | 13 |

## Cases

| occupation | task | base | full | full delta |
|---|---|---:|---:|---:|
| Buyers and Purchasing Agents | `1b1ade2d-f9f6-4a04-baa5-aa15012b53be` | 0.000 | 0.667 | +0.667 |
| Buyers and Purchasing Agents | `93b336f3-61f3-4287-86d2-87445e1e0f90` | 0.889 | 0.833 | -0.056 |
| Child, Family, and School Social Workers | `a74ead3b-f67d-4b1c-9116-f6bb81b29d4f` | 0.000 | 0.222 | +0.222 |
| Child, Family, and School Social Workers | `bbe0a93b-ebf0-40b0-98dc-8d9243099034` | 0.885 | 1.000 | +0.115 |
| Compliance Officers | `36d567ba-e205-4313-9756-931c6e4691fe` | 0.917 | 1.000 | +0.083 |
| Compliance Officers | `7bbfcfe9-132d-4194-82bb-d6f29d001b01` | 0.000 | 0.800 | +0.800 |
| News Analysts, Reporters, and Journalists | `60221cd0-686e-4a08-985e-d9bb2fa18501` | 0.000 | 1.000 | +1.000 |
| News Analysts, Reporters, and Journalists | `ef8719da-18e5-4bfe-b986-399652d77376` | 0.000 | 0.500 | +0.500 |
| Pharmacists | `8384083a-c31b-4194-80ba-4d335a444918` | 0.000 | 1.000 | +1.000 |
| Pharmacists | `91060ff0-3eb5-4ddf-9edb-f6758b95499e` | 0.000 | 1.000 | +1.000 |
| Recreation Workers | `403b9234-6299-4b5f-a106-70c1bc11ec4c` | 0.375 | 1.000 | +0.625 |
| Recreation Workers | `650adcb1-ed19-4f88-8117-77640f7b94b6` | 0.143 | 1.000 | +0.857 |
| Registered Nurses | `116e791e-890c-42b1-ba90-1db02e8bfd45` | 0.000 | 0.444 | +0.444 |
| Registered Nurses | `dd724c67-8118-4b99-ab50-4761af705c3b` | 0.200 | 0.600 | +0.400 |

## Reading

- `adapter_only` is the weights-only check.
- `retrieval_only` checks source grounding without learned adapter or skill text.
- `full` includes retrieval, skill text, and real file artifacts requested by the task.
- If `full_adapter_policy=on`, `full` also includes the LoRA adapter; otherwise the adapter is measured only in adapter lanes.
- Treat structural scores as a fast prescreen; 12B rubric judging is the next pass.
