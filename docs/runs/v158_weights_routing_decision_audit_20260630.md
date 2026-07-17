# Weights Routing Decision Audit

- Status: `weights_routing_decision_verified`
- Passed: `True`
- Routing decision: `use_weights_selectively_when_same_surface_adapter_leaf_wins`
- Non-tool cases: `24`
- Tool-contract cases: `72`
- Selected adapter cases on GDP-style non-tool slice: `3`
- Selected adapter positive same-surface cases: `3`
- Selected adapter domains: `analytics_sql_v1, founder_comms_v2_augmented_style`
- Adapter-only non-tool mean delta: `-0.008`
- Adapter-selected non-tool mean delta: `-0.005`
- Adapter-only tool-contract mean delta: `0.151`
- Weights global promotion: `False`

## Checks

- `input_audits_passed`: `True`
- `adapter_lanes_measured_everywhere`: `True`
- `non_tool_weights_not_globally_promoted`: `True`
- `selected_adapter_cases_are_same_surface_wins`: `True`
- `tool_contract_weight_signal_separated_from_production_route`: `True`
- `user_routing_explanation_has_domains`: `True`

## Selected Adapter Records

- `analytics_sql_v1::analytics_holdout_003_support_sla` `full_with_adapter_sql_tool` vs `full_sql_tool` delta `0.037`
- `founder_comms_v2_augmented_style::founder_holdout_001_churn_spike` `full_with_adapter_constrained_repaired` vs `full_constrained_repaired` delta `0.059`
- `founder_comms_v2_augmented_style::founder_holdout_004_hiring_tradeoff` `full_with_adapter_constrained_repaired` vs `full_constrained_repaired` delta `0.056`

## Forbidden Claims

- LoRA/weights are globally promoted for GDP-style cases.
- The tool-contract seed slice is the same as the GDP-style non-tool slice.
- Weights-only learning is the primary driver of the current factory lift.
