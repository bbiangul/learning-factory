# Domain Learning Gate

Run: `docs/runs/domain_analytics_sql_v1_gemma4_v6_split_clean`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.640`
- Production-selected vs base mean delta: `+0.649`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `-0.047`
- Full+adapter vs full mean delta: `-0.015`
- Artifact failure tasks: `0`
- Executable failure tasks: `0`
- Strict domain failure tasks: `3`
- Production strict failure tasks: `0`
- Production artifact failure tasks: `0`
- Production executable failure tasks: `0`
- Production meta failure tasks: `0`
- Meta failure tasks: `1`
- System score gate passed: `True`
- System learning gate passed: `False`
- Weights gate passed: `False`
- Production quality gate passed: `True`

## Rows

| task | selected full | selected full+adapter | production selected | base | full | production | full-base | production-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| `analytics_holdout_001_activation_channel` | `full_sql_tool` | `full_with_adapter_sql_tool` | `full_selected` | 0.357 | 1.000 | 1.000 | +0.643 | +0.643 | -0.037 | +0.000 | - | - | - | - |
| `analytics_holdout_002_revenue_plan_channel` | `full_sql_tool` | `full_with_adapter_sql_tool` | `full_selected` | 0.391 | 1.000 | 1.000 | +0.609 | +0.609 | -0.023 | -0.031 | - | - | full_with_adapter_selected | full_with_adapter_selected |
| `analytics_holdout_003_support_sla` | `full_sql_tool` | `full_with_adapter_sql_tool` | `full_with_adapter_selected` | 0.364 | 0.963 | 1.000 | +0.599 | +0.636 | -0.152 | +0.037 | - | - | full_selected | - |
| `analytics_holdout_004_inventory_reorder` | `full_sql_tool` | `full_with_adapter_sql_tool` | `full_selected` | 0.292 | 1.000 | 1.000 | +0.708 | +0.708 | +0.024 | -0.067 | - | - | full_with_adapter_selected | - |
