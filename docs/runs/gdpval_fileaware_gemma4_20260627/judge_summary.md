# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260627`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `8`
- Base mean: `0.297`
- Full file-aware mean: `0.558`
- Mean delta: `+0.261`
- Median delta: `+0.232`
- Wins/losses/ties: `5/2/1`
- Loss fraction: `0.250`
- Artifact failures: `1`
- Content gate passed: `True`
- Artifact gate passed: `False`
- Promotion gate passed: `False`

| task | occupation | base | full | delta | artifact ok |
|---|---|---:|---:|---:|---|
| `1e5a1d7f-12c1-48c6-afd9-82257b3f2409` | Property, Real Estate, and Community Association Managers | 0.758 | 0.121 | -0.637 | True |
| `d4525420-a427-4ef2-b4e9-2dcc2d31b3b6` | First-Line Supervisors of Retail Sales Workers | 0.000 | 0.941 | +0.941 | True |
| `b39a5aa7-cd1b-47ad-b249-90afd22f8f21` | Financial Managers | 0.000 | 0.194 | +0.194 | True |
| `0ed38524-a4ad-405f-9dee-7b2252659aad` | Customer Service Representatives | 0.000 | 0.269 | +0.269 | True |
| `4c4dc603-c21c-4284-8fb1-1b827c1fddf4` | Securities, Commodities, and Financial Services Sales Agents | 0.096 | 0.654 | +0.558 | False |
| `fd6129bd-f095-429b-873c-dcc3137be2c3` | Project Management Specialists | 0.698 | 0.453 | -0.245 | True |
| `8c8fc328-69fc-4559-a13f-82087baef0a1` | Film and Video Editors | 0.000 | 0.961 | +0.961 | True |
| `6436ff9e-c5f2-47ba-9aaa-49d89b0594ab` | General and Operations Managers | 0.825 | 0.873 | +0.048 | True |
