# Domain Learning Gate

Run: `docs/runs/domain_analytics_sql_v1_gemma4_v5_strict_production_selection`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.691`
- Production-selected vs base mean delta: `+0.691`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `-0.025`
- Full+adapter vs full mean delta: `-0.043`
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
| `analytics_holdout_001_activation_channel` | `full_sql_tool` | `full_with_adapter_sql_tool` | `full_selected` | 0.296 | 1.000 | 1.000 | +0.704 | +0.704 | -0.037 | -0.037 | - | - | full_with_adapter_selected | - |
| `analytics_holdout_002_revenue_plan_channel` | `full_sql_tool` | `full_with_adapter_sql_tool` | `full_selected` | 0.281 | 1.000 | 1.000 | +0.719 | +0.719 | +0.026 | +0.000 | - | - | - | - |
| `analytics_holdout_003_support_sla` | `full_sql_tool` | `full_with_adapter_repaired` | `full_selected` | 0.370 | 1.000 | 1.000 | +0.630 | +0.630 | -0.044 | -0.037 | - | - | full_with_adapter_selected | - |
| `analytics_holdout_004_inventory_reorder` | `full_sql_tool` | `full_with_adapter_sql_tool` | `full_selected` | 0.290 | 1.000 | 1.000 | +0.710 | +0.710 | -0.045 | -0.100 | - | - | full_with_adapter_selected | - |
