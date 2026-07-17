# Domain Learning Gate

Run: `docs/runs/domain_analytics_sql_v1_gemma4_v4_mlp_weights`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.667`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `-0.025`
- Full+adapter vs full mean delta: `-0.036`
- Artifact failure tasks: `0`
- Executable failure tasks: `0`
- Strict domain failure tasks: `4`
- Meta failure tasks: `2`
- System score gate passed: `True`
- System learning gate passed: `False`
- Weights gate passed: `False`
- Production quality gate passed: `False`

## Rows

| task | selected full | selected full+adapter | base | full | full-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| `analytics_holdout_001_activation_channel` | `full_sql_tool` | `full_with_adapter_sql_tool` | 0.296 | 1.000 | +0.704 | -0.037 | -0.037 | - | - | full_with_adapter_selected | - |
| `analytics_holdout_002_revenue_plan_channel` | `full_sql_tool` | `full_with_adapter_sql_tool` | 0.281 | 0.969 | +0.688 | +0.026 | +0.031 | - | - | full_selected | full_selected |
| `analytics_holdout_003_support_sla` | `full_sql_tool` | `full_with_adapter_repaired` | 0.370 | 1.000 | +0.630 | -0.044 | -0.037 | - | - | full_with_adapter_selected | - |
| `analytics_holdout_004_inventory_reorder` | `full_sql_tool` | `full_with_adapter_sql_tool` | 0.290 | 0.935 | +0.645 | -0.045 | -0.102 | - | - | full_selected, full_with_adapter_selected | full_selected |
