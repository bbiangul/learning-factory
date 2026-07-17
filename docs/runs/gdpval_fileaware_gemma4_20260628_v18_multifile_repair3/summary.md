# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `1` of `3`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `attachment_artifact` | 1.000 | - | 0 |
| `full_fileaware` | 1.000 | - | 1 |

| task | occupation | requested | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---|
| `a73fbc98-90d4-4134-a54f-2b1d0c838791` | Recreation Workers | xlsx, pdf | 1.000 | 1.000 | full_fileaware: pdf_artifact_duplicate_content |
