# Domain Learning Gate

Run: `docs/runs/domain_finance_recon_v1_gemma4_v1_spreadsheet_execution`

## Aggregate

- Cases: `4`
- Lead full lane: `full_selected`
- Lead full+adapter lane: `full_with_adapter_selected`
- Full vs base mean delta: `+0.707`
- Production-selected vs base mean delta: `+0.707`
- Full wins/losses: `4/0`
- Adapter+tools vs tools mean delta: `+0.001`
- Full+adapter vs full mean delta: `+0.000`
- Artifact failure tasks: `0`
- Executable failure tasks: `0`
- Strict domain failure tasks: `0`
- Production strict failure tasks: `0`
- Production artifact failure tasks: `0`
- Production executable failure tasks: `0`
- Production meta failure tasks: `0`
- Meta failure tasks: `0`
- System score gate passed: `True`
- System learning gate passed: `True`
- Weights gate passed: `False`
- Production quality gate passed: `True`

## Rows

| task | selected full | selected full+adapter | production selected | base | full | production | full-base | production-base | adapter+tools-tools | full+adapter-full | artifact failed | executable failed | strict failed | meta failed |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| `finance_holdout_001_ap_three_way_match` | `full_decision_tool` | `full_with_adapter_decision_tool` | `full_selected` | 0.267 | 1.000 | 1.000 | +0.733 | +0.733 | -0.015 | +0.000 | - | - | - | - |
| `finance_holdout_002_accrual_cutoff` | `full_decision_tool` | `full_with_adapter_decision_tool` | `full_selected` | 0.321 | 1.000 | 1.000 | +0.679 | +0.679 | -0.014 | +0.000 | - | - | - | - |
| `finance_holdout_003_expense_exceptions` | `full_decision_tool` | `full_with_adapter_decision_tool` | `full_selected` | 0.276 | 1.000 | 1.000 | +0.724 | +0.724 | +0.022 | +0.000 | - | - | - | - |
| `finance_holdout_004_cash_application` | `full_decision_tool` | `full_with_adapter_decision_tool` | `full_selected` | 0.310 | 1.000 | 1.000 | +0.690 | +0.690 | +0.011 | +0.000 | - | - | - | - |
