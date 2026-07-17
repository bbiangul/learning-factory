# Domain Learning Gate

Run: `docs/runs/domain_member_benefits_v2_perturbed_policy_gemma4_v1`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.653`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.014`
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
| `benefits_holdout_001_travel_delay` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.310 | 1.000 | +0.690 | -0.034 | +0.000 | - | - | - | - |
| `benefits_holdout_002_device_repair` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.367 | 1.000 | +0.633 | +0.104 | +0.000 | - | - | - | - |
| `benefits_holdout_003_caregiver_backup` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.290 | 1.000 | +0.710 | +0.000 | +0.000 | - | - | - | - |
| `benefits_holdout_004_learning_stipend` | `full_extracted_decision_tool` | `full_with_adapter_extracted_decision_tool` | 0.419 | 1.000 | +0.581 | -0.014 | +0.000 | - | - | - | - |
