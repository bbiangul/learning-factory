# User Layer-Decision Audit

- Status: `user_layer_decision_verified`
- Passed: `True`
- Goal complete: `False`
- Safe claim: For the current synthetic/local matrix, the user-facing factory can show which learning layers were measured, which verified route was selected per domain, how weights behaved, and whether selected artifacts visibly carry rubric evidence.
- Caveat: This is a user-facing decision-readiness audit over synthetic/local evidence. It does not satisfy the real/anonymized user-material or blind human/domain-review gates.

## Summary

- Runs: `9`
- Cases: `96`
- Decision cards: `9`
- Base mean: `0.342`
- Selected mean: `1.0`
- Selected delta vs base: `0.658`
- Selected clean cases: `96`
- Selected wins vs base: `96`
- Route families: `constrained_repair, decision_tool, extracted_decision_tool, source_guard_tool, sql_tool`
- Non-tool artifact-visible domains: `6/6`
- Artifact-evidenced rubric items: `167/167`
- Weights decision: `do_not_globally_promote_lora`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `input_audits_passed` | `True` | `{"artifact_rubric_evidence_status": "artifact_rubric_evidence_verified", "layer_status": "layer_isolation_verified", "user_contribution_status": "user_contribution_view_verified", "weights_status": "weights_contribution_audited_not_promoted"}` |  |
| `decision_cards_cover_current_matrix` | `True` | `{"decision_card_cases": 96, "decision_cards": 9, "layer_cases": 96, "matrix_cases": 96, "matrix_runs": 9, "min_cases": 96, "min_domains": 9, "missing_contribution_cards": [], "missing_layer_cards": []}` |  |
| `selected_route_is_user_safe_every_case` | `True` | `{"base_mean": 0.342, "matrix_cases": 96, "selected_clean_cases": 96, "selected_delta_vs_base": 0.658, "selected_wins_vs_base": 96}` |  |
| `all_learning_layers_are_exercised_per_domain` | `True` | `{"capability_layer_keys": ["source_rag_measured", "tools_execution_measured", "repair_selection_measured", "adapter_only_measured", "adapter_tools_measured", "final_selection_measured"], "cards_with_all_capability_layers": 9, "decision_cards": 9, "missing": []}` | This checks layer exercise and measurement, not that every layer was selected as final route. |
| `route_policy_is_not_one_trick` | `True` | `{"min_route_families": 5, "route_families": ["constrained_repair", "decision_tool", "extracted_decision_tool", "source_guard_tool", "sql_tool"]}` |  |
| `weights_are_accounted_for_not_overpromoted` | `True` | `{"decision_cards": 9, "promotion_decision": "do_not_globally_promote_lora", "weight_classifications": {"analytics_sql_v1": "neutral_or_mixed", "architect_studio_v1": "regression_or_noise", "field_ops_v5_adversarial_scanned_pdf_sources": "neutral_or_mixed", "finance_recon_v1": "neutral_or_mixed", ...` |  |
| `artifact_evidence_is_visible_for_non_tool_user_domains` | `True` | `{"artifact_evidenced_rubric_items": 167, "artifact_non_tool_cases": 24, "min_non_tool_artifact_cases": 24, "non_tool_artifact_cards": 6, "non_tool_cards": 6, "rubric_items": 167, "unevidenced_rubric_items": 0}` |  |
| `nontechnical_explanations_present` | `True` | `{"decision_cards": 9, "explanation_cards": 9, "missing": []}` |  |

## Decision Cards

| domain | cases | route families | weights | explanation |
|---|---:|---|---|---|
| `architect_studio_v1` | 4 | `constrained_repair` | `regression_or_noise` | For architect studio v1, the factory selected constrained repair and selection. Source grounding was measured, tools/repair/selection were measured, and weights were noisy or regressive. The selected artifacts visibly carry the rubric evidence. |
| `analytics_sql_v1` | 4 | `sql_tool` | `neutral_or_mixed` | For analytics sql v1, the factory selected SQL execution and repair. Source grounding was measured, tools/repair/selection were measured, and weights were neutral or mixed. The selected artifacts visibly carry the rubric evidence. |
| `member_benefits_v4_noisy_manual` | 4 | `extracted_decision_tool` | `neutral_or_mixed` | For member benefits v4 noisy manual, the factory selected source extraction plus decision execution. Source grounding was measured, tools/repair/selection were measured, and weights were neutral or mixed. The selected artifacts visibly carry the rubric evidence. |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4 | `extracted_decision_tool` | `neutral_or_mixed` | For field ops v5 adversarial scanned pdf sources, the factory selected source extraction plus decision execution. Source grounding was measured, tools/repair/selection were measured, and weights were neutral or mixed. The selected artifacts visibly carry the rubric evidence. |
| `founder_comms_v2_augmented_style` | 4 | `constrained_repair` | `conditional_same_surface_signal` | For founder comms v2 augmented style, the factory selected constrained repair and selection. Source grounding was measured, tools/repair/selection were measured, and weights had conditional signal but were not globally promoted. The selected artifacts visibly carry the rubric evidence. |
| `finance_recon_v1` | 4 | `decision_tool` | `neutral_or_mixed` | For finance recon v1, the factory selected decision/spreadsheet execution. Source grounding was measured, tools/repair/selection were measured, and weights were neutral or mixed. The selected artifacts visibly carry the rubric evidence. |
| `tool_call_lora_probe_v2_seed2606` | 24 | `source_guard_tool` | `weights_only_signal` | For tool call lora probe v2 seed2606, the factory selected source-grounded guard plus tool execution. Source grounding was measured, tools/repair/selection were measured, and weights changed behavior before stronger guards won. |
| `tool_call_lora_probe_v2_seed99` | 24 | `source_guard_tool` | `weights_only_signal` | For tool call lora probe v2 seed99, the factory selected source-grounded guard plus tool execution. Source grounding was measured, tools/repair/selection were measured, and weights changed behavior before stronger guards won. |
| `tool_call_lora_probe_v2_seed123` | 24 | `source_guard_tool` | `weights_only_signal` | For tool call lora probe v2 seed123, the factory selected source-grounded guard plus tool execution. Source grounding was measured, tools/repair/selection were measured, and weights changed behavior before stronger guards won. |
