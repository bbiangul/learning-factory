# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `3` of `3`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.139 | - | 0 |
| `attachment_only` | 0.361 | +0.222 | 0 |
| `attachment_artifact` | 0.739 | +0.600 | 1 |
| `full_fileaware` | 0.769 | +0.630 | 1 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `788d2bc6-82df-4dc7-8467-a0f31405dc14` | Sales Managers | pdf, pptx | 0.250 | 0.250 | 1.000 | 1.000 | attachment_artifact: pdf_slide_page_count_mismatch; full_fileaware: pdf_slide_page_count_mismatch |
| `3c19c6d1-672c-467a-8437-6fe21afb8eae` | Project Management Specialists | pptx | 0.167 | 0.833 | 0.333 | 1.000 |  |
| `c657103b-b348-4496-a848-b2b7165d28b2` | Personal Financial Advisors | xlsx, pptx | 0.000 | 0.000 | 0.885 | 0.308 |  |
