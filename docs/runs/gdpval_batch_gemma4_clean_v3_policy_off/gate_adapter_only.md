# GDPval Factory Gate

Run: `docs/runs/gdpval_batch_gemma4_clean_v3_policy_off`
Lane: `adapter_only`

- Mean delta: `+0.085`
- Median delta: `+0.000`
- Wins: `4/14`
- Losses: `1/14` (`0.071`)
- Artifact validation failures: `0`
- Content gate passed: `False`
- Artifact gate passed: `True`
- Promotion gate passed: `False`

| task | occupation | base | lane | delta | artifact ok | issues |
|---|---|---:|---:|---:|---|---|
| `1b1ade2d-f9f6-4a04-baa5-aa15012b53be` | Buyers and Purchasing Agents | 0.812 | 0.783 | -0.029 | None |  |
| `93b336f3-61f3-4287-86d2-87445e1e0f90` | Buyers and Purchasing Agents | 0.579 | 0.868 | +0.289 | None |  |
| `a74ead3b-f67d-4b1c-9116-f6bb81b29d4f` | Child, Family, and School Social Workers | 0.294 | 0.294 | +0.000 | None |  |
| `bbe0a93b-ebf0-40b0-98dc-8d9243099034` | Child, Family, and School Social Workers | 0.222 | 0.198 | -0.024 | None |  |
| `36d567ba-e205-4313-9756-931c6e4691fe` | Compliance Officers | 0.333 | 0.333 | +0.000 | None |  |
| `7bbfcfe9-132d-4194-82bb-d6f29d001b01` | Compliance Officers | 0.245 | 0.245 | +0.000 | None |  |
| `60221cd0-686e-4a08-985e-d9bb2fa18501` | News Analysts, Reporters, and Journalists | 0.517 | 0.517 | +0.000 | None |  |
| `ef8719da-18e5-4bfe-b986-399652d77376` | News Analysts, Reporters, and Journalists | 0.741 | 0.741 | +0.000 | None |  |
| `8384083a-c31b-4194-80ba-4d335a444918` | Pharmacists | 0.254 | 0.413 | +0.159 | None |  |
| `91060ff0-3eb5-4ddf-9edb-f6758b95499e` | Pharmacists | 0.400 | 0.418 | +0.018 | None |  |
| `403b9234-6299-4b5f-a106-70c1bc11ec4c` | Recreation Workers | 0.389 | 0.519 | +0.130 | None |  |
| `650adcb1-ed19-4f88-8117-77640f7b94b6` | Recreation Workers | 0.160 | 0.000 | -0.160 | None |  |
| `116e791e-890c-42b1-ba90-1db02e8bfd45` | Registered Nurses | 0.562 | 0.609 | +0.047 | None |  |
| `dd724c67-8118-4b99-ab50-4761af705c3b` | Registered Nurses | 0.000 | 0.764 | +0.764 | None |  |
