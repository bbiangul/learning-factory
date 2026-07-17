# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v21_consolidated_strict_repaired`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `30`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.276 | - | - | - | - | - |
| `full_fileaware` | 0.500 | +0.225 | +0.173 | 20/3/7 | 0 | True |

| task | occupation | base | full_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---|---|
| `58ac1cc5-5754-4580-8c9c-8c67e1a9d619` | Project Management Specialists | 0.645 | 0.539 | full_fileaware -0.106 | full_fileaware=True |
| `a69be28f-9a84-47c9-992e-b90446cdca9d` | Sales Managers | 0.050 | 0.426 | full_fileaware +0.376 | full_fileaware=True |
| `45c6237b-f9c9-4526-9a8d-6a5c404624ec` | First-Line Supervisors of Retail Sales Workers | 0.370 | 0.739 | full_fileaware +0.369 | full_fileaware=True |
| `a73fbc98-90d4-4134-a54f-2b1d0c838791` | Recreation Workers | 0.023 | 0.046 | full_fileaware +0.023 | full_fileaware=True |
| `c3525d4d-2012-45df-853e-2d2a0e902991` | Order Clerks | 0.000 | 0.000 | full_fileaware +0.000 | full_fileaware=True |
| `4b98ccce-9e42-44e9-9115-6fc3e79de288` | Medical Secretaries and Administrative Assistants | 0.000 | 0.269 | full_fileaware +0.269 | full_fileaware=True |
| `17111c03-aac7-45c2-857d-c06d8223d6ad` | Administrative Services Managers | 0.754 | 0.934 | full_fileaware +0.180 | full_fileaware=True |
| `be830ca0-b352-4658-a5bd-57139d6780ba` | Industrial Engineers | 0.169 | 0.558 | full_fileaware +0.389 | full_fileaware=True |
| `552b7dd0-96f4-437c-a749-0691e0e4b381` | Shipping, Receiving, and Inventory Clerks | 0.000 | 0.802 | full_fileaware +0.802 | full_fileaware=True |
| `0818571f-5ff7-4d39-9d2c-ced5ae44299e` | Real Estate Brokers | 0.571 | 0.667 | full_fileaware +0.096 | full_fileaware=True |
| `6a900a40-8d2b-4064-a5b1-13a60bc173d8` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | 0.000 | 0.647 | full_fileaware +0.647 | full_fileaware=True |
| `efca245f-c24f-4f75-a9d5-59201330ab7a` | First-Line Supervisors of Production and Operating Workers | 0.000 | 0.265 | full_fileaware +0.265 | full_fileaware=True |
| `61b0946a-5c1c-4bf6-8607-84d7c7e0dfe0` | Medical and Health Services Managers | 0.556 | 0.753 | full_fileaware +0.197 | full_fileaware=True |
| `7b08cd4d-df60-41ae-9102-8aaa49306ba2` | Accountants and Auditors | 0.000 | 0.000 | full_fileaware +0.000 | full_fileaware=True |
| `6436ff9e-c5f2-47ba-9aaa-49d89b0594ab` | General and Operations Managers | 0.857 | 0.921 | full_fileaware +0.064 | full_fileaware=True |
| `76418a2c-a3c0-4894-b89d-2493369135d9` | Shipping, Receiving, and Inventory Clerks | 0.000 | 0.000 | full_fileaware +0.000 | full_fileaware=True |
| `105f8ad0-8dd2-422f-9e88-2be5fbd2b215` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | 0.000 | 0.124 | full_fileaware +0.124 | full_fileaware=True |
| `c44e9b62-7cd8-4f72-8ad9-f8fbddb94083` | Administrative Services Managers | 0.000 | 0.000 | full_fileaware +0.000 | full_fileaware=True |
| `d3d255b2-f5f2-4841-9f62-2083ec9ef3da` | Real Estate Sales Agents | 0.778 | 0.944 | full_fileaware +0.166 | full_fileaware=True |
| `0353ee0c-18b5-4ad3-88e8-e001d223e1d7` | First-Line Supervisors of Office and Administrative Support Workers | 0.000 | 0.917 | full_fileaware +0.917 | full_fileaware=True |
| `3f821c2d-ab97-46ec-a0fb-b8f73c2682bc` | First-Line Supervisors of Non-Retail Sales Workers | 0.000 | 0.000 | full_fileaware +0.000 | full_fileaware=True |
| `87da214f-fd92-4c58-9854-f4d0d10adce0` | Customer Service Representatives | 0.284 | 0.743 | full_fileaware +0.459 | full_fileaware=True |
| `05389f78-589a-473c-a4ae-67c61050bfca` | Buyers and Purchasing Agents | 0.773 | 0.977 | full_fileaware +0.204 | full_fileaware=True |
| `90f37ff3-e4ed-4a0b-94bb-bed0f7def1ef` | Real Estate Sales Agents | 0.695 | 0.780 | full_fileaware +0.085 | full_fileaware=True |
| `61717508-4df7-41be-bf97-318dfb2475c0` | Customer Service Representatives | 0.594 | 0.547 | full_fileaware -0.047 | full_fileaware=True |
| `bb863dd9-31c2-4f64-911a-ce11f457143b` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | 0.258 | 0.196 | full_fileaware -0.062 | full_fileaware=True |
| `d025a41c-c439-4ee1-bc79-dd5c94b27a2d` | Customer Service Representatives | 0.127 | 0.887 | full_fileaware +0.760 | full_fileaware=True |
| `bf68f2ad-eac5-490a-adec-d847eb45bd6f` | First-Line Supervisors of Production and Operating Workers | 0.054 | 0.321 | full_fileaware +0.267 | full_fileaware=True |
| `61f546a8-c374-467f-95cc-d0d9b5656eb6` | Counter and Rental Clerks | 0.000 | 0.431 | full_fileaware +0.431 | full_fileaware=True |
| `fd6129bd-f095-429b-873c-dcc3137be2c3` | Project Management Specialists | 0.721 | 0.581 | full_fileaware -0.140 | full_fileaware=True |
