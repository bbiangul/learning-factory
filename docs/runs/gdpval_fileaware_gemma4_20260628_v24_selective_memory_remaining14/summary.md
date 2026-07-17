# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `14` of `14`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.277 | - | 0 |
| `full_fileaware` | 0.816 | +0.538 | 5 |
| `memory_fileaware` | 0.766 | +0.489 | 5 |
| `selective_memory_fileaware` | 0.816 | +0.538 | 5 |

| task | occupation | requested | base structural | full_fileaware structural | memory_fileaware structural | selective_memory_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `76d10872-9ffa-4ede-83ee-e0f1ec5e2b8d` | Child, Family, and School Social Workers | pdf | 0.000 | 1.000 | 1.000 | 1.000 |  |
| `b7a5912e-0e63-41f5-8c22-9cdb8f46ab01` | Counter and Rental Clerks | xlsx | 0.000 | 1.000 | 1.000 | 1.000 | full_fileaware: xlsx_artifact_duplicate_content; memory_fileaware: xlsx_artifact_duplicate_content; selective_memory_fileaware: xlsx_artifact_duplicate_content |
| `4520f882-715a-482d-8e87-1cb3cbdfe975` | Financial Managers | xlsx | 0.810 | 0.905 | 0.905 | 0.905 |  |
| `1aecc095-4d76-4b89-b752-1a0f870502cd` | First-Line Supervisors of Office and Administrative Support Workers | docx | 0.429 | 1.000 | 1.000 | 1.000 |  |
| `9e39df84-ac57-4c9b-a2e3-12b8abf2c797` | First-Line Supervisors of Production and Operating Workers | xlsx | 0.565 | 0.739 | 0.739 | 0.739 | full_fileaware: xlsx_artifact_duplicate_content; memory_fileaware: xlsx_artifact_duplicate_content; selective_memory_fileaware: xlsx_artifact_duplicate_content |
| `1752cb53-5983-46b6-92ee-58ac85a11283` | First-Line Supervisors of Production and Operating Workers | xlsx | 0.000 | 1.000 | 1.000 | 1.000 | full_fileaware: xlsx_artifact_duplicate_content; memory_fileaware: xlsx_artifact_duplicate_content; selective_memory_fileaware: xlsx_artifact_duplicate_content |
| `d4525420-a427-4ef2-b4e9-2dcc2d31b3b6` | First-Line Supervisors of Retail Sales Workers | docx | 0.000 | 0.000 | 0.000 | 0.000 |  |
| `a079d38f-c529-436a-beca-3e291f9e62a3` | Producers and Directors | xlsx | 0.000 | 0.111 | 0.111 | 0.111 |  |
| `0419f1c3-d669-45d0-81cd-f4d5923b06a5` | Property, Real Estate, and Community Association Managers | docx | 0.690 | 0.862 | 0.172 | 0.862 |  |
| `fd3ad420-6f7d-43b1-a990-c0c5c047d071` | Real Estate Brokers | pdf | 0.400 | 0.800 | 0.800 | 0.800 | full_fileaware: pdf_artifact_duplicate_content; memory_fileaware: pdf_artifact_duplicate_content; selective_memory_fileaware: pdf_artifact_duplicate_content |
| `6074bba3-7e3a-4b1c-b8c6-a15bb6695c3b` | Real Estate Brokers | pdf | 0.000 | 1.000 | 1.000 | 1.000 |  |
| `69a8ef86-4e69-4fe2-9168-080f1e978e67` | Sales Managers | docx | 0.333 | 1.000 | 1.000 | 1.000 | full_fileaware: docx_artifact_duplicate_content; memory_fileaware: docx_artifact_duplicate_content; selective_memory_fileaware: docx_artifact_duplicate_content |
| `7ed932dd-244f-4d61-bf02-1bc3bab1af14` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | xlsx | 0.654 | 1.000 | 1.000 | 1.000 |  |
| `11dcc268-cb07-4d3a-a184-c6d7a19349bc` | Shipping, Receiving, and Inventory Clerks | xlsx | 0.000 | 1.000 | 1.000 | 1.000 |  |
