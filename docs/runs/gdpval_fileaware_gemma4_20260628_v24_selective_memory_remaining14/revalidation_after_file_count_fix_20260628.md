# V24 Revalidation After File-Count Fix

Recomputed artifact validation after same-format file-count false-positive fix.

| lane | structural mean | delta vs base | artifact failures | artifact gate |
|---|---:|---:|---:|---|
| `base` | 0.277 | - | - | - |
| `full_fileaware` | 0.816 | +0.538 | 1 | False |
| `memory_fileaware` | 0.766 | +0.489 | 1 | False |
| `selective_memory_fileaware` | 0.816 | +0.538 | 1 | False |

| task | requested | full issues | blanket-memory issues | selective-memory issues |
|---|---|---|---|---|
| `76d10872` | pdf |  |  |  |
| `b7a5912e` | xlsx |  |  |  |
| `4520f882` | xlsx |  |  |  |
| `1aecc095` | docx |  |  |  |
| `9e39df84` | xlsx |  |  |  |
| `1752cb53` | xlsx |  |  |  |
| `d4525420` | docx |  |  |  |
| `a079d38f` | xlsx |  |  |  |
| `0419f1c3` | docx |  |  |  |
| `fd3ad420` | pdf |  |  |  |
| `6074bba3` | pdf |  |  |  |
| `69a8ef86` | docx | docx_artifact_duplicate_content | docx_artifact_duplicate_content | docx_artifact_duplicate_content |
| `7ed932dd` | xlsx |  |  |  |
| `11dcc268` | xlsx |  |  |  |
