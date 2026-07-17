# Domain Learning Gate

Run: `docs/runs/domain_field_ops_v1_gemma4_v1`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.446`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.000`
- Full+adapter vs full mean delta: `+0.077`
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
| `ops_holdout_001_cafe_launch` | `full_repaired` | `full_with_adapter_repaired` | 0.265 | 0.727 | +0.462 | -0.030 | +0.091 | - | - | full_selected, full_with_adapter_selected | - |
| `ops_holdout_002_returns_recovery` | `full` | `full_with_adapter` | 0.323 | 0.903 | +0.580 | -0.033 | -0.097 | - | - | full_selected, full_with_adapter_selected | - |
| `ops_holdout_003_pick_pack_surge` | `full_repaired` | `full_with_adapter_repaired` | 0.273 | 0.594 | +0.321 | +0.063 | +0.218 | - | - | full_selected, full_with_adapter_selected | - |
| `ops_holdout_004_housekeeping_turnover` | `full` | `full_with_adapter_repaired` | 0.258 | 0.677 | +0.419 | +0.000 | +0.097 | - | - | full_selected, full_with_adapter_selected | - |
