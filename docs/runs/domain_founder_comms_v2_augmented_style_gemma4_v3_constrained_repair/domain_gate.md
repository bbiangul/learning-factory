# Domain Learning Gate

Run: `docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v3_constrained_repair`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.486`
- Production-selected vs base mean delta: `+0.515`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.058`
- Full+adapter vs full mean delta: `+0.021`
- Artifact failure tasks: `0`
- Executable failure tasks: `0`
- Strict domain failure tasks: `3`
- Production strict failure tasks: `0`
- Meta failure tasks: `0`
- System score gate passed: `True`
- System learning gate passed: `True`
- Weights gate passed: `False`
- Production quality gate passed: `True`

## Rows

| task | selected full | selected full+adapter | production selected | base | full | production | full-base | production-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| `founder_holdout_001_churn_spike` | `full_constrained_repaired` | `full_with_adapter_constrained_repaired` | `full_with_adapter_selected` | 0.441 | 0.941 | 1.000 | +0.500 | +0.559 | +0.059 | +0.059 | - | - | full_selected | - |
| `founder_holdout_002_pricing_pilot` | `full_constrained_repaired` | `full_with_adapter_constrained_repaired` | `full_selected` | 0.528 | 1.000 | 1.000 | +0.472 | +0.472 | +0.182 | -0.029 | - | - | full_with_adapter_selected | - |
| `founder_holdout_003_mobile_reliability` | `full_constrained_repaired` | `full_with_adapter_constrained_repaired` | `full_selected` | 0.415 | 1.000 | 1.000 | +0.585 | +0.585 | -0.082 | +0.000 | - | - | - | - |
| `founder_holdout_004_hiring_tradeoff` | `full_constrained_repaired` | `full_with_adapter_constrained_repaired` | `full_with_adapter_selected` | 0.556 | 0.944 | 1.000 | +0.388 | +0.444 | +0.072 | +0.056 | - | - | full_selected | - |
