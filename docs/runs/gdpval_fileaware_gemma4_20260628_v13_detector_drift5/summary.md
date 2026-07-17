# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `5` of `5`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.050 | - | 0 |
| `attachment_only` | 0.162 | +0.112 | 0 |
| `attachment_artifact` | 0.924 | +0.874 | 0 |
| `full_fileaware` | 0.944 | +0.894 | 0 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `a45bc83b-22f9-4def-8d89-9c5661b2b86f` | Computer and Information Systems Managers | docx, pdf | 0.143 | 0.143 | 1.000 | 1.000 |  |
| `aa071045-bcb0-4164-bb85-97245d56287e` | Counter and Rental Clerks | docx, xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `1137e2bb-bdf9-4876-b572-f29b7de5e595` | Order Clerks | xlsx, docx | 0.000 | 0.000 | 0.833 | 1.000 |  |
| `46fc494e-a24f-45ce-b099-851d5c181fd4` | Mechanical Engineers | pdf | 0.067 | 0.667 | 0.867 | 0.800 |  |
| `4c18ebae-dfaa-4b76-b10c-61fcdf26734c` | Compliance Officers | xlsx, docx | 0.040 | 0.000 | 0.920 | 0.920 |  |
