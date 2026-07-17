# Domain Learning Gate

Run: `docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v2_factlock_repair`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.389`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.022`
- Full+adapter vs full mean delta: `-0.033`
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
| `founder_holdout_001_churn_spike` | `full_repaired` | `full_with_adapter_repaired` | 0.441 | 0.853 | +0.412 | +0.059 | +0.029 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_002_pricing_pilot` | `full_repaired` | `full_with_adapter` | 0.457 | 0.971 | +0.514 | +0.099 | -0.228 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_003_mobile_reliability` | `full_repaired` | `full_with_adapter_repaired` | 0.415 | 0.780 | +0.365 | +0.000 | -0.097 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_004_hiring_tradeoff` | `full` | `full_with_adapter` | 0.514 | 0.778 | +0.264 | -0.070 | +0.166 | - | - | full_selected, full_with_adapter_selected | - |
