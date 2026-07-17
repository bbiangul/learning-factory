# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v23_memory_pilot12`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `12`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.391 | - | - | - | - | - |
| `full_fileaware` | 0.599 | +0.207 | +0.239 | 9/2/1 | 1 | False |
| `memory_fileaware` | 0.573 | +0.182 | +0.131 | 8/2/2 | 0 | True |

| task | occupation | base | full_fileaware | memory_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---:|---|---|
| `2ea2e5b5-257f-42e6-a7dc-93763f28b19d` | Computer and Information Systems Managers | 0.459 | 0.376 | 0.424 | full_fileaware -0.083, memory_fileaware -0.035 | full_fileaware=True, memory_fileaware=True |
| `4c4dc603-c21c-4284-8fb1-1b827c1fddf4` | Securities, Commodities, and Financial Services Sales Agents | 0.096 | 0.462 | 0.731 | full_fileaware +0.366, memory_fileaware +0.635 | full_fileaware=False, memory_fileaware=True |
| `74ed1dc7-1468-48a8-9071-58775c0d667a` | Sales Managers | 0.551 | 0.755 | 0.939 | full_fileaware +0.204, memory_fileaware +0.388 | full_fileaware=True, memory_fileaware=True |
| `b5d2e6f1-62a2-433a-bcdd-95b260cdd860` | Order Clerks | 0.000 | 0.323 | 0.062 | full_fileaware +0.323, memory_fileaware +0.062 | full_fileaware=True, memory_fileaware=True |
| `19403010-3e5c-494e-a6d3-13594e99f6af` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | 0.000 | 0.435 | 0.532 | full_fileaware +0.435, memory_fileaware +0.532 | full_fileaware=True, memory_fileaware=True |
| `3a4c347c-4aec-43c7-9a54-eb1f816ab1f9` | Editors | 0.770 | 0.595 | 0.662 | full_fileaware -0.175, memory_fileaware -0.108 | full_fileaware=True, memory_fileaware=True |
| `6974adea-8326-43fa-8187-2724b15d9546` | News Analysts, Reporters, and Journalists | 0.565 | 0.967 | 0.707 | full_fileaware +0.402, memory_fileaware +0.142 | full_fileaware=True, memory_fileaware=True |
| `b78fd844-db76-448e-a783-5e9877cb74c2` | Financial Managers | 0.763 | 0.842 | 0.882 | full_fileaware +0.079, memory_fileaware +0.119 | full_fileaware=True, memory_fileaware=True |
| `8c8fc328-69fc-4559-a13f-82087baef0a1` | Film and Video Editors | 0.824 | 1.000 | 1.000 | full_fileaware +0.176, memory_fileaware +0.176 | full_fileaware=True, memory_fileaware=True |
| `b39a5aa7-cd1b-47ad-b249-90afd22f8f21` | Financial Managers | 0.000 | 0.274 | 0.403 | full_fileaware +0.274, memory_fileaware +0.403 | full_fileaware=True, memory_fileaware=True |
| `d7cfae6f-4a82-4289-955e-c799dfe1e0f4` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | 0.032 | 0.532 | 0.032 | full_fileaware +0.500, memory_fileaware +0.000 | full_fileaware=True, memory_fileaware=True |
| `24d1e93f-9018-45d4-b522-ad89dfd78079` | Buyers and Purchasing Agents | 0.634 | 0.622 | 0.500 | full_fileaware -0.012, memory_fileaware -0.134 | full_fileaware=True, memory_fileaware=True |
