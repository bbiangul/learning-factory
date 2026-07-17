# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v24f_role_artifact_repair_69a8`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `1`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.531 | - | - | - | - | - |
| `full_fileaware` | 0.828 | +0.297 | +0.297 | 1/0/0 | 0 | True |
| `memory_fileaware` | 0.922 | +0.391 | +0.391 | 1/0/0 | 0 | True |
| `selective_memory_fileaware` | 0.922 | +0.391 | +0.391 | 1/0/0 | 0 | True |

| task | occupation | base | full_fileaware | memory_fileaware | selective_memory_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---:|---:|---|---|
| `69a8ef86-4e69-4fe2-9168-080f1e978e67` | Sales Managers | 0.531 | 0.828 | 0.922 | 0.922 | full_fileaware +0.297, memory_fileaware +0.391, selective_memory_fileaware +0.391 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
