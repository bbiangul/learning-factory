# Domain Learning Trial

Domain: `finance_recon_v1`
Model: `google/gemma-4-E4B-it`
Cases run: `4` of `4`

## Mean Static Domain Scores

| lane | mean | delta vs base | wins vs base |
|---|---:|---:|---:|
| `base` | 0.293 | - | - |
| `source_grounded` | 0.424 | +0.131 | 4 |
| `tools_only` | 0.452 | +0.159 | 4 |
| `adapter_only` | 0.299 | +0.006 | 0 |
| `adapter_tools` | 0.453 | +0.160 | 4 |
| `full` | 0.632 | +0.339 | 4 |
| `full_repaired` | 0.809 | +0.516 | 4 |
| `full_constrained_repaired` | 0.809 | +0.516 | 4 |
| `full_decision_tool` | 1.000 | +0.707 | 4 |
| `full_selected` | 1.000 | +0.707 | 4 |
| `full_with_adapter` | 0.571 | +0.278 | 4 |
| `full_with_adapter_repaired` | 0.830 | +0.537 | 4 |
| `full_with_adapter_constrained_repaired` | 0.859 | +0.566 | 4 |
| `full_with_adapter_decision_tool` | 1.000 | +0.707 | 4 |
| `full_with_adapter_selected` | 1.000 | +0.707 | 4 |
| `production_selected` | 1.000 | +0.707 | 4 |

## Cases

| task | `base` | `source_grounded` | `tools_only` | `adapter_only` | `adapter_tools` | `full` | `full_repaired` | `full_constrained_repaired` | `full_decision_tool` | `full_selected` | `full_with_adapter` | `full_with_adapter_repaired` | `full_with_adapter_constrained_repaired` | `full_with_adapter_decision_tool` | `full_with_adapter_selected` | `production_selected` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `finance_holdout_001_ap_three_way_match` | 0.267 | 0.400 | 0.447 | 0.276 | 0.432 | 0.622 | 0.757 | 0.757 | 1.000 | 1.000 | 0.486 | 0.842 | 0.842 | 1.000 | 1.000 | 1.000 |
| `finance_holdout_002_accrual_cutoff` | 0.321 | 0.414 | 0.500 | 0.345 | 0.486 | 0.676 | 0.703 | 0.703 | 1.000 | 1.000 | 0.649 | 0.842 | 0.842 | 1.000 | 1.000 | 1.000 |
| `finance_holdout_003_expense_exceptions` | 0.276 | 0.433 | 0.425 | 0.267 | 0.447 | 0.615 | 0.909 | 0.909 | 1.000 | 1.000 | 0.526 | 0.769 | 0.886 | 1.000 | 1.000 | 1.000 |
| `finance_holdout_004_cash_application` | 0.310 | 0.448 | 0.436 | 0.310 | 0.447 | 0.615 | 0.868 | 0.868 | 1.000 | 1.000 | 0.622 | 0.868 | 0.868 | 1.000 | 1.000 | 1.000 |
