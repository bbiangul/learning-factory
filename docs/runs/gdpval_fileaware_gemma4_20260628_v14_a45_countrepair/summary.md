# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `1` of `1`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.143 | - | 0 |
| `attachment_only` | 0.143 | +0.000 | 0 |
| `attachment_artifact` | 1.000 | +0.857 | 0 |
| `full_fileaware` | 1.000 | +0.857 | 0 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `a45bc83b-22f9-4def-8d89-9c5661b2b86f` | Computer and Information Systems Managers | docx, pdf | 0.143 | 0.143 | 1.000 | 1.000 |  |
