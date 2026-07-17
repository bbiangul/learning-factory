# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `30` of `30`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.267 | - | 0 |
| `attachment_only` | 0.271 | +0.005 | 0 |
| `attachment_artifact` | 0.800 | +0.534 | 1 |
| `full_fileaware` | 0.801 | +0.535 | 0 |

| task | occupation | requested | base structural | attachment_only structural | attachment_artifact structural | full_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---:|---|
| `58ac1cc5-5754-4580-8c9c-8c67e1a9d619` | Project Management Specialists | pdf, docx | 0.000 | 0.000 | 0.714 | 1.000 |  |
| `a69be28f-9a84-47c9-992e-b90446cdca9d` | Sales Managers | pdf, pptx | 0.000 | 0.432 | 0.477 | 0.477 |  |
| `45c6237b-f9c9-4526-9a8d-6a5c404624ec` | First-Line Supervisors of Retail Sales Workers | pdf, xlsx, pptx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `a73fbc98-90d4-4134-a54f-2b1d0c838791` | Recreation Workers | xlsx, pdf | 0.247 | 0.247 | 1.000 | 1.000 |  |
| `c3525d4d-2012-45df-853e-2d2a0e902991` | Order Clerks | docx, xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `4b98ccce-9e42-44e9-9115-6fc3e79de288` | Medical Secretaries and Administrative Assistants | pdf, docx, xlsx | 0.000 | 0.000 | 0.920 | 0.920 |  |
| `17111c03-aac7-45c2-857d-c06d8223d6ad` | Administrative Services Managers | pdf, xlsx | 0.036 | 0.036 | 1.000 | 0.964 |  |
| `be830ca0-b352-4658-a5bd-57139d6780ba` | Industrial Engineers | pptx | 0.733 | 0.333 | 0.867 | 0.867 |  |
| `552b7dd0-96f4-437c-a749-0691e0e4b381` | Shipping, Receiving, and Inventory Clerks | xlsx, pptx | 0.000 | 0.765 | 0.235 | 0.235 |  |
| `0818571f-5ff7-4d39-9d2c-ced5ae44299e` | Real Estate Brokers | pdf | 1.000 | 0.000 | 1.000 | 0.000 |  |
| `6a900a40-8d2b-4064-a5b1-13a60bc173d8` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | docx | 0.375 | 0.375 | 0.375 | 0.375 |  |
| `efca245f-c24f-4f75-a9d5-59201330ab7a` | First-Line Supervisors of Production and Operating Workers | xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `61b0946a-5c1c-4bf6-8607-84d7c7e0dfe0` | Medical and Health Services Managers | docx | 0.000 | 0.278 | 0.500 | 0.500 |  |
| `7b08cd4d-df60-41ae-9102-8aaa49306ba2` | Accountants and Auditors | xlsx | 0.500 | 0.500 | 1.000 | 1.000 |  |
| `6436ff9e-c5f2-47ba-9aaa-49d89b0594ab` | General and Operations Managers | docx | 0.500 | 0.583 | 0.917 | 0.917 |  |
| `76418a2c-a3c0-4894-b89d-2493369135d9` | Shipping, Receiving, and Inventory Clerks | xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `105f8ad0-8dd2-422f-9e88-2be5fbd2b215` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | xlsx | 0.429 | 0.429 | 1.000 | 1.000 |  |
| `c44e9b62-7cd8-4f72-8ad9-f8fbddb94083` | Administrative Services Managers | pdf, docx, xlsx | 0.073 | 0.073 | 0.709 | 0.709 |  |
| `d3d255b2-f5f2-4841-9f62-2083ec9ef3da` | Real Estate Sales Agents | pdf | 0.400 | 0.400 | 1.000 | 1.000 |  |
| `0353ee0c-18b5-4ad3-88e8-e001d223e1d7` | First-Line Supervisors of Office and Administrative Support Workers | pdf | 0.143 | 0.286 | 0.571 | 0.571 | attachment_artifact: missing_inline_source_or_image_url |
| `3f821c2d-ab97-46ec-a0fb-b8f73c2682bc` | First-Line Supervisors of Non-Retail Sales Workers | xlsx | 0.853 | 0.853 | 0.971 | 0.971 |  |
| `87da214f-fd92-4c58-9854-f4d0d10adce0` | Customer Service Representatives | pptx | 0.200 | 0.267 | 0.400 | 0.400 |  |
| `05389f78-589a-473c-a4ae-67c61050bfca` | Buyers and Purchasing Agents | docx | 0.000 | 0.222 | 0.667 | 0.667 |  |
| `90f37ff3-e4ed-4a0b-94bb-bed0f7def1ef` | Real Estate Sales Agents | pdf | 0.444 | 0.000 | 0.778 | 0.778 |  |
| `61717508-4df7-41be-bf97-318dfb2475c0` | Customer Service Representatives | pdf | 0.529 | 0.529 | 0.412 | 0.941 |  |
| `bb863dd9-31c2-4f64-911a-ce11f457143b` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | xlsx | 0.000 | 0.000 | 1.000 | 1.000 |  |
| `d025a41c-c439-4ee1-bc79-dd5c94b27a2d` | Customer Service Representatives | docx | 0.600 | 0.600 | 1.000 | 1.000 |  |
| `bf68f2ad-eac5-490a-adec-d847eb45bd6f` | First-Line Supervisors of Production and Operating Workers | xlsx | 0.333 | 0.333 | 1.000 | 1.000 |  |
| `61f546a8-c374-467f-95cc-d0d9b5656eb6` | Counter and Rental Clerks | pdf | 0.100 | 0.100 | 1.000 | 1.000 |  |
| `fd6129bd-f095-429b-873c-dcc3137be2c3` | Project Management Specialists | docx | 0.500 | 0.500 | 0.500 | 0.750 |  |
