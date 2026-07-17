# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `30` of `30`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.177 | - | 0 |
| `attachment_only` | 0.203 | +0.026 | 0 |
| `attachment_artifact` | 0.674 | +0.497 | 3 |
| `full_fileaware` | 0.630 | +0.453 | 3 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `45c6237b-f9c9-4526-9a8d-6a5c404624ec` | First-Line Supervisors of Retail Sales Workers | pdf, xlsx, pptx | 0.000 | 0.160 | 1.000 | 0.840 |  |
| `c3525d4d-2012-45df-853e-2d2a0e902991` | Order Clerks | docx, xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `c44e9b62-7cd8-4f72-8ad9-f8fbddb94083` | Administrative Services Managers | pdf, docx, xlsx | 0.164 | 0.164 | 0.800 | 1.000 |  |
| `a69be28f-9a84-47c9-992e-b90446cdca9d` | Sales Managers | pdf, pptx | 0.000 | 0.432 | 0.477 | 0.477 |  |
| `0ed38524-a4ad-405f-9dee-7b2252659aad` | Customer Service Representatives | pdf, xlsx | 0.061 | 0.000 | 0.939 | 1.000 |  |
| `87da214f-fd92-4c58-9854-f4d0d10adce0` | Customer Service Representatives | pptx | 0.133 | 0.267 | 0.400 | 0.333 |  |
| `85d95ce5-b20c-41e2-834e-e788ce9622b6` | Child, Family, and School Social Workers | pdf, docx | 0.091 | 0.000 | 0.152 | 0.152 | attachment_artifact: pdf_page_count_mismatch; full_fileaware: pdf_page_count_mismatch |
| `c6269101-fdc8-4602-b345-eac7597c0c81` | Industrial Engineers | xlsx, pptx | 0.000 | 0.000 | 0.857 | 0.333 |  |
| `61f546a8-c374-467f-95cc-d0d9b5656eb6` | Counter and Rental Clerks | pdf | 0.100 | 0.100 | 1.000 | 1.000 |  |
| `bb863dd9-31c2-4f64-911a-ce11f457143b` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | docx | 0.000 | 0.000 | 0.000 | 0.000 |  |
| `90edba97-74f0-425a-8ff6-8b93182eb7cb` | Registered Nurses | xlsx | 0.000 | 0.000 | 0.333 | 0.333 |  |
| `1aecc095-4d76-4b89-b752-1a0f870502cd` | First-Line Supervisors of Office and Administrative Support Workers | docx | 0.429 | 0.429 | 1.000 | 1.000 |  |
| `7d7fc9a7-21a7-4b83-906f-416dea5ad04f` | Accountants and Auditors | xlsx | 0.000 | 0.000 | 0.214 | 0.214 |  |
| `61717508-4df7-41be-bf97-318dfb2475c0` | Customer Service Representatives | pdf | 0.529 | 0.059 | 0.941 | 0.941 |  |
| `ec2fccc9-b7f6-4c73-bf51-896fdb433cec` | Editors | docx | 0.000 | 0.000 | 1.000 | 1.000 | attachment_artifact: missing_inline_source_or_image_url; full_fileaware: missing_inline_source_or_image_url |
| `d3d255b2-f5f2-4841-9f62-2083ec9ef3da` | Real Estate Sales Agents | pdf | 0.200 | 0.400 | 1.000 | 1.000 |  |
| `6d2c8e55-fe20-45c6-bdaf-93e676868503` | Medical Secretaries and Administrative Assistants | pdf, xlsx | 0.000 | 0.000 | 0.870 | 0.826 | attachment_artifact: missing_inline_source_or_image_url; full_fileaware: missing_inline_source_or_image_url |
| `c357f0e2-963d-4eb7-a6fa-3078fe55b3ba` | Computer and Information Systems Managers | docx | 0.250 | 0.250 | 0.250 | 0.250 |  |
| `6436ff9e-c5f2-47ba-9aaa-49d89b0594ab` | General and Operations Managers | docx | 0.583 | 0.583 | 0.917 | 0.917 |  |
| `40a8c4b1-b169-4f92-a38b-7f79685037ec` | First-Line Supervisors of Office and Administrative Support Workers | docx | 0.846 | 0.846 | 0.846 | 0.846 |  |
| `fd3ad420-6f7d-43b1-a990-c0c5c047d071` | Real Estate Brokers | pdf, docx | 0.200 | 0.400 | 0.800 | 0.800 |  |
| `552b7dd0-96f4-437c-a749-0691e0e4b381` | Shipping, Receiving, and Inventory Clerks | xlsx, pptx | 0.000 | 0.000 | 1.000 | 0.235 |  |
| `b39a5aa7-cd1b-47ad-b249-90afd22f8f21` | Financial Managers | docx | 0.146 | 0.875 | 0.146 | 0.146 |  |
| `11dcc268-cb07-4d3a-a184-c6d7a19349bc` | Shipping, Receiving, and Inventory Clerks | xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `c9bf9801-9640-45fa-8166-1ab01f2d98e4` | Medical and Health Services Managers | docx | 0.400 | 0.400 | 0.933 | 0.933 |  |
| `90f37ff3-e4ed-4a0b-94bb-bed0f7def1ef` | Real Estate Sales Agents | pdf | 0.444 | 0.000 | 0.778 | 0.778 |  |
| `d4525420-a427-4ef2-b4e9-2dcc2d31b3b6` | First-Line Supervisors of Retail Sales Workers | docx | 0.000 | 0.000 | 0.000 | 0.000 |  |
| `b5d2e6f1-62a2-433a-bcdd-95b260cdd860` | Order Clerks | xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `327fbc21-7d26-4964-bf7c-f4f41e55c54d` | First-Line Supervisors of Non-Retail Sales Workers | docx | 0.000 | 0.000 | 0.091 | 0.091 |  |
| `be830ca0-b352-4658-a5bd-57139d6780ba` | Industrial Engineers | pptx | 0.733 | 0.733 | 0.467 | 0.467 |  |
