# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `30` of `30`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.146 | - | 0 |
| `attachment_only` | 0.090 | -0.056 | 0 |
| `attachment_artifact` | 0.732 | +0.586 | 3 |
| `full_fileaware` | 0.775 | +0.630 | 3 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `6dcae3f5-bf1c-48e0-8b4b-23e6486a934c` | First-Line Supervisors of Office and Administrative Support Workers | docx, xlsx | 0.000 | 0.080 | 1.000 | 1.000 |  |
| `4b98ccce-9e42-44e9-9115-6fc3e79de288` | Medical Secretaries and Administrative Assistants | pdf, docx, xlsx | 0.080 | 0.000 | 0.920 | 0.920 |  |
| `788d2bc6-82df-4dc7-8467-a0f31405dc14` | Sales Managers | pdf, pptx | 0.250 | 0.250 | 1.000 | 1.000 | attachment_artifact: pdf_slide_page_count_mismatch, pptx_slide_count_mismatch; full_fileaware: pdf_slide_page_count_mismatch, pptx_slide_count_mismatch |
| `3c19c6d1-672c-467a-8437-6fe21afb8eae` | Project Management Specialists | pptx | 0.833 | 0.167 | 1.000 | 1.000 | attachment_artifact: pptx_slide_count_mismatch; full_fileaware: pptx_slide_count_mismatch |
| `c657103b-b348-4496-a848-b2b7165d28b2` | Personal Financial Advisors | xlsx, pptx | 0.000 | 0.577 | 0.308 | 0.885 | attachment_artifact: pptx_slide_count_mismatch; full_fileaware: pptx_slide_count_mismatch |
| `a45bc83b-22f9-4def-8d89-9c5661b2b86f` | Computer and Information Systems Managers | docx | 0.143 | 0.143 | 0.714 | 0.714 |  |
| `ffed32d8-d192-4e3f-8cd4-eda5a730aec3` | Pharmacists | pdf | 0.000 | 0.000 | 1.000 | 0.171 |  |
| `ee09d943-5a11-430a-b7a2-971b4e9b01b5` | Accountants and Auditors | xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `aa071045-bcb0-4164-bb85-97245d56287e` | Counter and Rental Clerks | docx | 0.000 | 0.000 | 0.074 | 0.074 |  |
| `1137e2bb-bdf9-4876-b572-f29b7de5e595` | Order Clerks | xlsx | 0.000 | 0.167 | 0.500 | 0.500 |  |
| `84322284-5c2c-4873-b507-b147449d209d` | Private Detectives and Investigators | pdf | 0.000 | 0.000 | 0.667 | 0.667 |  |
| `76418a2c-a3c0-4894-b89d-2493369135d9` | Shipping, Receiving, and Inventory Clerks | xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `46fc494e-a24f-45ce-b099-851d5c181fd4` | Mechanical Engineers | docx | 0.067 | 0.067 | 0.733 | 0.667 |  |
| `a0552909-bc66-4a3a-8970-ee0d17b49718` | Medical Secretaries and Administrative Assistants | xlsx | 0.000 | 0.000 | 0.860 | 0.860 |  |
| `8c8fc328-69fc-4559-a13f-82087baef0a1` | Film and Video Editors | docx | 0.000 | 0.154 | 1.000 | 1.000 |  |
| `d7cfae6f-4a82-4289-955e-c799dfe1e0f4` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | xlsx | 0.321 | 0.321 | 1.000 | 1.000 |  |
| `68d8d901-dd0b-4a7e-bf9a-1074fddf1a96` | First-Line Supervisors of Production and Operating Workers | xlsx | 0.000 | 0.000 | 0.111 | 0.111 |  |
| `4c18ebae-dfaa-4b76-b10c-61fcdf26734c` | Compliance Officers | docx | 0.040 | 0.040 | 0.160 | 0.120 |  |
| `476db143-163a-4537-9e21-fe46adad703b` | Counter and Rental Clerks | pdf | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `74ed1dc7-1468-48a8-9071-58775c0d667a` | Sales Managers | docx | 0.500 | 0.000 | 0.500 | 1.000 |  |
| `ce864f41-8584-49ba-b24f-9c9104b47bf0` | Project Management Specialists | xlsx | 0.059 | 0.059 | 1.000 | 1.000 |  |
| `bf68f2ad-eac5-490a-adec-d847eb45bd6f` | First-Line Supervisors of Production and Operating Workers | xlsx | 0.333 | 0.333 | 1.000 | 1.000 |  |
| `55ddb773-23a4-454c-8704-d432fe1b99d9` | Property, Real Estate, and Community Association Managers | pdf | 0.455 | 0.000 | 0.182 | 0.182 |  |
| `0818571f-5ff7-4d39-9d2c-ced5ae44299e` | Real Estate Brokers | pdf | 1.000 | 0.000 | 0.000 | 1.000 |  |
| `83d10b06-26d1-4636-a32c-23f92c57f30b` | Accountants and Auditors | xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `4de6a529-4f61-41a1-b2dc-64951ba03457` | Securities, Commodities, and Financial Services Sales Agents | pdf | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `211d0093-2c64-4bd0-828c-0201f18924e7` | First-Line Supervisors of Retail Sales Workers | pdf | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `e996036e-8287-4e7f-8d0a-90a57cb53c45` | First-Line Supervisors of Non-Retail Sales Workers | xlsx | 0.091 | 0.091 | 0.455 | 0.818 |  |
| `43dc9778-450b-4b46-b77e-b6d82b202035` | Accountants and Auditors | pdf | 0.200 | 0.200 | 1.000 | 0.800 |  |
| `b78fd844-db76-448e-a783-5e9877cb74c2` | Financial Managers | pdf | 0.000 | 0.045 | 0.773 | 0.773 |  |
