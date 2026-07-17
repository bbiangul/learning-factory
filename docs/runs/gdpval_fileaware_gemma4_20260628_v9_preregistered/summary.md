# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `30` of `30`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.303 | - | 0 |
| `attachment_only` | 0.284 | -0.020 | 0 |
| `attachment_artifact` | 0.644 | +0.340 | 2 |
| `full_fileaware` | 0.613 | +0.309 | 3 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `76d10872-9ffa-4ede-83ee-e0f1ec5e2b8d` | Child, Family, and School Social Workers | pdf | 0.000 | 0.571 | 1.000 | 1.000 |  |
| `dfb4e0cd-a0b7-454e-b943-0dd586c2764c` | Compliance Officers | xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `61b0946a-5c1c-4bf6-8607-84d7c7e0dfe0` | Medical and Health Services Managers | docx | 0.167 | 0.278 | 0.500 | 0.333 |  |
| `ff85ee58-bc9f-4aa2-806d-87edeabb1b81` | Audio and Video Technicians | docx | 0.000 | 0.000 | 0.500 | 0.500 |  |
| `3940b7e7-ec4f-4cea-8097-3ab4cfdcaaa6` | Mechanical Engineers | pdf | 0.812 | 0.844 | 1.000 | 0.969 |  |
| `7b08cd4d-df60-41ae-9102-8aaa49306ba2` | Accountants and Auditors | xlsx | 0.500 | 0.500 | 1.000 | 1.000 |  |
| `1752cb53-5983-46b6-92ee-58ac85a11283` | First-Line Supervisors of Production and Operating Workers | docx | 0.000 | 0.000 | 0.000 | 0.000 |  |
| `ed2bc14c-99ac-4a2a-8467-482a1a5d67f3` | Property, Real Estate, and Community Association Managers | xlsx | 0.600 | 0.600 | 0.600 | 0.600 |  |
| `6a900a40-8d2b-4064-a5b1-13a60bc173d8` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | docx | 0.375 | 0.375 | 0.375 | 0.375 |  |
| `19403010-3e5c-494e-a6d3-13594e99f6af` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | xlsx | 0.931 | 0.931 | 0.966 | 0.966 |  |
| `5d0feb24-e8b6-4ace-b64f-d5cd1a8b563d` | News Analysts, Reporters, and Journalists | docx | 0.000 | 0.000 | 0.471 | 0.471 |  |
| `17111c03-aac7-45c2-857d-c06d8223d6ad` | Administrative Services Managers | pdf | 0.036 | 0.036 | 0.214 | 0.250 |  |
| `11593a50-734d-4449-b5b4-f8986a133fd8` | Real Estate Sales Agents | pdf | 0.000 | 0.038 | 0.077 | 0.077 |  |
| `3f821c2d-ab97-46ec-a0fb-b8f73c2682bc` | First-Line Supervisors of Non-Retail Sales Workers | xlsx | 0.853 | 0.000 | 0.971 | 0.971 |  |
| `69a8ef86-4e69-4fe2-9168-080f1e978e67` | Sales Managers | docx | 0.333 | 0.333 | 1.000 | 1.000 |  |
| `0419f1c3-d669-45d0-81cd-f4d5923b06a5` | Property, Real Estate, and Community Association Managers | docx | 0.000 | 0.690 | 0.172 | 0.172 |  |
| `46b34f78-6c06-4416-87e2-77b6d8b20ce9` | Financial and Investment Analysts | docx | 0.565 | 0.609 | 0.870 | 0.826 |  |
| `4520f882-715a-482d-8e87-1cb3cbdfe975` | Financial Managers | xlsx | 0.810 | 0.905 | 0.905 | 0.905 |  |
| `e222075d-5d62-4757-ae3c-e34b0846583b` | Film and Video Editors | docx | 0.000 | 0.000 | 0.500 | 0.000 | attachment_artifact: missing_inline_source_or_image_url; full_fileaware: missing_inline_source_or_image_url |
| `bb499d9c-0263-4684-9238-75e8e86077b1` | Securities, Commodities, and Financial Services Sales Agents | docx | 0.167 | 0.000 | 0.500 | 0.500 |  |
| `38889c3b-e3d4-49c8-816a-3cc8e5313aba` | Audio and Video Technicians | docx | 0.000 | 0.000 | 0.000 | 0.000 |  |
| `f2986c1f-2bbf-4b83-bc93-624a9d617f45` | Pharmacists | xlsx | 0.923 | 0.923 | 1.000 | 1.000 | full_fileaware: missing_inline_source_or_image_url |
| `05389f78-589a-473c-a4ae-67c61050bfca` | Buyers and Purchasing Agents | docx | 0.000 | 0.000 | 0.667 | 0.444 |  |
| `105f8ad0-8dd2-422f-9e88-2be5fbd2b215` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | docx | 0.429 | 0.429 | 0.429 | 0.429 |  |
| `3a4c347c-4aec-43c7-9a54-eb1f816ab1f9` | Editors | docx | 0.333 | 0.333 | 1.000 | 1.000 |  |
| `7151c60a-d4cb-4fc4-8169-3d4cb446e6b9` | Registered Nurses | docx | 0.667 | 0.067 | 1.000 | 1.000 |  |
| `5a2d70da-0a42-4a6b-a3ca-763e03f070a5` | Mechanical Engineers | xlsx | 0.556 | 0.000 | 1.000 | 1.000 | attachment_artifact: missing_inline_source_or_image_url; full_fileaware: missing_inline_source_or_image_url |
| `15d37511-75c5-4c7f-81f1-16e00c0d95f3` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | xlsx | 0.045 | 0.045 | 0.591 | 0.591 |  |
| `6974adea-8326-43fa-8187-2724b15d9546` | News Analysts, Reporters, and Journalists | docx | 0.000 | 0.000 | 0.000 | 0.000 |  |
| `d025a41c-c439-4ee1-bc79-dd5c94b27a2d` | Customer Service Representatives | docx | 0.000 | 0.000 | 1.000 | 1.000 |  |
