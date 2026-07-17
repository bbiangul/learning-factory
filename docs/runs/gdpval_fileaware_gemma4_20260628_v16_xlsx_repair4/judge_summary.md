# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v16_xlsx_repair4`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `4`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.172 | - | - | - | - | - |
| `attachment_artifact` | 0.448 | +0.275 | +0.272 | 3/0/1 | 0 | True |
| `attachment_only` | 0.358 | +0.185 | +0.191 | 3/0/1 | 0 | True |
| `full_fileaware` | 0.420 | +0.248 | +0.247 | 4/0/0 | 0 | True |

| task | occupation | base | attachment_artifact | attachment_only | full_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---:|---:|---|---|
| `7b08cd4d-df60-41ae-9102-8aaa49306ba2` | Accountants and Auditors | 0.000 | 0.348 | 0.360 | 0.169 | attachment_only +0.360, attachment_artifact +0.348, full_fileaware +0.169 | attachment_artifact=True, full_fileaware=True |
| `17111c03-aac7-45c2-857d-c06d8223d6ad` | Administrative Services Managers | 0.689 | 0.885 | 0.836 | 0.918 | attachment_only +0.147, attachment_artifact +0.196, full_fileaware +0.229 | attachment_artifact=True, full_fileaware=True |
| `c44e9b62-7cd8-4f72-8ad9-f8fbddb94083` | Administrative Services Managers | 0.000 | 0.557 | 0.000 | 0.328 | attachment_only +0.000, attachment_artifact +0.557, full_fileaware +0.328 | attachment_artifact=True, full_fileaware=True |
| `efca245f-c24f-4f75-a9d5-59201330ab7a` | First-Line Supervisors of Production and Operating Workers | 0.000 | 0.000 | 0.235 | 0.265 | attachment_only +0.235, attachment_artifact +0.000, full_fileaware +0.265 | attachment_artifact=True, full_fileaware=True |
