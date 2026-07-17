# Weights Benefit Boundary Audit

- Status: `weights_benefit_boundary_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: This isolates the admitted LoRA/weights benefit; it does not add external evidence.

## Contribution Boundary

- Matrix cases: `96`
- Shadow adapter measurement cases: `96`
- Production adapter cases: `3`
- Production adapter fraction: `0.0312`
- Non-tool adapter-selected cases: `3`
- Same-surface adapter wins: `3`
- Non-tool adapter-only mean delta: `-0.008`
- Tool-contract adapter-only mean delta: `0.151`
- Global weights promotion: `False`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `input_audits_passed` | `True` | `{"domain_balance_status": "domain_balance_verified", "gdp_style_layer_coverage_status": "gdp_style_layer_coverage_verified", "layer_contribution_status": "layer_contribution_decision_verified", "weights_provenance_status": "weights_selection_provenance_veri...` |  |
| `adapters_are_real_replayable_and_broadly_measured` | `True` | `{"adapter_artifact_hash_count": 9, "adapter_artifact_min_model_bytes": 9115400, "artifact_issue_count": 0, "matrix_cases": 96, "required_min_adapter_model_bytes": 1000000, "shadow_adapter_count": 96}` | This proves the weights lane was exercised and replayable; it does not prove global usefulness. |
| `production_adapter_use_is_sparse_and_same_surface_positive` | `True` | `{"matrix_cases": 96, "production_adapter_count": 3, "production_case_fraction": 0.0312, "same_surface_win_count": 3, "selected_adapter_cases_non_tool": 3, "selected_adapter_positive_cases": 3}` | Adapters count as production contribution only for same-surface positive wins. |
| `gdp_style_non_tool_slice_rejects_global_weight_promotion` | `True` | `{"adapter_only_non_tool_mean_delta": -0.008, "adapter_selected_non_tool_mean_delta": -0.005, "non_tool_case_fraction": 0.125, "non_tool_cases": 24, "selected_adapter_cases_non_tool": 3, "weights_global_flags": {"domain_balance": false, "gdp_style_layer_cove...` | The GDP-style non-tool slice supports selective routing, not global LoRA promotion. |
| `tool_contract_weight_signal_is_positive_but_quarantined` | `True` | `{"adapter_only_tool_contract_mean_delta": 0.151, "balance_cases": 96, "non_tool_cases": 24, "tool_contract_cases": 72}` | The induced tool-contract signal is useful evidence that weights can learn a narrow guard, not broad GDP-style domain proof. |
| `layer_decision_matches_weights_boundary` | `True` | `{"adapter_only_mean_delta": 0.111, "adapter_selected_mean_delta": -0.001, "adapter_tools_mean_delta": -0.003, "admitted_layers": ["source_rag", "tools_execution", "repair", "selection", "lora_weights"], "weights_global_promotion": false}` | LoRA/weights are admitted as an exercised conditional layer, not as the primary source of selected lift. |

## Allowed Claims

- LoRA/weights were exercised with replayable adapters across the matrix and contributed 3 production same-surface wins.
- The induced tool-contract slice shows a positive adapter-only signal, but that evidence is kept separate from GDP-style domain proof.
- The current user-facing product claim is selective weights routing, not global LoRA promotion.

## Forbidden Claims

- LoRA/weights are the primary source of the selected 96-case lift.
- LoRA/weights are globally promoted.
- The model weights alone reliably learned all GDP-style domains.
- Tool-contract weight signal is broad GDP-style domain proof.
