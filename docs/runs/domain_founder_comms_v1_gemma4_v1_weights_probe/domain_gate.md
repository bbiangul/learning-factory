# Domain Learning Gate

Run: `docs/runs/domain_founder_comms_v1_gemma4_v1_weights_probe`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.440`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `-0.000`
- Full+adapter vs full mean delta: `+0.000`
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
| `founder_holdout_001_churn_spike` | `full` | `full_with_adapter_repaired` | 0.531 | 0.906 | +0.375 | +0.015 | -0.031 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_002_pricing_pilot` | `full_repaired` | `full_with_adapter_repaired` | 0.438 | 0.903 | +0.465 | +0.046 | +0.032 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_003_mobile_reliability` | `full` | `full_with_adapter_repaired` | 0.387 | 0.839 | +0.452 | +0.000 | +0.000 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_004_hiring_tradeoff` | `full` | `full_with_adapter_repaired` | 0.469 | 0.938 | +0.469 | -0.062 | +0.000 | - | - | full_selected, full_with_adapter_selected | - |
