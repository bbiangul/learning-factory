# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.134 | - | 0 |
| `attachment_only` | 0.152 | +0.018 | 0 |
| `attachment_artifact` | 0.909 | +0.775 | 0 |
| `full_fileaware` | 0.927 | +0.793 | 0 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `7b08cd4d-df60-41ae-9102-8aaa49306ba2` | Accountants and Auditors | xlsx | 0.500 | 0.500 | 1.000 | 1.000 |  |
| `17111c03-aac7-45c2-857d-c06d8223d6ad` | Administrative Services Managers | pdf, xlsx | 0.036 | 0.036 | 1.000 | 1.000 |  |
| `c44e9b62-7cd8-4f72-8ad9-f8fbddb94083` | Administrative Services Managers | pdf, docx, xlsx | 0.000 | 0.073 | 0.636 | 0.709 |  |
| `efca245f-c24f-4f75-a9d5-59201330ab7a` | First-Line Supervisors of Production and Operating Workers | xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
