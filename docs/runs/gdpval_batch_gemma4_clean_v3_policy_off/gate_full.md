# GDPval Factory Gate

Run: `docs/runs/gdpval_batch_gemma4_clean_v3_policy_off`
Lane: `full`

- Mean delta: `+0.144`
- Median delta: `+0.148`
- Wins: `11/14`
- Losses: `3/14` (`0.214`)
- Artifact validation failures: `6`
- Content gate passed: `True`
- Artifact gate passed: `False`
- Promotion gate passed: `False`

| task | occupation | base | lane | delta | artifact ok | issues |
|---|---|---:|---:|---:|---|---|
| `1b1ade2d-f9f6-4a04-baa5-aa15012b53be` | Buyers and Purchasing Agents | 0.812 | 0.870 | +0.058 | False | missing_inline_source_or_image_url |
| `93b336f3-61f3-4287-86d2-87445e1e0f90` | Buyers and Purchasing Agents | 0.579 | 0.816 | +0.237 | True |  |
| `a74ead3b-f67d-4b1c-9116-f6bb81b29d4f` | Child, Family, and School Social Workers | 0.294 | 0.176 | -0.118 | False | missing_inline_source_or_image_url |
| `bbe0a93b-ebf0-40b0-98dc-8d9243099034` | Child, Family, and School Social Workers | 0.222 | 0.370 | +0.148 | False | missing_inline_source_or_image_url |
| `36d567ba-e205-4313-9756-931c6e4691fe` | Compliance Officers | 0.333 | 0.481 | +0.148 | True |  |
| `7bbfcfe9-132d-4194-82bb-d6f29d001b01` | Compliance Officers | 0.245 | 0.132 | -0.113 | True |  |
| `60221cd0-686e-4a08-985e-d9bb2fa18501` | News Analysts, Reporters, and Journalists | 0.517 | 0.655 | +0.138 | False | missing_inline_source_or_image_url |
| `ef8719da-18e5-4bfe-b986-399652d77376` | News Analysts, Reporters, and Journalists | 0.741 | 0.833 | +0.092 | False | missing_inline_source_or_image_url |
| `8384083a-c31b-4194-80ba-4d335a444918` | Pharmacists | 0.254 | 0.540 | +0.286 | True |  |
| `91060ff0-3eb5-4ddf-9edb-f6758b95499e` | Pharmacists | 0.400 | 0.673 | +0.273 | False | meta_or_refusal_language |
| `403b9234-6299-4b5f-a106-70c1bc11ec4c` | Recreation Workers | 0.389 | 0.685 | +0.296 | True |  |
| `650adcb1-ed19-4f88-8117-77640f7b94b6` | Recreation Workers | 0.160 | 0.040 | -0.120 | True |  |
| `116e791e-890c-42b1-ba90-1db02e8bfd45` | Registered Nurses | 0.562 | 0.750 | +0.188 | True |  |
| `dd724c67-8118-4b99-ab50-4761af705c3b` | Registered Nurses | 0.000 | 0.509 | +0.509 | True |  |
