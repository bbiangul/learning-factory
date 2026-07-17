# Contribution Budget Audit

- Status: `contribution_budget_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: This is a non-additive evidence budget, not causal Shapley attribution.

## Whole Matrix

- Cases: `96`
- Base mean: `0.342`
- Selected mean: `1.0`
- Selected delta vs base: `0.658`
- Source/RAG mean delta: `0.403`
- Tools mean delta: `0.51`
- Repair mean delta vs unrepaired: `0.184`
- Selection mean delta vs full: `0.106`
- Non-additive ratio sum: `1.828`

## Weights

- Shadow adapter measurement cases: `96`
- Production adapter cases: `3`
- Production adapter fraction: `0.0312`
- Global weights promotion: `False`

## User Readout

Most measured lift comes from giving the weak base the right sources, tools, repair, and bounded selection. LoRA/weights were real and sometimes useful, but production used them only for 3 same-surface wins, so the product claim is selective routing rather than global weight learning.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `input_audits_passed` | `True` | `{"completion_status": "core_synthetic_objective_verified_external_open", "gdp_style_layer_coverage_status": "gdp_style_layer_coverage_verified", "layer_contribution_status": "layer_contribution_decision_verified", "user_contribution_status": "user_contribut...` |  |
| `matrix_totals_align` | `True` | `{"completion": {"base_mean": 0.342, "cases": 96, "runs": 9, "selected_delta_vs_base": 0.658, "selected_mean": 1.0}, "layer": {"base_mean": 0.342, "cases": 96, "runs": 9, "selected_delta_vs_base": 0.658, "selected_mean": 1.0}, "user": {"base_mean": 0.342, "c...` |  |
| `budget_is_explicitly_non_additive` | `True` | `{"budget_type": "non_additive_layer_evidence_budget", "ratio_sum": 1.828, "whole_matrix": {"adapter_only_mean_delta": 0.111, "adapter_selected_cases": 3, "adapter_selected_mean_delta": -0.001, "adapter_tools_mean_delta": -0.003, "non_additive_ratio_sum": 1....` | The ratios overlap by design; they are evidence magnitudes, not additive shares. |
| `gdp_style_slice_has_layer_specific_budget` | `True` | `{"adapter_only_mean_delta": -0.008, "adapter_selected_cases": 3, "adapter_selected_mean_delta": -0.005, "cases": 24, "repair_mean_delta_vs_unrepaired": 0.123, "repair_selection_mean_delta_vs_full": 0.291, "selection_mean_delta_vs_base": 0.645, "source_rag_m...` | This keeps the 24 GDP-style non-tool cases separate from the 72 tool-contract seed cases. |
| `weights_reported_as_sparse_conditional_not_primary` | `True` | `{"adapter_only_non_tool_mean_delta": -0.008, "adapter_only_tool_contract_mean_delta": 0.151, "production_adapter_cases": 3, "production_case_fraction": 0.0312, "same_surface_adapter_wins": 3, "shadow_adapter_measurement_cases": 96, "weights_global_promotion...` | Weights are reported as sparse production routing plus shadow measurement, not the main lift source. |
| `user_readout_matches_budget` | `True` | `{"conditional_sparse_lever": "lora_weights", "finishing_levers": ["repair", "selection"], "large_measured_levers": ["source_rag", "tools_execution"], "plain_english": "Most measured lift comes from giving the weak base the right sources, tools, repair, and ...` |  |

## Allowed Claims

- The contribution budget is non-additive: layer deltas are measured contrasts, not a pie chart.
- Source/RAG and tools are the largest measured whole-matrix levers.
- Repair and selection are downstream finishing levers that make selected outputs production-clean.
- LoRA/weights are a sparse conditional contributor, not the primary source of the selected lift.

## Forbidden Claims

- The layer ratios add up to 100 percent of the selected lift.
- LoRA/weights are the main source of the 96-case improvement.
- Tool-contract adapter signal is broad GDP-style domain proof.
