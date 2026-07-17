# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `3` of `30`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.139 | - | 0 |
| `attachment_only` | 0.361 | +0.222 | 0 |
| `attachment_artifact` | 0.917 | +0.778 | 1 |
| `full_fileaware` | 0.917 | +0.778 | 1 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `3c19c6d1-672c-467a-8437-6fe21afb8eae` | Project Management Specialists | docx, xlsx, pptx | 0.167 | 0.833 | 1.000 | 1.000 |  |
| `788d2bc6-82df-4dc7-8467-a0f31405dc14` | Sales Managers | pdf, docx, pptx | 0.250 | 0.250 | 0.750 | 0.750 | attachment_artifact: missing_inline_source_or_image_url; full_fileaware: missing_inline_source_or_image_url |
| `fe0d3941-e32c-4bf1-a643-b566d2b4cb3c` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | pdf, pptx | 0.000 | 0.000 | 1.000 | 1.000 |  |
