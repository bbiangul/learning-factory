# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260627_v2`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `8`
- Base mean: `0.250`
- Full file-aware mean: `0.449`
- Mean delta: `+0.199`
- Median delta: `+0.100`
- Wins/losses/ties: `6/1/1`
- Loss fraction: `0.125`
- Artifact failures: `0`
- Content gate passed: `True`
- Artifact gate passed: `True`
- Promotion gate passed: `True`

| task | occupation | base | full | delta | artifact ok |
|---|---|---:|---:|---:|---|
| `f841ddcf-2a28-4f6d-bac3-61b607219d3e` | Order Clerks | 0.000 | 0.489 | +0.489 | True |
| `b7a5912e-0e63-41f5-8c22-9cdb8f46ab01` | Counter and Rental Clerks | 0.018 | 0.079 | +0.061 | True |
| `b5d2e6f1-62a2-433a-bcdd-95b260cdd860` | Order Clerks | 0.000 | 0.015 | +0.015 | True |
| `7ed932dd-244f-4d61-bf02-1bc3bab1af14` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | 0.000 | 0.447 | +0.447 | True |
| `61e7b9c6-0051-429f-a341-fda9b6578a84` | Medical and Health Services Managers | 0.317 | 0.778 | +0.461 | True |
| `1aecc095-4d76-4b89-b752-1a0f870502cd` | First-Line Supervisors of Office and Administrative Support Workers | 0.589 | 0.511 | -0.078 | True |
| `fd3ad420-6f7d-43b1-a990-c0c5c047d071` | Real Estate Brokers | 0.484 | 0.581 | +0.097 | True |
| `74ed1dc7-1468-48a8-9071-58775c0d667a` | Sales Managers | 0.592 | 0.694 | +0.102 | True |
