# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v14_a45_countrepair`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `1`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.460 | - | - | - | - | - |
| `attachment_artifact` | 0.667 | +0.207 | +0.207 | 1/0/0 | 0 | True |
| `attachment_only` | 0.437 | -0.023 | -0.023 | 0/0/1 | 0 | False |
| `full_fileaware` | 0.793 | +0.333 | +0.333 | 1/0/0 | 0 | True |

| task | occupation | base | attachment_artifact | attachment_only | full_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---:|---:|---|---|
| `a45bc83b-22f9-4def-8d89-9c5661b2b86f` | Computer and Information Systems Managers | 0.460 | 0.667 | 0.437 | 0.793 | attachment_only -0.023, attachment_artifact +0.207, full_fileaware +0.333 | attachment_artifact=True, full_fileaware=True |
