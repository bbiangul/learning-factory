# Domain Learning Gate

Run: `docs/runs/domain_founder_comms_v2_augmented_style_gemma4_v1_attention_weights`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.429`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `-0.028`
- Full+adapter vs full mean delta: `-0.024`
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
| `founder_holdout_001_churn_spike` | `full_repaired` | `full_with_adapter` | 0.469 | 0.875 | +0.406 | +0.031 | -0.031 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_002_pricing_pilot` | `full` | `full_with_adapter_repaired` | 0.452 | 0.935 | +0.483 | -0.064 | +0.000 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_003_mobile_reliability` | `full_repaired` | `full_with_adapter_repaired` | 0.387 | 0.871 | +0.484 | -0.078 | -0.065 | - | - | full_selected, full_with_adapter_selected | - |
| `founder_holdout_004_hiring_tradeoff` | `full_repaired` | `full_with_adapter_repaired` | 0.594 | 0.938 | +0.344 | +0.000 | +0.000 | - | - | full_selected, full_with_adapter_selected | - |
