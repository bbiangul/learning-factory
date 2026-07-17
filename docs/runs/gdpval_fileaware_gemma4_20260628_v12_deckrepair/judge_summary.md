# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v12_deckrepair`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `30`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.288 | - | - | - | - | - |
| `attachment_artifact` | 0.451 | +0.163 | +0.084 | 17/3/10 | 0 | True |
| `attachment_only` | 0.344 | +0.056 | +0.004 | 11/6/13 | 0 | True |
| `full_fileaware` | 0.470 | +0.182 | +0.154 | 19/5/6 | 0 | True |

| task | occupation | base | attachment_artifact | attachment_only | full_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---:|---:|---|---|
| `6dcae3f5-bf1c-48e0-8b4b-23e6486a934c` | First-Line Supervisors of Office and Administrative Support Workers | 0.000 | 0.000 | 0.090 | 0.000 | attachment_only +0.090, attachment_artifact +0.000, full_fileaware +0.000 | attachment_artifact=True, full_fileaware=True |
| `4b98ccce-9e42-44e9-9115-6fc3e79de288` | Medical Secretaries and Administrative Assistants | 0.000 | 0.404 | 0.115 | 0.346 | attachment_only +0.115, attachment_artifact +0.404, full_fileaware +0.346 | attachment_artifact=True, full_fileaware=True |
| `788d2bc6-82df-4dc7-8467-a0f31405dc14` | Sales Managers | 0.200 | 0.835 | 0.235 | 0.671 | attachment_only +0.035, attachment_artifact +0.635, full_fileaware +0.471 | attachment_artifact=True, full_fileaware=True |
| `3c19c6d1-672c-467a-8437-6fe21afb8eae` | Project Management Specialists | 0.557 | 0.646 | 0.570 | 0.747 | attachment_only +0.013, attachment_artifact +0.089, full_fileaware +0.190 | attachment_artifact=True, full_fileaware=True |
| `c657103b-b348-4496-a848-b2b7165d28b2` | Personal Financial Advisors | 0.310 | 0.172 | 0.103 | 0.207 | attachment_only -0.207, attachment_artifact -0.138, full_fileaware -0.103 | attachment_artifact=True, full_fileaware=True |
| `a45bc83b-22f9-4def-8d89-9c5661b2b86f` | Computer and Information Systems Managers | 0.414 | 0.425 | 0.437 | 0.333 | attachment_only +0.023, attachment_artifact +0.011, full_fileaware -0.081 | attachment_artifact=True, full_fileaware=True |
| `ffed32d8-d192-4e3f-8cd4-eda5a730aec3` | Pharmacists | 0.053 | 0.368 | 0.224 | 0.421 | attachment_only +0.171, attachment_artifact +0.315, full_fileaware +0.368 | attachment_artifact=True, full_fileaware=True |
| `ee09d943-5a11-430a-b7a2-971b4e9b01b5` | Accountants and Auditors | 0.000 | 0.000 | 0.000 | 0.390 | attachment_only +0.000, attachment_artifact +0.000, full_fileaware +0.390 | attachment_artifact=True, full_fileaware=True |
| `aa071045-bcb0-4164-bb85-97245d56287e` | Counter and Rental Clerks | 0.360 | 0.535 | 0.419 | 0.407 | attachment_only +0.059, attachment_artifact +0.175, full_fileaware +0.047 | attachment_artifact=True, full_fileaware=True |
| `1137e2bb-bdf9-4876-b572-f29b7de5e595` | Order Clerks | 0.938 | 0.912 | 0.800 | 0.912 | attachment_only -0.138, attachment_artifact -0.026, full_fileaware -0.026 | attachment_artifact=True, full_fileaware=True |
| `84322284-5c2c-4873-b507-b147449d209d` | Private Detectives and Investigators | 0.466 | 0.808 | 0.712 | 0.822 | attachment_only +0.246, attachment_artifact +0.342, full_fileaware +0.356 | attachment_artifact=True, full_fileaware=True |
| `76418a2c-a3c0-4894-b89d-2493369135d9` | Shipping, Receiving, and Inventory Clerks | 0.000 | 0.319 | 0.292 | 0.306 | attachment_only +0.292, attachment_artifact +0.319, full_fileaware +0.306 | attachment_artifact=True, full_fileaware=True |
| `46fc494e-a24f-45ce-b099-851d5c181fd4` | Mechanical Engineers | 0.265 | 0.265 | 0.154 | 0.197 | attachment_only -0.111, attachment_artifact +0.000, full_fileaware -0.068 | attachment_artifact=True, full_fileaware=True |
| `a0552909-bc66-4a3a-8970-ee0d17b49718` | Medical Secretaries and Administrative Assistants | 0.000 | 0.000 | 0.000 | 0.229 | attachment_only +0.000, attachment_artifact +0.000, full_fileaware +0.229 | attachment_artifact=True, full_fileaware=True |
| `8c8fc328-69fc-4559-a13f-82087baef0a1` | Film and Video Editors | 0.824 | 0.902 | 0.784 | 0.922 | attachment_only -0.040, attachment_artifact +0.078, full_fileaware +0.098 | attachment_artifact=True, full_fileaware=True |
| `d7cfae6f-4a82-4289-955e-c799dfe1e0f4` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | 0.032 | 0.087 | 0.000 | 0.087 | attachment_only -0.032, attachment_artifact +0.055, full_fileaware +0.055 | attachment_artifact=True, full_fileaware=True |
| `68d8d901-dd0b-4a7e-bf9a-1074fddf1a96` | First-Line Supervisors of Production and Operating Workers | 0.244 | 0.442 | 0.384 | 0.488 | attachment_only +0.140, attachment_artifact +0.198, full_fileaware +0.244 | attachment_artifact=True, full_fileaware=True |
| `4c18ebae-dfaa-4b76-b10c-61fcdf26734c` | Compliance Officers | 0.710 | 0.435 | 0.580 | 0.406 | attachment_only -0.130, attachment_artifact -0.275, full_fileaware -0.304 | attachment_artifact=True, full_fileaware=True |
| `476db143-163a-4537-9e21-fe46adad703b` | Counter and Rental Clerks | 0.141 | 0.984 | 0.094 | 0.797 | attachment_only -0.047, attachment_artifact +0.843, full_fileaware +0.656 | attachment_artifact=True, full_fileaware=True |
| `74ed1dc7-1468-48a8-9071-58775c0d667a` | Sales Managers | 0.490 | 0.735 | 0.551 | 0.735 | attachment_only +0.061, attachment_artifact +0.245, full_fileaware +0.245 | attachment_artifact=True, full_fileaware=True |
| `ce864f41-8584-49ba-b24f-9c9104b47bf0` | Project Management Specialists | 0.431 | 0.121 | 0.328 | 0.414 | attachment_only -0.103, attachment_artifact -0.310, full_fileaware -0.017 | attachment_artifact=True, full_fileaware=True |
| `bf68f2ad-eac5-490a-adec-d847eb45bd6f` | First-Line Supervisors of Production and Operating Workers | 0.036 | 0.036 | 0.357 | 0.411 | attachment_only +0.321, attachment_artifact +0.000, full_fileaware +0.375 | attachment_artifact=True, full_fileaware=True |
| `55ddb773-23a4-454c-8704-d432fe1b99d9` | Property, Real Estate, and Community Association Managers | 0.000 | 0.464 | 0.607 | 0.821 | attachment_only +0.607, attachment_artifact +0.464, full_fileaware +0.821 | attachment_artifact=True, full_fileaware=True |
| `0818571f-5ff7-4d39-9d2c-ced5ae44299e` | Real Estate Brokers | 0.040 | 0.540 | 0.000 | 0.492 | attachment_only -0.040, attachment_artifact +0.500, full_fileaware +0.452 | attachment_artifact=True, full_fileaware=True |
| `83d10b06-26d1-4636-a32c-23f92c57f30b` | Accountants and Auditors | 0.000 | 0.111 | 0.000 | 0.111 | attachment_only +0.000, attachment_artifact +0.111, full_fileaware +0.111 | attachment_artifact=True, full_fileaware=True |
| `4de6a529-4f61-41a1-b2dc-64951ba03457` | Securities, Commodities, and Financial Services Sales Agents | 0.466 | 0.669 | 0.415 | 0.585 | attachment_only -0.051, attachment_artifact +0.203, full_fileaware +0.119 | attachment_artifact=True, full_fileaware=True |
| `211d0093-2c64-4bd0-828c-0201f18924e7` | First-Line Supervisors of Retail Sales Workers | 0.412 | 0.980 | 0.843 | 0.980 | attachment_only +0.431, attachment_artifact +0.568, full_fileaware +0.568 | attachment_artifact=True, full_fileaware=True |
| `e996036e-8287-4e7f-8d0a-90a57cb53c45` | First-Line Supervisors of Non-Retail Sales Workers | 0.442 | 0.468 | 0.429 | 0.000 | attachment_only -0.013, attachment_artifact +0.026, full_fileaware -0.442 | attachment_artifact=True, full_fileaware=True |
| `43dc9778-450b-4b46-b77e-b6d82b202035` | Accountants and Auditors | 0.000 | 0.050 | 0.008 | 0.041 | attachment_only +0.008, attachment_artifact +0.050, full_fileaware +0.041 | attachment_artifact=True, full_fileaware=True |
| `b78fd844-db76-448e-a783-5e9877cb74c2` | Financial Managers | 0.803 | 0.816 | 0.776 | 0.816 | attachment_only -0.027, attachment_artifact +0.013, full_fileaware +0.013 | attachment_artifact=True, full_fileaware=True |
