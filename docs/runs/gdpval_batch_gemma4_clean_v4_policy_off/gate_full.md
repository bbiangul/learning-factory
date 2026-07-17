# GDPval Factory Gate

Run: `docs/runs/gdpval_batch_gemma4_clean_v4_policy_off`
Lane: `full`

- Mean delta: `+0.127`
- Median delta: `+0.043`
- Wins: `4/10`
- Losses: `1/10` (`0.100`)
- Artifact validation failures: `2`
- Content gate passed: `True`
- Artifact gate passed: `False`
- Promotion gate passed: `False`

| task | occupation | base | lane | delta | artifact ok | issues |
|---|---|---:|---:|---:|---|---|
| `f9a1c16c-53fd-4c8f-88cc-5c325ec2f0bb` | Audio and Video Technicians | 0.392 | 0.937 | +0.545 | True |  |
| `cebf301e-5ea7-41ae-b117-ad8f43e7ac22` | Computer and Information Systems Managers | 0.581 | 0.548 | -0.033 | True |  |
| `ec591973-04d5-48c0-981c-1ab2fcec2dc1` | First-Line Supervisors of Non-Retail Sales Workers | 0.727 | 0.818 | +0.091 | True |  |
| `8a7b6fca-60cc-4ae3-b649-971753cbf8b9` | Industrial Engineers | 0.000 | 0.600 | +0.600 | True |  |
| `f1be6436-ffff-4fee-9e66-d550291a1735` | Medical Secretaries and Administrative Assistants | 0.108 | 0.068 | -0.040 | False | meta_or_refusal_language |
| `81db15ff-ceea-4f63-a1cd-06dc88114709` | Medical and Health Services Managers | 0.812 | 0.855 | +0.043 | True |  |
| `f9f82549-fdde-4462-aff8-e70fba5b8c66` | Private Detectives and Investigators | 0.455 | 0.636 | +0.181 | True |  |
| `46bc7238-3501-4839-b989-e2bd47853676` | Real Estate Brokers | 0.269 | 0.313 | +0.044 | False | meta_or_refusal_language |
| `9efbcd35-186d-49b6-ac24-28ee2bc9a263` | Securities, Commodities, and Financial Services Sales Agents | 0.539 | 0.342 | -0.197 | True |  |
| `a4a9195c-5ebe-4b8d-a0c2-4a6b7a49da8b` | Shipping, Receiving, and Inventory Clerks | 0.242 | 0.274 | +0.032 | True |  |
