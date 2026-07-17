# GDPval Factory Batch

Model: `google/gemma-4-E4B-it`
Cases run: `10` of `10`
Full-lane artifact validation failures: `2`

## Mean Structural Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.114 | - | - |
| `skill_only` | 0.090 | -0.024 | 1 |
| `adapter_only` | 0.112 | -0.002 | 2 |
| `retrieval_only` | 0.059 | -0.055 | 0 |
| `adapter_retrieval` | 0.103 | -0.011 | 0 |
| `full` | 0.774 | +0.660 | 9 |

## Cases

| occupation | task | base | full | full delta |
|---|---|---:|---:|---:|
| Audio and Video Technicians | `f9a1c16c-53fd-4c8f-88cc-5c325ec2f0bb` | 0.000 | 1.000 | +1.000 |
| Computer and Information Systems Managers | `cebf301e-5ea7-41ae-b117-ad8f43e7ac22` | 0.200 | 1.000 | +0.800 |
| First-Line Supervisors of Non-Retail Sales Workers | `ec591973-04d5-48c0-981c-1ab2fcec2dc1` | 0.333 | 0.556 | +0.223 |
| Industrial Engineers | `8a7b6fca-60cc-4ae3-b649-971753cbf8b9` | 0.000 | 0.750 | +0.750 |
| Medical Secretaries and Administrative Assistants | `f1be6436-ffff-4fee-9e66-d550291a1735` | 0.000 | 1.000 | +1.000 |
| Medical and Health Services Managers | `81db15ff-ceea-4f63-a1cd-06dc88114709` | 0.000 | 1.000 | +1.000 |
| Private Detectives and Investigators | `f9f82549-fdde-4462-aff8-e70fba5b8c66` | 0.000 | 1.000 | +1.000 |
| Real Estate Brokers | `46bc7238-3501-4839-b989-e2bd47853676` | 0.167 | 0.833 | +0.666 |
| Securities, Commodities, and Financial Services Sales Agents | `9efbcd35-186d-49b6-ac24-28ee2bc9a263` | 0.000 | 0.600 | +0.600 |
| Shipping, Receiving, and Inventory Clerks | `a4a9195c-5ebe-4b8d-a0c2-4a6b7a49da8b` | 0.444 | 0.000 | -0.444 |

## Reading

- `adapter_only` is the weights-only check.
- `retrieval_only` checks source grounding without learned adapter or skill text.
- `full` includes retrieval, skill text, and real file artifacts requested by the task.
- If `full_adapter_policy=on`, `full` also includes the LoRA adapter; otherwise the adapter is measured only in adapter lanes.
- Treat structural scores as a fast prescreen; 12B rubric judging is the next pass.
