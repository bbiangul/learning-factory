# Weights Contribution Audit

- Status: `weights_contribution_audited_not_promoted`
- Passed: `True`
- Promotion decision: `do_not_globally_promote_lora`
- Matrix: `8` runs, `92` cases, `0` weights-promoted runs
- Tool LoRA probe: `3` runs, `72` seed-cases

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `formal_matrix_exercises_adapter_lanes` | `True` | `{"adapter_only_present_cases": 92, "adapter_tools_present_cases": 92, "cases": 92, "runs": 8, "runs_with_adapter_only": 8, "runs_with_adapter_tools": 8}` |  |
| `formal_matrix_rejects_global_weight_promotion` | `True` | `{"adapter_leaf_selected_cases": 3, "adapter_selected_sources": {"full_with_adapter_constrained_repaired": 2, "full_with_adapter_sql_tool": 1}, "adapter_selected_vs_selected": {"mean_delta": -0.001, "negative_cases": 1, "positive_cases": 0, "present_cases": 92, "zeroish_cases":...` | Adapter lanes can occasionally be selected, but the same-surface adapter-selected delta is not promotion-grade. |
| `weights_only_signal_measured_but_insufficient` | `True` | `{"adapter_only_vs_base": {"mean_delta": 0.116, "negative_cases": 13, "positive_cases": 45, "present_cases": 92, "zeroish_cases": 34}, "adapter_tools_vs_tools": {"mean_delta": -0.003, "negative_cases": 4, "positive_cases": 3, "present_cases": 92, "zeroish_cases": 85}}` | Adapter-only improvement versus base is not enough; promotion requires same-surface controls. |
| `conditional_weights_with_sources_tools_signal_exists` | `True` | `{"adapter_source_tool_vs_source_tool": {"baseline": "source_tool", "baseline_clean_cases": 41, "baseline_mean": 0.795, "clean_case_delta": 22, "lane": "adapter_source_tool", "lane_clean_cases": 63, "lane_mean": 0.976, "mean_delta": 0.181}, "adapter_tool_vs_base_tool": {"baseli...` | This is a narrow synthetic tool-contract signal, not a production-wide LoRA claim. |
| `deterministic_guard_saturates_adapter_signal` | `True` | `{"adapter_source_tool_induced_guard_vs_source_tool_induced_guard": {"baseline": "source_tool_induced_guard", "baseline_clean_cases": 72, "baseline_mean": 1.0, "clean_case_delta": 0, "lane": "adapter_source_tool_induced_guard", "lane_clean_cases": 72, "lane_mean": 1.0, "mean_de...` | Once the factory induces the stronger guard, the no-adapter and adapter routes both reach the clean ceiling. |

## Contribution Layers

| layer | present | positive | negative | zero-ish | mean delta | classification |
|---|---:|---:|---:|---:|---:|---|
| `source_rag_vs_base` | 92 | 84 | 4 | 4 | 0.415 |  |
| `tools_vs_base` | 92 | 80 | 2 | 10 | 0.526 |  |
| `repair_selection_vs_full` | 92 | 34 | 0 | 58 | 0.094 |  |
| `adapter_only_vs_base` | 92 | 45 | 13 | 34 | 0.116 | positive_signal_not_promotion_safe |
| `adapter_tools_vs_tools` | 92 | 3 | 4 | 85 | -0.003 | neutral_or_mixed_signal |
| `adapter_selected_vs_selected` | 92 | 0 | 1 | 91 | -0.001 | neutral_or_mixed_signal |
| `tool_contract_adapter_source_vs_source` | - | - | - | - | 0.181 | clean delta 22 |
| `tool_contract_adapter_guard_vs_no_adapter_guard` | - | - | - | - | 0.0 | clean delta 0 |

## Adapter-Selected Sources

- `full_with_adapter_constrained_repaired`: `2` cases
- `full_with_adapter_sql_tool`: `1` cases

## Allowed Claims

- LoRA/weights were trained, run, and measured across every formal proof-matrix run.
- Adapter-only and adapter-with-source tool-contract lanes show conditional synthetic positive signal before stronger deterministic guards.
- The current production proof should not globally promote or require LoRA; source/RAG, tools, repair, and selection carry the verified route.

## Forbidden Claims

- LoRA/weights are globally promoted.
- Weights-only learning is proven reliable across the GDP-style matrix.
- The current factory proof depends on adapter promotion.

## Next Experiment

To make weights positive rather than optional, run a fresh held-out domain where deterministic tools do not saturate the task, then require adapter+same-surface controls to beat no-adapter controls with no large regressions.
