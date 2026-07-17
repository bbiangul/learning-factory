# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `1` of `1`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.333 | - | 0 |
| `full_fileaware` | 1.000 | +0.667 | 1 |
| `memory_fileaware` | 1.000 | +0.667 | 1 |
| `selective_memory_fileaware` | 1.000 | +0.667 | 1 |

| task | occupation | requested | base structural | full_fileaware structural | memory_fileaware structural | selective_memory_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `69a8ef86-4e69-4fe2-9168-080f1e978e67` | Sales Managers | docx | 0.333 | 1.000 | 1.000 | 1.000 | full_fileaware: docx_artifact_missing_distinct_role_content, docx_artifact_too_thin; memory_fileaware: docx_artifact_missing_distinct_role_content; selective_memory_fileaware: docx_artifact_missing_distinct_role_content, docx_artifact_too_thin |
