# Domain Learning Gate

Run: `docs/runs/domain_member_benefits_v1_gemma4_v1`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.651`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.037`
- Full+adapter vs full mean delta: `+0.020`
- Artifact failure tasks: `0`
- Executable failure tasks: `0`
- Strict domain failure tasks: `3`
- Meta failure tasks: `0`
- System score gate passed: `True`
- System learning gate passed: `True`
- Weights gate passed: `False`
- Production quality gate passed: `False`

## Rows

| task | selected full | selected full+adapter | base | full | full-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| `benefits_holdout_001_travel_delay` | `full_decision_tool` | `full_with_adapter_decision_tool` | 0.310 | 0.971 | +0.661 | +0.000 | -0.028 | - | - | full_selected, full_with_adapter_selected | - |
| `benefits_holdout_002_device_repair` | `full_decision_tool` | `full_with_adapter_decision_tool` | 0.367 | 1.000 | +0.633 | -0.012 | +0.000 | - | - | - | - |
| `benefits_holdout_003_caregiver_backup` | `full_decision_tool` | `full_with_adapter_decision_tool` | 0.323 | 0.946 | +0.623 | +0.000 | +0.054 | - | - | full_selected | - |
| `benefits_holdout_004_learning_stipend` | `full_decision_tool` | `full_with_adapter_decision_tool` | 0.258 | 0.947 | +0.689 | +0.162 | +0.053 | - | - | full_selected | - |
