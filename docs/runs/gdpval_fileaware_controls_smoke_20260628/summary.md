# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `1` of `1`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.000 | - | 0 |
| `attachment_only` | 0.787 | +0.787 | 0 |
| `attachment_artifact` | 0.967 | +0.967 | 0 |
| `full_fileaware` | 0.967 | +0.967 | 0 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `f841ddcf-2a28-4f6d-bac3-61b607219d3e` | Order Clerks | xlsx | 0.000 | 0.787 | 0.967 | 0.967 |  |
