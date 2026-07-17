# V23 Revalidation After Count Parser Hardening

Recomputed artifact validation after count parser learned number-word and presentation-with-N-slides forms.

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.280 | - | - |
| `full_fileaware` | 0.777 | +0.497 | 2 |
| `memory_fileaware` | 0.765 | +0.485 | 0 |

| task | requested | full issues | memory issues | full inspected | memory inspected |
|---|---|---|---|---|---|
| `2ea2e5b5` | xlsx, pptx | pptx_slide_count_mismatch |  | xlsx:47 cells, pptx:6 slides | xlsx:64 cells, pptx:5 slides |
| `4c4dc603` | pdf | pdf_page_count_mismatch |  | pdf:2 pages | pdf:3 pages |
| `74ed1dc7` | docx |  |  | docx | docx |
| `b5d2e6f1` | xlsx |  |  | xlsx:143 cells | xlsx:218 cells |
| `19403010` | xlsx |  |  | xlsx:97 cells | xlsx:100 cells |
| `3a4c347c` | docx |  |  | docx | docx |
| `6974adea` | docx |  |  | docx | docx |
| `b78fd844` | pdf |  |  | pdf:3 pages | pdf:3 pages |
| `8c8fc328` | docx |  |  | docx | docx |
| `b39a5aa7` | xlsx |  |  | xlsx:152 cells | xlsx:145 cells |
| `d7cfae6f` | xlsx |  |  | xlsx:202 cells | xlsx:191 cells |
| `24d1e93f` | xlsx |  |  | xlsx:126 cells | xlsx:64 cells |
