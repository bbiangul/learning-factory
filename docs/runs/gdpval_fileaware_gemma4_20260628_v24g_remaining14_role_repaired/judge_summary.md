# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v24g_remaining14_role_repaired`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `14`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.208 | - | - | - | - | - |
| `full_fileaware` | 0.391 | +0.183 | +0.140 | 7/4/3 | 0 | False |
| `memory_fileaware` | 0.477 | +0.269 | +0.390 | 9/2/3 | 0 | True |
| `selective_memory_fileaware` | 0.350 | +0.143 | +0.035 | 6/2/6 | 0 | True |

| task | occupation | base | full_fileaware | memory_fileaware | selective_memory_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---:|---:|---|---|
| `76d10872-9ffa-4ede-83ee-e0f1ec5e2b8d` | Child, Family, and School Social Workers | 0.000 | 0.250 | 0.547 | 0.034 | full_fileaware +0.250, memory_fileaware +0.547, selective_memory_fileaware +0.034 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `b7a5912e-0e63-41f5-8c22-9cdb8f46ab01` | Counter and Rental Clerks | 0.000 | 0.000 | 0.079 | 0.035 | full_fileaware +0.000, memory_fileaware +0.079, selective_memory_fileaware +0.035 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `4520f882-715a-482d-8e87-1cb3cbdfe975` | Financial Managers | 0.000 | 0.029 | 0.034 | 0.011 | full_fileaware +0.029, memory_fileaware +0.034, selective_memory_fileaware +0.011 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `1aecc095-4d76-4b89-b752-1a0f870502cd` | First-Line Supervisors of Office and Administrative Support Workers | 0.111 | 0.533 | 0.544 | 0.489 | full_fileaware +0.422, memory_fileaware +0.433, selective_memory_fileaware +0.378 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `9e39df84-ac57-4c9b-a2e3-12b8abf2c797` | First-Line Supervisors of Production and Operating Workers | 0.417 | 0.333 | 0.375 | 0.417 | full_fileaware -0.084, memory_fileaware -0.042, selective_memory_fileaware +0.000 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `1752cb53-5983-46b6-92ee-58ac85a11283` | First-Line Supervisors of Production and Operating Workers | 0.000 | 0.000 | 0.014 | 0.000 | full_fileaware +0.000, memory_fileaware +0.014, selective_memory_fileaware +0.000 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `d4525420-a427-4ef2-b4e9-2dcc2d31b3b6` | First-Line Supervisors of Retail Sales Workers | 0.000 | 0.824 | 0.941 | 0.824 | full_fileaware +0.824, memory_fileaware +0.941, selective_memory_fileaware +0.824 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `a079d38f-c529-436a-beca-3e291f9e62a3` | Producers and Directors | 0.370 | 0.685 | 0.907 | 0.611 | full_fileaware +0.315, memory_fileaware +0.537, selective_memory_fileaware +0.241 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `0419f1c3-d669-45d0-81cd-f4d5923b06a5` | Property, Real Estate, and Community Association Managers | 0.565 | 0.353 | 0.953 | 0.424 | full_fileaware -0.212, memory_fileaware +0.388, selective_memory_fileaware -0.141 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `fd3ad420-6f7d-43b1-a990-c0c5c047d071` | Real Estate Brokers | 0.516 | 0.355 | 0.323 | 0.548 | full_fileaware -0.161, memory_fileaware -0.193, selective_memory_fileaware +0.032 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `6074bba3-7e3a-4b1c-b8c6-a15bb6695c3b` | Real Estate Brokers | 0.400 | 0.000 | 0.000 | 0.000 | full_fileaware -0.400, memory_fileaware -0.400, selective_memory_fileaware -0.400 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `69a8ef86-4e69-4fe2-9168-080f1e978e67` | Sales Managers | 0.531 | 0.828 | 0.922 | 0.922 | full_fileaware +0.297, memory_fileaware +0.391, selective_memory_fileaware +0.391 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `7ed932dd-244f-4d61-bf02-1bc3bab1af14` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | 0.000 | 0.671 | 0.576 | 0.459 | full_fileaware +0.671, memory_fileaware +0.576, selective_memory_fileaware +0.459 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
| `11dcc268-cb07-4d3a-a184-c6d7a19349bc` | Shipping, Receiving, and Inventory Clerks | 0.000 | 0.612 | 0.457 | 0.132 | full_fileaware +0.612, memory_fileaware +0.457, selective_memory_fileaware +0.132 | full_fileaware=True, memory_fileaware=True, selective_memory_fileaware=True |
