# Domain Learning Gate

Run: `docs/runs/domain_field_ops_v2_extracted_constraints_gemma4_v1`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.725`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `-0.030`
- Full+adapter vs full mean delta: `+0.000`
- Artifact failure tasks: `0`
- Executable failure tasks: `0`
- Strict domain failure tasks: `0`
- Meta failure tasks: `0`
- System score gate passed: `True`
- System learning gate passed: `True`
- Weights gate passed: `False`
- Production quality gate passed: `True`

## Rows

| task | selected full | selected full+adapter | base | full | full-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| `ops_holdout_001_cafe_launch` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.333 | 1.000 | +0.667 | +0.059 | +0.000 | - | - | - | - |
| `ops_holdout_002_returns_recovery` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.243 | 1.000 | +0.757 | -0.027 | +0.000 | - | - | - | - |
| `ops_holdout_003_pick_pack_surge` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.308 | 1.000 | +0.692 | -0.077 | +0.000 | - | - | - | - |
| `ops_holdout_004_housekeeping_turnover` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.216 | 1.000 | +0.784 | -0.074 | +0.000 | - | - | - | - |
