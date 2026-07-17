# Domain Learning Gate

Run: `docs/runs/domain_analytics_sql_v1_gemma4_v3_sql_tool`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.668`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.084`
- Full+adapter vs full mean delta: `-0.008`
- Artifact failure tasks: `0`
- Executable failure tasks: `0`
- Strict domain failure tasks: `1`
- Meta failure tasks: `1`
- System score gate passed: `True`
- System learning gate passed: `False`
- Weights gate passed: `False`
- Production quality gate passed: `False`

## Rows

| task | selected full | selected full+adapter | base | full | full-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| `analytics_holdout_001_activation_channel` | `full_sql_tool` | `full_with_adapter_sql_tool` | 0.318 | 1.000 | +0.682 | +0.124 | +0.000 | - | - | - | - |
| `analytics_holdout_002_revenue_plan_channel` | `full_sql_tool` | `full_with_adapter_sql_tool` | 0.281 | 1.000 | +0.719 | +0.051 | +0.000 | - | - | - | - |
| `analytics_holdout_003_support_sla` | `full_sql_tool` | `full_with_adapter_sql_tool` | 0.429 | 1.000 | +0.571 | +0.115 | +0.000 | - | - | - | - |
| `analytics_holdout_004_inventory_reorder` | `full_repaired` | `full_with_adapter_repaired` | 0.300 | 1.000 | +0.700 | +0.045 | -0.032 | - | - | full_with_adapter_selected | full_with_adapter_selected |
