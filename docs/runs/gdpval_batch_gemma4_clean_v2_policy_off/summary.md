# GDPval Factory Batch

Model: `google/gemma-4-E4B-it`
Cases run: `12` of `12`
Full-lane artifact validation failures: `4`

## Mean Structural Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.111 | - | - |
| `skill_only` | 0.205 | +0.094 | 4 |
| `adapter_only` | 0.269 | +0.158 | 4 |
| `retrieval_only` | 0.197 | +0.086 | 3 |
| `adapter_retrieval` | 0.171 | +0.060 | 2 |
| `full` | 0.457 | +0.346 | 7 |

## Cases

| occupation | task | base | full | full delta |
|---|---|---:|---:|---:|
| First-Line Supervisors of Police and Detectives | `a95a5829-34bb-40f3-993b-558aed6dcdef` | 0.200 | 0.600 | +0.400 |
| First-Line Supervisors of Police and Detectives | `eb54f575-93f9-408b-b9e0-f1208a0b6759` | 0.333 | 0.333 | +0.000 |
| General and Operations Managers | `4d61a19a-8438-4d4c-9fc2-cf167e36dcd6` | 0.077 | 1.000 | +0.923 |
| General and Operations Managers | `8f9e8bcd-6102-40da-ab76-23f51d8b21fa` | 0.000 | 0.857 | +0.857 |
| Lawyers | `aad21e4c-1d43-45fc-899a-97754a1b1b63` | 0.143 | 0.857 | +0.714 |
| Lawyers | `cd9efc18-d14a-4f69-8531-5d178a08084d` | 0.412 | 0.294 | -0.118 |
| Nurse Practitioners | `1b9ec237-bf9c-41f9-8fa9-0e685fcd93c6` | 0.000 | 0.750 | +0.750 |
| Nurse Practitioners | `772e7524-174e-4c88-957e-6e510b61ea69` | 0.000 | 0.000 | +0.000 |
| Personal Financial Advisors | `9a0d8d36-6233-4c76-9107-0d1f783c7340` | 0.000 | 0.500 | +0.500 |
| Personal Financial Advisors | `feb5eefc-39f1-4451-9ef9-bffe011b71dd` | 0.161 | 0.290 | +0.129 |
| Software Developers | `7de33b48-5163-4f50-b5f3-8deea8185e57` | 0.000 | 0.000 | +0.000 |
| Software Developers | `854f3814-681c-4950-91ac-55b0db0e3781` | 0.000 | 0.000 | +0.000 |

## Reading

- `adapter_only` is the weights-only check.
- `retrieval_only` checks source grounding without learned adapter or skill text.
- `full` includes retrieval, skill text, and real file artifacts requested by the task.
- If `full_adapter_policy=on`, `full` also includes the LoRA adapter; otherwise the adapter is measured only in adapter lanes.
- Treat structural scores as a fast prescreen; 12B rubric judging is the next pass.
