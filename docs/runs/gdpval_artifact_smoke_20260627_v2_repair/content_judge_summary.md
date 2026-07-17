# GDPval Artifact-Smoke Content Check

Run: `docs/runs/gdpval_artifact_smoke_20260627_v2_repair`
Judge: `unsloth/gemma-3-12b-it`

Scope: repair-validation tail check, not a clean promotion batch.

- Cases: `16`
- Base mean: `0.400`
- Full mean: `0.475`
- Mean delta: `+0.076`
- Median delta: `+0.072`
- Wins/losses/ties: `9/3/4`
- Loss fraction: `0.188`
- Artifact failures: `0`
- Content gate passed: `True`
- Artifact gate passed: `True`
- Combined gate passed: `True`

| task | occupation | base | full | delta | artifact ok |
|---|---|---:|---:|---:|---|
| `a10ec48c-168e-476c-8fe3-23b2a5f616ac` | Concierges | 0.314 | 0.229 | -0.085 | True |
| `a0ef404e-82a6-4507-bff1-633d7c8e0004` | Counter and Rental Clerks | 0.603 | 0.724 | +0.121 | True |
| `f3351922-dbdd-45da-85c5-e7110696bbe5` | Customer Service Representatives | 0.647 | 0.624 | -0.023 | True |
| `a1963a68-1bea-4bb1-b7e0-145c92a57449` | Financial Managers | 0.621 | 0.379 | -0.242 | True |
| `8c823e32-537c-42b2-84ba-635d63c2853a` | First-Line Supervisors of Police and Detectives | 0.413 | 0.524 | +0.111 | True |
| `bd72994f-5659-4084-9fab-fc547d1efe3b` | First-Line Supervisors of Retail Sales Workers | 0.241 | 0.414 | +0.173 | True |
| `a97369c7-e5cf-40ca-99e8-d06f81c57d53` | Lawyers | 0.992 | 0.944 | -0.048 | True |
| `5e2b6aab-f9fb-4dd6-a1a5-874ef1743909` | Mechanical Engineers | 0.397 | 0.456 | +0.059 | True |
| `6241e678-4ba3-4831-b3c7-78412697febc` | Producers and Directors | 0.368 | 0.454 | +0.086 | True |
| `02aa1805-c658-4069-8a6a-02dec146063a` | Project Management Specialists | 0.000 | 0.674 | +0.674 | True |
| `a99d85fc-eff8-48d2-a7d4-42a75d62f18d` | Property, Real Estate, and Community Association Managers | 0.000 | 0.221 | +0.221 | True |
| `5ad0c554-a7a2-48cd-b41a-ebc1bff4a9de` | Real Estate Sales Agents | 0.127 | 0.286 | +0.159 | True |
| `b3573f20-5d3e-4954-948f-9461fda693d2` | Sales Managers | 0.568 | 0.676 | +0.108 | True |
| `ab81b076-e5d8-473a-9bdb-7ea7c38f6ebc` | Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products | 0.673 | 0.673 | +0.000 | True |
| `b57efde3-26d6-4742-bbff-2b63c43b4baa` | Sales Representatives, Wholesale and Manufacturing, Technical and Scientific Products | 0.000 | 0.000 | +0.000 | True |
| `4122f866-01fa-400b-904d-fa171cdab7c7` | Software Developers | 0.432 | 0.329 | -0.103 | True |
