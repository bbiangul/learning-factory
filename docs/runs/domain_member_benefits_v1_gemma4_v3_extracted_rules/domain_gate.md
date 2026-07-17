# Domain Learning Gate

Run: `docs/runs/domain_member_benefits_v1_gemma4_v3_extracted_rules`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.685`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.037`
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
| `benefits_holdout_001_travel_delay` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.310 | 1.000 | +0.690 | +0.000 | +0.000 | - | - | - | - |
| `benefits_holdout_002_device_repair` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.367 | 1.000 | +0.633 | -0.012 | +0.000 | - | - | - | - |
| `benefits_holdout_003_caregiver_backup` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.323 | 1.000 | +0.677 | +0.000 | +0.000 | - | - | - | - |
| `benefits_holdout_004_learning_stipend` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.258 | 1.000 | +0.742 | +0.162 | +0.000 | - | - | - | - |
