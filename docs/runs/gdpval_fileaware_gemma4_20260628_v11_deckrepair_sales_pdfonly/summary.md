# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `1` of `1`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.250 | - | 0 |
| `attachment_only` | 0.250 | +0.000 | 0 |
| `attachment_artifact` | 1.000 | +0.750 | 0 |
| `full_fileaware` | 1.000 | +0.750 | 0 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `788d2bc6-82df-4dc7-8467-a0f31405dc14` | Sales Managers | pdf | 0.250 | 0.250 | 1.000 | 1.000 |  |
