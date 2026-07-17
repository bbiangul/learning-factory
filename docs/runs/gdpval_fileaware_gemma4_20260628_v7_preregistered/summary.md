# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `2` of `30`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.000 | - | 0 |
| `attachment_only` | 0.000 | +0.000 | 0 |
| `attachment_artifact` | 0.805 | +0.805 | 0 |
| `full_fileaware` | 0.834 | +0.834 | 0 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `b1a79ce1-86b0-41fb-97dc-9206dfd7b044` | Producers and Directors | png | 0.000 | 0.000 | 0.944 | 1.000 |  |
| `84322284-5c2c-4873-b507-b147449d209d` | Private Detectives and Investigators | pdf | 0.000 | 0.000 | 0.667 | 0.667 |  |
