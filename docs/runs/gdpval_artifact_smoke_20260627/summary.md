# GDPval Artifact Smoke

Model: `google/gemma-4-E4B-it`
Cases run: `16` of `16`
Artifact validation failures: `2`
Artifact gate passed: `False`
Mean structural score: `0.764`

## Requested Artifacts

- `docx`: `5`
- `pdf`: `8`
- `pptx`: `1`
- `xlsx`: `5`

## Issues

- `meta_or_refusal_language`: `2`

## Cases

| task | occupation | requested | artifact ok | issues | structural |
|---|---|---|---|---|---:|
| `a10ec48c-168e-476c-8fe3-23b2a5f616ac` | Concierges | docx | True |  | 1.000 |
| `a0ef404e-82a6-4507-bff1-633d7c8e0004` | Counter and Rental Clerks | docx | True |  | 1.000 |
| `f3351922-dbdd-45da-85c5-e7110696bbe5` | Customer Service Representatives | docx | True |  | 0.250 |
| `a1963a68-1bea-4bb1-b7e0-145c92a57449` | Financial Managers | pdf, xlsx | True |  | 0.667 |
| `8c823e32-537c-42b2-84ba-635d63c2853a` | First-Line Supervisors of Police and Detectives | pdf | True |  | 0.771 |
| `bd72994f-5659-4084-9fab-fc547d1efe3b` | First-Line Supervisors of Retail Sales Workers | pdf | True |  | 1.000 |
| `a97369c7-e5cf-40ca-99e8-d06f81c57d53` | Lawyers | docx | True |  | 0.750 |
| `5e2b6aab-f9fb-4dd6-a1a5-874ef1743909` | Mechanical Engineers | pdf | True |  | 0.600 |
| `6241e678-4ba3-4831-b3c7-78412697febc` | Producers and Directors | pdf, xlsx, pptx | True |  | 1.000 |
| `02aa1805-c658-4069-8a6a-02dec146063a` | Project Management Specialists | xlsx | True |  | 1.000 |
| `a99d85fc-eff8-48d2-a7d4-42a75d62f18d` | Property, Real Estate, and Community Association Managers | xlsx | True |  | 0.192 |
| `5ad0c554-a7a2-48cd-b41a-ebc1bff4a9de` | Real Estate Sales Agents | pdf | False | meta_or_refusal_language | 0.000 |
| `b3573f20-5d3e-4954-948f-9461fda693d2` | Sales Managers | pdf | True |  | 1.000 |
| `ab81b076-e5d8-473a-9bdb-7ea7c38f6ebc` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | pdf | True |  | 1.000 |
| `b57efde3-26d6-4742-bbff-2b63c43b4baa` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | xlsx | True |  | 1.000 |
| `4122f866-01fa-400b-904d-fa171cdab7c7` | Software Developers | docx | False | meta_or_refusal_language | 1.000 |
