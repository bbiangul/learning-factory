# Domain Learning Gate

Run: `docs/runs/domain_architect_studio_v1_gemma4_v3_constrained_production_selection`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.590`
- Production-selected vs base mean delta: `+0.590`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `-0.064`
- Full+adapter vs full mean delta: `+0.000`
- Artifact failure tasks: `0`
- Executable failure tasks: `0`
- Strict domain failure tasks: `0`
- Production strict failure tasks: `0`
- Meta failure tasks: `0`
- System score gate passed: `True`
- System learning gate passed: `True`
- Weights gate passed: `False`
- Production quality gate passed: `True`

## Rows

| task | selected full | selected full+adapter | production selected | base | full | production | full-base | production-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| `arch_holdout_001_rowhouse_annex` | `full_constrained_repaired` | `full_with_adapter_constrained_repaired` | `full_selected` | 0.242 | 1.000 | 1.000 | +0.758 | +0.758 | +0.000 | +0.000 | - | - | - | - |
| `arch_holdout_002_micro_clinic` | `full_constrained_repaired` | `full_with_adapter_constrained_repaired` | `full_selected` | 0.382 | 1.000 | 1.000 | +0.618 | +0.618 | -0.212 | +0.000 | - | - | - | - |
| `arch_holdout_003_warehouse_coworking` | `full_constrained_repaired` | `full_with_adapter_constrained_repaired` | `full_selected` | 0.560 | 1.000 | 1.000 | +0.440 | +0.440 | -0.042 | +0.000 | - | - | - | - |
| `arch_holdout_004_youth_library` | `full_constrained_repaired` | `full_with_adapter_constrained_repaired` | `full_selected` | 0.455 | 1.000 | 1.000 | +0.545 | +0.545 | +0.000 | +0.000 | - | - | - | - |
