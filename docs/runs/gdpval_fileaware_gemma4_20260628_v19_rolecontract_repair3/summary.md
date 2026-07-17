# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `3` of `3`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `attachment_artifact` | 0.693 | - | 2 |
| `full_fileaware` | 0.869 | - | 2 |

| task | occupation | requested | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---|
| `a73fbc98-90d4-4134-a54f-2b1d0c838791` | Recreation Workers | xlsx, pdf | 1.000 | 1.000 | attachment_artifact: pdf_artifact_duplicate_content, pdf_artifact_missing_distinct_role_content; full_fileaware: pdf_artifact_missing_distinct_role_content |
| `05389f78-589a-473c-a4ae-67c61050bfca` | Buyers and Purchasing Agents | docx | 0.667 | 0.667 |  |
| `61717508-4df7-41be-bf97-318dfb2475c0` | Customer Service Representatives | pdf | 0.412 | 0.941 | attachment_artifact: pdf_artifact_missing_distinct_role_content; full_fileaware: pdf_artifact_missing_distinct_role_content |
