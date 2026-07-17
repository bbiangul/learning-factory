# GDPval File-Aware Batch Judge

Run: `docs/runs/gdpval_fileaware_gemma4_20260628_v13_detector_drift5`
Judge: `unsloth/gemma-3-12b-it`

- Cases: `5`

| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |
|---|---:|---:|---:|---:|---:|---|
| `base` | 0.372 | - | - | - | - | - |
| `attachment_artifact` | 0.598 | +0.226 | +0.163 | 3/0/2 | 0 | True |
| `attachment_only` | 0.609 | +0.237 | +0.111 | 3/0/2 | 0 | True |
| `full_fileaware` | 0.513 | +0.141 | +0.159 | 3/1/1 | 0 | True |

| task | occupation | base | attachment_artifact | attachment_only | full_fileaware | deltas vs base | artifact ok |
|---|---|---:|---:|---:|---:|---|---|
| `a45bc83b-22f9-4def-8d89-9c5661b2b86f` | Computer and Information Systems Managers | 0.460 | 0.425 | 0.494 | 0.402 | attachment_only +0.034, attachment_artifact -0.035, full_fileaware -0.058 | attachment_artifact=True, full_fileaware=True |
| `aa071045-bcb0-4164-bb85-97245d56287e` | Counter and Rental Clerks | 0.372 | 0.628 | 0.640 | 0.698 | attachment_only +0.268, attachment_artifact +0.256, full_fileaware +0.326 | attachment_artifact=True, full_fileaware=True |
| `1137e2bb-bdf9-4876-b572-f29b7de5e595` | Order Clerks | 0.138 | 0.912 | 0.912 | 0.100 | attachment_only +0.774, attachment_artifact +0.774, full_fileaware -0.038 | attachment_artifact=True, full_fileaware=True |
| `46fc494e-a24f-45ce-b099-851d5c181fd4` | Mechanical Engineers | 0.222 | 0.385 | 0.333 | 0.538 | attachment_only +0.111, attachment_artifact +0.163, full_fileaware +0.316 | attachment_artifact=True, full_fileaware=True |
| `4c18ebae-dfaa-4b76-b10c-61fcdf26734c` | Compliance Officers | 0.667 | 0.638 | 0.667 | 0.826 | attachment_only +0.000, attachment_artifact -0.029, full_fileaware +0.159 | attachment_artifact=True, full_fileaware=True |
