# Domain Learning Gate

Run: `docs/runs/domain_architect_studio_v1_gemma4_v1_smoke1`

## Aggregate

- Cases: `4`
- Full vs base mean delta: `+0.372`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.022`
- Full+adapter vs full mean delta: `+0.025`
- Artifact failure tasks: `0`
- Strict domain failure tasks: `4`
- Meta failure tasks: `1`
- System score gate passed: `True`
- System learning gate passed: `False`
- Weights gate passed: `False`
- Production quality gate passed: `False`

## Rows

| task | base | full | full-base | adapter+tools-tools | full+adapter-full | artifact failed | strict failed | meta failed |
|---|---:|---:|---:|---:|---:|---|---|---|
| `arch_holdout_001_rowhouse_annex` | 0.222 | 0.630 | +0.408 | +0.038 | +0.024 | - | full, full_with_adapter | full |
| `arch_holdout_002_micro_clinic` | 0.375 | 0.774 | +0.399 | +0.000 | +0.000 | - | full, full_with_adapter | - |
| `arch_holdout_003_warehouse_coworking` | 0.560 | 0.792 | +0.232 | +0.083 | +0.041 | - | full, full_with_adapter | - |
| `arch_holdout_004_youth_library` | 0.310 | 0.759 | +0.449 | -0.034 | +0.034 | - | full, full_with_adapter | - |
