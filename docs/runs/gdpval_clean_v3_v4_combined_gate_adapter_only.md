# GDPval Combined Factory Gate

Lane: `adapter_only`

Input runs:

- `docs/runs/gdpval_batch_gemma4_clean_v3_policy_off`
- `docs/runs/gdpval_batch_gemma4_clean_v4_policy_off`

## Aggregate

- Cases: `24`
- Base mean: `0.401`
- adapter_only mean: `0.447`
- Mean delta: `+0.046`
- Median delta: `+0.000`
- Wins/losses/ties: `7/5/12`
- Loss fraction: `0.208`
- Artifact validation failures: `0` (`0.000`)
- Content gate passed: `False`
- Artifact gate passed: `True`
- Promotion gate passed: `False`

## Rows

| run | task | occupation | base | lane | delta | artifact ok | issues |
|---|---|---|---:|---:|---:|---|---|
| `gdpval_batch_gemma4_clean_v3_policy_off` | `1b1ade2d-f9f6-4a04-baa5-aa15012b53be` | Buyers and Purchasing Agents | 0.812 | 0.783 | -0.029 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `93b336f3-61f3-4287-86d2-87445e1e0f90` | Buyers and Purchasing Agents | 0.579 | 0.868 | +0.289 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `a74ead3b-f67d-4b1c-9116-f6bb81b29d4f` | Child, Family, and School Social Workers | 0.294 | 0.294 | +0.000 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `bbe0a93b-ebf0-40b0-98dc-8d9243099034` | Child, Family, and School Social Workers | 0.222 | 0.198 | -0.024 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `36d567ba-e205-4313-9756-931c6e4691fe` | Compliance Officers | 0.333 | 0.333 | +0.000 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `7bbfcfe9-132d-4194-82bb-d6f29d001b01` | Compliance Officers | 0.245 | 0.245 | +0.000 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `60221cd0-686e-4a08-985e-d9bb2fa18501` | News Analysts, Reporters, and Journalists | 0.517 | 0.517 | +0.000 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `ef8719da-18e5-4bfe-b986-399652d77376` | News Analysts, Reporters, and Journalists | 0.741 | 0.741 | +0.000 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `8384083a-c31b-4194-80ba-4d335a444918` | Pharmacists | 0.254 | 0.413 | +0.159 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `91060ff0-3eb5-4ddf-9edb-f6758b95499e` | Pharmacists | 0.400 | 0.418 | +0.018 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `403b9234-6299-4b5f-a106-70c1bc11ec4c` | Recreation Workers | 0.389 | 0.519 | +0.130 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `650adcb1-ed19-4f88-8117-77640f7b94b6` | Recreation Workers | 0.160 | 0.000 | -0.160 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `116e791e-890c-42b1-ba90-1db02e8bfd45` | Registered Nurses | 0.562 | 0.609 | +0.047 | None |  |
| `gdpval_batch_gemma4_clean_v3_policy_off` | `dd724c67-8118-4b99-ab50-4761af705c3b` | Registered Nurses | 0.000 | 0.764 | +0.764 | None |  |
| `gdpval_batch_gemma4_clean_v4_policy_off` | `f9a1c16c-53fd-4c8f-88cc-5c325ec2f0bb` | Audio and Video Technicians | 0.392 | 0.139 | -0.253 | None |  |
| `gdpval_batch_gemma4_clean_v4_policy_off` | `cebf301e-5ea7-41ae-b117-ad8f43e7ac22` | Computer and Information Systems Managers | 0.581 | 0.548 | -0.033 | None |  |
| `gdpval_batch_gemma4_clean_v4_policy_off` | `ec591973-04d5-48c0-981c-1ab2fcec2dc1` | First-Line Supervisors of Non-Retail Sales Workers | 0.727 | 0.779 | +0.052 | None |  |
| `gdpval_batch_gemma4_clean_v4_policy_off` | `8a7b6fca-60cc-4ae3-b649-971753cbf8b9` | Industrial Engineers | 0.000 | 0.050 | +0.050 | None |  |
| `gdpval_batch_gemma4_clean_v4_policy_off` | `f1be6436-ffff-4fee-9e66-d550291a1735` | Medical Secretaries and Administrative Assistants | 0.108 | 0.068 | -0.040 | None |  |
| `gdpval_batch_gemma4_clean_v4_policy_off` | `81db15ff-ceea-4f63-a1cd-06dc88114709` | Medical and Health Services Managers | 0.812 | 0.667 | -0.145 | None |  |
| `gdpval_batch_gemma4_clean_v4_policy_off` | `f9f82549-fdde-4462-aff8-e70fba5b8c66` | Private Detectives and Investigators | 0.455 | 0.545 | +0.090 | None |  |
| `gdpval_batch_gemma4_clean_v4_policy_off` | `46bc7238-3501-4839-b989-e2bd47853676` | Real Estate Brokers | 0.269 | 0.209 | -0.060 | None |  |
| `gdpval_batch_gemma4_clean_v4_policy_off` | `9efbcd35-186d-49b6-ac24-28ee2bc9a263` | Securities, Commodities, and Financial Services Sales Agents | 0.539 | 0.237 | -0.302 | None |  |
| `gdpval_batch_gemma4_clean_v4_policy_off` | `a4a9195c-5ebe-4b8d-a0c2-4a6b7a49da8b` | Shipping, Receiving, and Inventory Clerks | 0.242 | 0.790 | +0.548 | None |  |
