# GDPval File-Aware Batch

Model: `google/gemma-4-E4B-it`
Cases run: `12` of `12`

| lane | structural mean | delta vs base | artifact failures |
|---|---:|---:|---:|
| `base` | 0.280 | - | 0 |
| `full_fileaware` | 0.777 | +0.497 | 1 |
| `memory_fileaware` | 0.765 | +0.485 | 0 |

| task | occupation | requested | base structural | full_fileaware structural | memory_fileaware structural | artifact issues |
|---|---|---|---:|---:|---:|---|
| `2ea2e5b5-257f-42e6-a7dc-93763f28b19d` | Computer and Information Systems Managers | xlsx, pptx | 0.000 | 1.000 | 1.000 |  |
| `4c4dc603-c21c-4284-8fb1-1b827c1fddf4` | Securities, Commodities, and Financial Services Sales Agents | pdf | 0.000 | 1.000 | 1.000 | full_fileaware: pdf_page_count_mismatch |
| `74ed1dc7-1468-48a8-9071-58775c0d667a` | Sales Managers | docx | 0.500 | 1.000 | 1.000 |  |
| `b5d2e6f1-62a2-433a-bcdd-95b260cdd860` | Order Clerks | xlsx | 0.000 | 1.000 | 1.000 |  |
| `19403010-3e5c-494e-a6d3-13594e99f6af` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | xlsx | 0.931 | 0.966 | 0.966 |  |
| `3a4c347c-4aec-43c7-9a54-eb1f816ab1f9` | Editors | docx | 0.333 | 1.000 | 1.000 |  |
| `6974adea-8326-43fa-8187-2724b15d9546` | News Analysts, Reporters, and Journalists | docx | 0.000 | 0.000 | 0.000 |  |
| `b78fd844-db76-448e-a783-5e9877cb74c2` | Financial Managers | pdf | 0.182 | 0.955 | 0.818 |  |
| `8c8fc328-69fc-4559-a13f-82087baef0a1` | Film and Video Editors | docx | 0.154 | 1.000 | 1.000 |  |
| `b39a5aa7-cd1b-47ad-b249-90afd22f8f21` | Financial Managers | xlsx | 0.875 | 0.271 | 0.271 |  |
| `d7cfae6f-4a82-4289-955e-c799dfe1e0f4` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | xlsx | 0.321 | 1.000 | 1.000 |  |
| `24d1e93f-9018-45d4-b522-ad89dfd78079` | Buyers and Purchasing Agents | xlsx | 0.065 | 0.129 | 0.129 |  |
