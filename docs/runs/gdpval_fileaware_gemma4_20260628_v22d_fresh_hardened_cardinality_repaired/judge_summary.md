# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v22d_fresh_hardened_cardinality_repaired`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `30`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.292 | - | - | - | - | - |
| `full_fileaware` | 0.519 | +0.228 | +0.155 | 18/6/6 | 0 | True |

| task | occupation | base | full_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---|---|
| `ed2bc14c-99ac-4a2a-8467-482a1a5d67f3` | Property, Real Estate, and Community Association Managers | 0.519 | 0.926 | full_fileaware +0.407 | full_fileaware=True |
| `0ed38524-a4ad-405f-9dee-7b2252659aad` | Customer Service Representatives | 0.000 | 0.885 | full_fileaware +0.885 | full_fileaware=True |
| `3c19c6d1-672c-467a-8437-6fe21afb8eae` | Project Management Specialists | 0.835 | 0.785 | full_fileaware -0.050 | full_fileaware=True |
| `c6269101-fdc8-4602-b345-eac7597c0c81` | Industrial Engineers | 0.000 | 0.468 | full_fileaware +0.468 | full_fileaware=True |
| `cecac8f9-8203-4ebd-ad49-54436a8c4171` | First-Line Supervisors of Retail Sales Workers | 0.493 | 0.547 | full_fileaware +0.054 | full_fileaware=True |
| `7151c60a-d4cb-4fc4-8169-3d4cb446e6b9` | Registered Nurses | 0.762 | 0.905 | full_fileaware +0.143 | full_fileaware=True |
| `40a8c4b1-b169-4f92-a38b-7f79685037ec` | First-Line Supervisors of Office and Administrative Support Workers | 0.000 | 0.000 | full_fileaware +0.000 | full_fileaware=True |
| `4de6a529-4f61-41a1-b2dc-64951ba03457` | Securities, Commodities, and Financial Services Sales Agents | 0.534 | 0.415 | full_fileaware -0.119 | full_fileaware=True |
| `211d0093-2c64-4bd0-828c-0201f18924e7` | First-Line Supervisors of Retail Sales Workers | 0.412 | 0.980 | full_fileaware +0.568 | full_fileaware=True |
| `c357f0e2-963d-4eb7-a6fa-3078fe55b3ba` | Computer and Information Systems Managers | 0.356 | 0.000 | full_fileaware -0.356 | full_fileaware=True |
| `83d10b06-26d1-4636-a32c-23f92c57f30b` | Accountants and Auditors | 0.000 | 0.048 | full_fileaware +0.048 | full_fileaware=True |
| `84322284-5c2c-4873-b507-b147449d209d` | Private Detectives and Investigators | 0.616 | 0.863 | full_fileaware +0.247 | full_fileaware=True |
| `1e5a1d7f-12c1-48c6-afd9-82257b3f2409` | Property, Real Estate, and Community Association Managers | 0.303 | 0.788 | full_fileaware +0.485 | full_fileaware=True |
| `ffed32d8-d192-4e3f-8cd4-eda5a730aec3` | Pharmacists | 0.000 | 0.750 | full_fileaware +0.750 | full_fileaware=True |
| `e14e32ba-d310-4d45-9b8a-6d73d0ece1ae` | Producers and Directors | 0.586 | 0.483 | full_fileaware -0.103 | full_fileaware=True |
| `90edba97-74f0-425a-8ff6-8b93182eb7cb` | Registered Nurses | 0.000 | 0.000 | full_fileaware +0.000 | full_fileaware=True |
| `55ddb773-23a4-454c-8704-d432fe1b99d9` | Property, Real Estate, and Community Association Managers | 0.304 | 0.804 | full_fileaware +0.500 | full_fileaware=True |
| `8077e700-2b31-402d-bd09-df4d33c39653` | Mechanical Engineers | 0.373 | 0.776 | full_fileaware +0.403 | full_fileaware=True |
| `85d95ce5-b20c-41e2-834e-e788ce9622b6` | Child, Family, and School Social Workers | 0.000 | 0.529 | full_fileaware +0.529 | full_fileaware=True |
| `dfb4e0cd-a0b7-454e-b943-0dd586c2764c` | Compliance Officers | 0.000 | 0.628 | full_fileaware +0.628 | full_fileaware=True |
| `01d7e53e-0513-4109-a242-8ccaf442cd21` | Recreation Workers | 0.512 | 0.679 | full_fileaware +0.167 | full_fileaware=True |
| `47ef842d-8eac-4b90-bda8-dd934c228c96` | Order Clerks | 0.000 | 0.202 | full_fileaware +0.202 | full_fileaware=True |
| `61e7b9c6-0051-429f-a341-fda9b6578a84` | Medical and Health Services Managers | 0.508 | 0.651 | full_fileaware +0.143 | full_fileaware=True |
| `327fbc21-7d26-4964-bf7c-f4f41e55c54d` | First-Line Supervisors of Non-Retail Sales Workers | 0.000 | 0.024 | full_fileaware +0.024 | full_fileaware=True |
| `5f6c57dd-feb6-4e70-b152-4969d92d1608` | Financial Managers | 0.000 | 0.000 | full_fileaware +0.000 | full_fileaware=True |
| `7d7fc9a7-21a7-4b83-906f-416dea5ad04f` | Accountants and Auditors | 0.137 | 0.000 | full_fileaware -0.137 | full_fileaware=True |
| `15d37511-75c5-4c7f-81f1-16e00c0d95f3` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | 0.835 | 0.394 | full_fileaware -0.441 | full_fileaware=True |
| `c9bf9801-9640-45fa-8166-1ab01f2d98e4` | Medical and Health Services Managers | 0.661 | 0.500 | full_fileaware -0.161 | full_fileaware=True |
| `5d0feb24-e8b6-4ace-b64f-d5cd1a8b563d` | News Analysts, Reporters, and Journalists | 0.000 | 1.000 | full_fileaware +1.000 | full_fileaware=True |
| `f841ddcf-2a28-4f6d-bac3-61b607219d3e` | Order Clerks | 0.000 | 0.545 | full_fileaware +0.545 | full_fileaware=True |
