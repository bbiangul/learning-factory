# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `30` of `30`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.238 | - | 0 |
| `full_fileaware` | 0.790 | +0.552 | 2 |

| task | occupation | requested | base structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---|
| `ed2bc14c-99ac-4a2a-8467-482a1a5d67f3` | Property, Real Estate, and Community Association Managers | docx, xlsx | 0.600 | 1.000 |  |
| `0ed38524-a4ad-405f-9dee-7b2252659aad` | Customer Service Representatives | pdf, xlsx | 0.061 | 0.939 |  |
| `3c19c6d1-672c-467a-8437-6fe21afb8eae` | Project Management Specialists | pptx | 0.833 | 1.000 | full_fileaware: pptx_slide_count_mismatch |
| `c6269101-fdc8-4602-b345-eac7597c0c81` | Industrial Engineers | xlsx, pptx | 0.000 | 0.857 |  |
| `cecac8f9-8203-4ebd-ad49-54436a8c4171` | First-Line Supervisors of Retail Sales Workers | pdf | 0.037 | 0.963 |  |
| `7151c60a-d4cb-4fc4-8169-3d4cb446e6b9` | Registered Nurses | docx | 0.600 | 0.933 |  |
| `40a8c4b1-b169-4f92-a38b-7f79685037ec` | First-Line Supervisors of Office and Administrative Support Workers | xlsx | 0.846 | 1.000 |  |
| `4de6a529-4f61-41a1-b2dc-64951ba03457` | Securities, Commodities, and Financial Services Sales Agents | pdf | 0.000 | 1.000 |  |
| `211d0093-2c64-4bd0-828c-0201f18924e7` | First-Line Supervisors of Retail Sales Workers | pdf | 0.000 | 1.000 |  |
| `c357f0e2-963d-4eb7-a6fa-3078fe55b3ba` | Computer and Information Systems Managers | xlsx | 0.250 | 1.000 |  |
| `83d10b06-26d1-4636-a32c-23f92c57f30b` | Accountants and Auditors | xlsx | 0.000 | 1.000 |  |
| `84322284-5c2c-4873-b507-b147449d209d` | Private Detectives and Investigators | pdf | 0.000 | 0.667 |  |
| `1e5a1d7f-12c1-48c6-afd9-82257b3f2409` | Property, Real Estate, and Community Association Managers | docx | 0.500 | 1.000 |  |
| `ffed32d8-d192-4e3f-8cd4-eda5a730aec3` | Pharmacists | pdf | 0.000 | 1.000 |  |
| `e14e32ba-d310-4d45-9b8a-6d73d0ece1ae` | Producers and Directors | docx | 0.000 | 0.538 |  |
| `90edba97-74f0-425a-8ff6-8b93182eb7cb` | Registered Nurses | xlsx | 0.000 | 0.333 |  |
| `55ddb773-23a4-454c-8704-d432fe1b99d9` | Property, Real Estate, and Community Association Managers | pdf | 0.000 | 0.182 |  |
| `8077e700-2b31-402d-bd09-df4d33c39653` | Mechanical Engineers | pdf | 0.190 | 0.238 |  |
| `85d95ce5-b20c-41e2-834e-e788ce9622b6` | Child, Family, and School Social Workers | pdf | 0.000 | 0.242 | full_fileaware: pdf_page_count_mismatch |
| `dfb4e0cd-a0b7-454e-b943-0dd586c2764c` | Compliance Officers | xlsx | 0.000 | 1.000 |  |
| `01d7e53e-0513-4109-a242-8ccaf442cd21` | Recreation Workers | docx | 0.500 | 0.857 |  |
| `47ef842d-8eac-4b90-bda8-dd934c228c96` | Order Clerks | xlsx | 0.853 | 1.000 |  |
| `61e7b9c6-0051-429f-a341-fda9b6578a84` | Medical and Health Services Managers | xlsx | 0.444 | 0.889 |  |
| `327fbc21-7d26-4964-bf7c-f4f41e55c54d` | First-Line Supervisors of Non-Retail Sales Workers | xlsx | 0.000 | 0.879 |  |
| `5f6c57dd-feb6-4e70-b152-4969d92d1608` | Financial Managers | xlsx | 0.915 | 1.000 |  |
| `7d7fc9a7-21a7-4b83-906f-416dea5ad04f` | Accountants and Auditors | xlsx | 0.000 | 0.214 |  |
| `15d37511-75c5-4c7f-81f1-16e00c0d95f3` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | xlsx | 0.045 | 0.591 |  |
| `c9bf9801-9640-45fa-8166-1ab01f2d98e4` | Medical and Health Services Managers | docx | 0.467 | 0.933 |  |
| `5d0feb24-e8b6-4ace-b64f-d5cd1a8b563d` | News Analysts, Reporters, and Journalists | docx | 0.000 | 0.471 |  |
| `f841ddcf-2a28-4f6d-bac3-61b607219d3e` | Order Clerks | xlsx | 0.000 | 0.967 |  |
