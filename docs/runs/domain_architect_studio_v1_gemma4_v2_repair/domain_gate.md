# Domain Learning Gate

Run: `docs/runs/domain_architect_studio_v1_gemma4_v2_repair`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.380`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `-0.067`
- Full+adapter vs full mean delta: `-0.013`
- Artifact failure tasks: `0`
- Executable failure tasks: `0`
- Strict domain failure tasks: `4`
- Meta failure tasks: `0`
- System score gate passed: `True`
- System learning gate passed: `True`
- Weights gate passed: `False`
- Production quality gate passed: `False`

## Rows

| task | selected full | selected full+adapter | base | full | full-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| `arch_holdout_001_rowhouse_annex` | `full` | `full_with_adapter` | 0.242 | 0.656 | +0.414 | +0.000 | -0.062 | - | - | full_selected, full_with_adapter_selected | - |
| `arch_holdout_002_micro_clinic` | `full_repaired` | `full_with_adapter_repaired` | 0.375 | 0.903 | +0.528 | -0.226 | -0.032 | - | - | full_selected, full_with_adapter_selected | - |
| `arch_holdout_003_warehouse_coworking` | `full` | `full_with_adapter_repaired` | 0.560 | 0.792 | +0.232 | -0.042 | +0.041 | - | - | full_selected, full_with_adapter_selected | - |
| `arch_holdout_004_youth_library` | `full_repaired` | `full_with_adapter_repaired` | 0.448 | 0.793 | +0.345 | +0.000 | +0.000 | - | - | full_selected, full_with_adapter_selected | - |
