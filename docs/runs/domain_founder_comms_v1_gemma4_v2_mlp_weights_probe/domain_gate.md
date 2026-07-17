# Domain Learning Gate

Run: `docs/runs/domain_founder_comms_v1_gemma4_v2_mlp_weights_probe`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.385`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.001`
- Full+adapter vs full mean delta: `-0.047`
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
| `founder_holdout_001_churn_spike` | `full_repaired` | `full_with_adapter` | 0.485 | 0.844 | +0.359 | -0.062 | -0.063 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_002_pricing_pilot` | `full_repaired` | `full_with_adapter_repaired` | 0.516 | 0.903 | +0.387 | -0.094 | -0.032 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_003_mobile_reliability` | `full_repaired` | `full_with_adapter_repaired` | 0.452 | 0.806 | +0.354 | +0.161 | +0.000 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_004_hiring_tradeoff` | `full` | `full_with_adapter_repaired` | 0.500 | 0.938 | +0.438 | +0.000 | -0.094 | - | - | full_selected, full_with_adapter_selected | - |
