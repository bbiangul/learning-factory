# Domain Learning Gate

Run: `docs/runs/domain_analytics_sql_v1_gemma4_v2_sql_repair`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.480`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.069`
- Full+adapter vs full mean delta: `+0.029`
- Artifact failure tasks: `4`
- Executable failure tasks: `3`
- Strict domain failure tasks: `4`
- Meta failure tasks: `0`
- System score gate passed: `True`
- System learning gate passed: `False`
- Weights gate passed: `False`
- Production quality gate passed: `False`

## Rows

| task | selected full | selected full+adapter | base | full | full-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| `analytics_holdout_001_activation_channel` | `full` | `full_with_adapter_repaired` | 0.286 | 0.741 | +0.455 | +0.111 | +0.037 | tools_only, adapter_tools, full_selected, full_with_adapter_selected | full_selected, full_with_adapter_selected | full_selected, full_with_adapter_selected | - |
| `analytics_holdout_002_revenue_plan_channel` | `full` | `full_with_adapter_repaired` | 0.281 | 0.710 | +0.429 | +0.064 | -0.033 | tools_only, adapter_tools, full_selected, full_with_adapter_selected | full_selected, full_with_adapter_selected | full_selected, full_with_adapter_selected | - |
| `analytics_holdout_003_support_sla` | `full` | `full_with_adapter_repaired` | 0.444 | 0.815 | +0.371 | +0.057 | +0.111 | tools_only, adapter_tools, full_selected, full_with_adapter_selected | full_selected, full_with_adapter_selected | full_selected, full_with_adapter_selected | - |
| `analytics_holdout_004_inventory_reorder` | `full_repaired` | `full_with_adapter_repaired` | 0.267 | 0.933 | +0.666 | +0.044 | +0.000 | tools_only, adapter_tools, full_selected, full_with_adapter_selected | - | full_selected, full_with_adapter_selected | - |
