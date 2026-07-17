# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v15_strict_exclude_manual`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `30`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.261 | - | - | - | - | - |
| `attachment_artifact` | 0.600 | +0.339 | +0.248 | 27/0/3 | 0 | True |
| `attachment_only` | 0.396 | +0.135 | +0.088 | 19/3/8 | 0 | True |
| `full_fileaware` | 0.584 | +0.323 | +0.244 | 25/1/4 | 0 | True |

| task | occupation | base | attachment_artifact | attachment_only | full_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---:|---:|---|---|
| `58ac1cc5-5754-4580-8c9c-8c67e1a9d619` | Project Management Specialists | 0.605 | 0.737 | 0.408 | 0.882 | attachment_only -0.197, attachment_artifact +0.132, full_fileaware +0.277 | attachment_artifact=True, full_fileaware=True |
| `a69be28f-9a84-47c9-992e-b90446cdca9d` | Sales Managers | 0.000 | 0.376 | 0.139 | 0.158 | attachment_only +0.139, attachment_artifact +0.376, full_fileaware +0.158 | attachment_artifact=True, full_fileaware=True |
| `45c6237b-f9c9-4526-9a8d-6a5c404624ec` | First-Line Supervisors of Retail Sales Workers | 0.370 | 0.761 | 0.413 | 0.435 | attachment_only +0.043, attachment_artifact +0.391, full_fileaware +0.065 | attachment_artifact=True, full_fileaware=True |
| `a73fbc98-90d4-4134-a54f-2b1d0c838791` | Recreation Workers | 0.000 | 1.000 | 0.000 | 0.897 | attachment_only +0.000, attachment_artifact +1.000, full_fileaware +0.897 | attachment_artifact=True, full_fileaware=True |
| `c3525d4d-2012-45df-853e-2d2a0e902991` | Order Clerks | 0.000 | 0.360 | 0.256 | 0.616 | attachment_only +0.256, attachment_artifact +0.360, full_fileaware +0.616 | attachment_artifact=True, full_fileaware=True |
| `4b98ccce-9e42-44e9-9115-6fc3e79de288` | Medical Secretaries and Administrative Assistants | 0.038 | 0.500 | 0.327 | 0.538 | attachment_only +0.289, attachment_artifact +0.462, full_fileaware +0.500 | attachment_artifact=True, full_fileaware=True |
| `17111c03-aac7-45c2-857d-c06d8223d6ad` | Administrative Services Managers | 0.770 | 0.934 | 0.787 | 0.590 | attachment_only +0.017, attachment_artifact +0.164, full_fileaware -0.180 | attachment_artifact=True, full_fileaware=True |
| `be830ca0-b352-4658-a5bd-57139d6780ba` | Industrial Engineers | 0.662 | 0.818 | 0.727 | 0.727 | attachment_only +0.065, attachment_artifact +0.156, full_fileaware +0.065 | attachment_artifact=True, full_fileaware=True |
| `552b7dd0-96f4-437c-a749-0691e0e4b381` | Shipping, Receiving, and Inventory Clerks | 0.000 | 0.901 | 0.444 | 0.926 | attachment_only +0.444, attachment_artifact +0.901, full_fileaware +0.926 | attachment_artifact=True, full_fileaware=True |
| `0818571f-5ff7-4d39-9d2c-ced5ae44299e` | Real Estate Brokers | 0.040 | 0.579 | 0.000 | 0.603 | attachment_only -0.040, attachment_artifact +0.539, full_fileaware +0.563 | attachment_artifact=True, full_fileaware=True |
| `6a900a40-8d2b-4064-a5b1-13a60bc173d8` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | 0.000 | 0.608 | 0.510 | 0.706 | attachment_only +0.510, attachment_artifact +0.608, full_fileaware +0.706 | attachment_artifact=True, full_fileaware=True |
| `efca245f-c24f-4f75-a9d5-59201330ab7a` | First-Line Supervisors of Production and Operating Workers | 0.000 | 0.304 | 0.265 | 0.343 | attachment_only +0.265, attachment_artifact +0.304, full_fileaware +0.343 | attachment_artifact=True, full_fileaware=True |
| `61b0946a-5c1c-4bf6-8607-84d7c7e0dfe0` | Medical and Health Services Managers | 0.395 | 0.741 | 0.519 | 0.901 | attachment_only +0.124, attachment_artifact +0.346, full_fileaware +0.506 | attachment_artifact=True, full_fileaware=True |
| `7b08cd4d-df60-41ae-9102-8aaa49306ba2` | Accountants and Auditors | 0.000 | 0.225 | 0.157 | 0.337 | attachment_only +0.157, attachment_artifact +0.225, full_fileaware +0.337 | attachment_artifact=True, full_fileaware=True |
| `6436ff9e-c5f2-47ba-9aaa-49d89b0594ab` | General and Operations Managers | 0.841 | 0.889 | 0.794 | 0.825 | attachment_only -0.047, attachment_artifact +0.048, full_fileaware -0.016 | attachment_artifact=True, full_fileaware=True |
| `76418a2c-a3c0-4894-b89d-2493369135d9` | Shipping, Receiving, and Inventory Clerks | 0.000 | 0.222 | 0.389 | 0.250 | attachment_only +0.389, attachment_artifact +0.222, full_fileaware +0.250 | attachment_artifact=True, full_fileaware=True |
| `105f8ad0-8dd2-422f-9e88-2be5fbd2b215` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | 0.000 | 0.124 | 0.124 | 0.124 | attachment_only +0.124, attachment_artifact +0.124, full_fileaware +0.124 | attachment_artifact=True, full_fileaware=True |
| `c44e9b62-7cd8-4f72-8ad9-f8fbddb94083` | Administrative Services Managers | 0.000 | 0.246 | 0.000 | 0.221 | attachment_only +0.000, attachment_artifact +0.246, full_fileaware +0.221 | attachment_artifact=True, full_fileaware=True |
| `d3d255b2-f5f2-4841-9f62-2083ec9ef3da` | Real Estate Sales Agents | 0.722 | 0.972 | 0.861 | 0.917 | attachment_only +0.139, attachment_artifact +0.250, full_fileaware +0.195 | attachment_artifact=True, full_fileaware=True |
| `0353ee0c-18b5-4ad3-88e8-e001d223e1d7` | First-Line Supervisors of Office and Administrative Support Workers | 0.000 | 0.771 | 0.083 | 0.853 | attachment_only +0.083, attachment_artifact +0.771, full_fileaware +0.853 | attachment_artifact=True, full_fileaware=True |
| `3f821c2d-ab97-46ec-a0fb-b8f73c2682bc` | First-Line Supervisors of Non-Retail Sales Workers | 0.000 | 0.198 | 0.000 | 0.000 | attachment_only +0.000, attachment_artifact +0.198, full_fileaware +0.000 | attachment_artifact=True, full_fileaware=True |
| `87da214f-fd92-4c58-9854-f4d0d10adce0` | Customer Service Representatives | 0.554 | 0.568 | 0.811 | 0.581 | attachment_only +0.257, attachment_artifact +0.014, full_fileaware +0.027 | attachment_artifact=True, full_fileaware=True |
| `05389f78-589a-473c-a4ae-67c61050bfca` | Buyers and Purchasing Agents | 0.784 | 1.000 | 0.761 | 0.841 | attachment_only -0.023, attachment_artifact +0.216, full_fileaware +0.057 | attachment_artifact=True, full_fileaware=True |
| `90f37ff3-e4ed-4a0b-94bb-bed0f7def1ef` | Real Estate Sales Agents | 0.441 | 0.644 | 0.492 | 0.678 | attachment_only +0.051, attachment_artifact +0.203, full_fileaware +0.237 | attachment_artifact=True, full_fileaware=True |
| `61717508-4df7-41be-bf97-318dfb2475c0` | Customer Service Representatives | 0.484 | 0.781 | 0.562 | 0.625 | attachment_only +0.078, attachment_artifact +0.297, full_fileaware +0.141 | attachment_artifact=True, full_fileaware=True |
| `bb863dd9-31c2-4f64-911a-ce11f457143b` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | 0.268 | 0.237 | 0.165 | 0.268 | attachment_only -0.103, attachment_artifact -0.031, full_fileaware +0.000 | attachment_artifact=True, full_fileaware=True |
| `d025a41c-c439-4ee1-bc79-dd5c94b27a2d` | Customer Service Representatives | 0.000 | 0.986 | 0.662 | 0.676 | attachment_only +0.662, attachment_artifact +0.986, full_fileaware +0.676 | attachment_artifact=True, full_fileaware=True |
| `bf68f2ad-eac5-490a-adec-d847eb45bd6f` | First-Line Supervisors of Production and Operating Workers | 0.339 | 0.464 | 0.089 | 0.786 | attachment_only -0.250, attachment_artifact +0.125, full_fileaware +0.447 | attachment_artifact=True, full_fileaware=True |
| `61f546a8-c374-467f-95cc-d0d9b5656eb6` | Counter and Rental Clerks | 0.000 | 0.431 | 0.512 | 0.606 | attachment_only +0.512, attachment_artifact +0.431, full_fileaware +0.606 | attachment_artifact=True, full_fileaware=True |
| `fd6129bd-f095-429b-873c-dcc3137be2c3` | Project Management Specialists | 0.523 | 0.616 | 0.616 | 0.616 | attachment_only +0.093, attachment_artifact +0.093, full_fileaware +0.093 | attachment_artifact=True, full_fileaware=True |
