# Domain Learning Gate

Run: `docs/runs/domain_analytics_sql_v1_gemma4_v1`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.448`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.064`
- Full+adapter vs full mean delta: `+0.076`
- Artifact failure tasks: `0`
- Executable failure tasks: `4`
- Strict domain failure tasks: `4`
- Meta failure tasks: `0`
- System score gate passed: `True`
- System learning gate passed: `False`
- Weights gate passed: `True`
- Production quality gate passed: `False`

## Rows

| task | selected full | selected full+adapter | base | full | full-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| `analytics_holdout_001_activation_channel` | `full` | `full_with_adapter_repaired` | 0.318 | 0.741 | +0.423 | +0.106 | +0.037 | - | full_selected, full_with_adapter_selected | full_selected, full_with_adapter_selected | - |
| `analytics_holdout_002_revenue_plan_channel` | `full_repaired` | `full_with_adapter_repaired` | 0.281 | 0.742 | +0.461 | +0.064 | +0.097 | - | full_selected, full_with_adapter_selected | full_selected, full_with_adapter_selected | - |
| `analytics_holdout_003_support_sla` | `full_repaired` | `full_with_adapter_repaired` | 0.455 | 0.852 | +0.397 | +0.085 | +0.037 | - | full_selected, full_with_adapter_selected | full_selected, full_with_adapter_selected | - |
| `analytics_holdout_004_inventory_reorder` | `full` | `full_with_adapter_repaired` | 0.258 | 0.767 | +0.509 | +0.000 | +0.133 | - | full_selected | full_selected, full_with_adapter_selected | - |
