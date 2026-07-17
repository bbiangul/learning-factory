# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `2` of `30`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.185 | - | 0 |
| `attachment_only` | 0.463 | +0.278 | 0 |
| `attachment_artifact` | 0.933 | +0.748 | 1 |
| `full_fileaware` | 0.734 | +0.548 | 1 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `be830ca0-b352-4658-a5bd-57139d6780ba` | Industrial Engineers | pptx | 0.333 | 0.333 | 0.867 | 0.467 |  |
| `cecac8f9-8203-4ebd-ad49-54436a8c4171` | First-Line Supervisors of Retail Sales Workers | pdf | 0.037 | 0.593 | 1.000 | 1.000 | attachment_artifact: missing_inline_source_or_image_url; full_fileaware: missing_inline_source_or_image_url |
