# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v17_consolidated_strict`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `3`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.355 | - | - | - | - | - |
| `attachment_artifact` | 0.537 | +0.182 | +0.247 | 2/0/1 | 0 | True |
| `attachment_only` | 0.198 | -0.157 | -0.211 | 1/2/0 | 0 | False |
| `full_fileaware` | 0.481 | +0.126 | +0.108 | 2/1/0 | 0 | False |

| task | occupation | base | attachment_artifact | attachment_only | full_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---:|---:|---|---|
| `58ac1cc5-5754-4580-8c9c-8c67e1a9d619` | Project Management Specialists | 0.645 | 0.684 | 0.434 | 0.539 | attachment_only -0.211, attachment_artifact +0.039, full_fileaware -0.106 | attachment_artifact=True, full_fileaware=True |
| `a69be28f-9a84-47c9-992e-b90446cdca9d` | Sales Managers | 0.050 | 0.297 | 0.139 | 0.426 | attachment_only +0.089, attachment_artifact +0.247, full_fileaware +0.376 | attachment_artifact=True, full_fileaware=True |
| `45c6237b-f9c9-4526-9a8d-6a5c404624ec` | First-Line Supervisors of Retail Sales Workers | 0.370 | 0.630 | 0.022 | 0.478 | attachment_only -0.348, attachment_artifact +0.260, full_fileaware +0.108 | attachment_artifact=True, full_fileaware=True |
