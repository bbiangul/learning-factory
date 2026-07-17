# Layer Contribution Decision Audit

- Status: `layer_contribution_decision_verified`
- Passed: `True`
- Goal complete: `False`
- Safe claim: The current proof admits source/RAG, tools/execution, repair, final selection, and conditional LoRA/weights evidence as separately measured layers. Repair is measured against unrepaired full/source-tool baselines; selection is bounded by integrity and policy audits. LoRA/weights count only through selective same-surface routing and production-vs-shadow provenance; the proof still forbids claiming global LoRA promotion or external validity.

## Summary

- Runs: `9`
- Cases: `96`
- Base mean: `0.342`
- Selected mean: `1.0`
- Selected delta vs base: `0.658`
- Admitted layers: `['source_rag', 'tools_execution', 'repair', 'selection', 'lora_weights']`
- Source/RAG mean delta: `0.403`
- Tools mean delta: `0.51`
- Repair mean delta: `0.184`
- Repair/selection mean delta: `0.106`
- Adapter-only mean delta: `0.111`
- Adapter+tools mean delta: `-0.003`
- Adapter-selected mean delta: `-0.001`
- Tool-selected cases: `88`
- Repair candidate cases: `96`
- Repair/selection-selected cases: `96`
- Adapter-selected cases: `3`
- Adapter-selected non-tool cases: `3`
- Adapter same-surface positive cases: `3`
- Production adapter count: `3`
- Shadow adapter count: `96`
- Same-surface adapter win count: `3`
- Adapter artifact identities: `9`
- Minimum adapter artifact size: `9115400` bytes
- Weights global promotion: `False`

## Layer Decisions

| layer | admitted | decision | reason |
|---|---:|---|---|
| `source_rag` | `True` | `admitted` | Source/RAG is admitted when it has complete paired denominators, material positive delta, and more positive than negative cases. |
| `tools_execution` | `True` | `admitted` | Tools are admitted when tool lanes materially beat base and the selected route actually uses tool/execution cases. |
| `repair` | `True` | `admitted` | Repair is admitted when repaired/guarded candidates improve over the unrepaired full/source-tool baseline with complete paired denominators. |
| `selection` | `True` | `admitted` | Selection is admitted when every selected case beats the weak base, every selected output is production-clean, and V120/V163 prove bounded non-oracle selection. |
| `lora_weights` | `True` | `admitted` | LoRA/weights are admitted only as exercised conditional evidence: adapter-only has signal, replayable adapters exist, and same-surface selected evidence blocks global promotion. |

## Checks

| check | passed | evidence | caveat |
|---|---:|---|---|
| `input_audits_passed` | `True` | `{"layer_metric_integrity_status": "layer_metric_integrity_verified", "layer_status": "layer_isolation_verified", "selection_integrity_status": "selection_integrity_verified", "selection_policy_status": "selection_policy_verified", "user_layer_decision_status": "user_layer_decision_verified", "weights_lane_status": "weights_lane_exercised_conditional_not_g...` |  |
| `paired_denominators_complete` | `True` | `{"cases": 96, "denominator_issues": [], "metrics": {"adapter_only_vs_base": 96, "adapter_selected_vs_selected": 96, "adapter_tools_vs_tools": 96, "repair_vs_full": 96, "selected_vs_base": 96, "selected_vs_full": 96, "source_rag_vs_base": 96, "tools_vs_base": 96}}` |  |
| `source_rag_admitted` | `True` | `{"mean_delta": 0.403, "negative_cases": 4, "positive_cases": 88, "present_cases": 96, "zeroish_cases": 4}` |  |
| `tools_execution_admitted` | `True` | `{"tool_selected_cases": 88, "tools_vs_base": {"mean_delta": 0.51, "negative_cases": 2, "positive_cases": 84, "present_cases": 96, "zeroish_cases": 10}}` |  |
| `repair_admitted` | `True` | `{"repair_candidate_cases": 96, "repair_sources": {"full_constrained_repaired": 16, "full_repaired": 8, "source_tool_induced_guard": 72}, "repair_vs_full": {"mean_delta": 0.184, "negative_cases": 1, "positive_cases": 45, "present_cases": 96, "zeroish_cases": 50}}` |  |
| `selection_admitted` | `True` | `{"production_clean_cases": 96, "selected_vs_base": {"mean_delta": 0.658, "negative_cases": 0, "positive_cases": 96, "present_cases": 96, "zeroish_cases": 0}, "selected_vs_full": {"mean_delta": 0.106, "negative_cases": 0, "positive_cases": 38, "present_cases": 96, "zeroish_cases": 58}, "selected_wins_vs_base": 96, "selection_integrity_status": "selection_i...` |  |
| `weights_admitted_conditionally_not_globally` | `True` | `{"adapter_artifact_hash_count": 9, "adapter_artifact_min_model_bytes": 9115400, "adapter_only_vs_base": {"mean_delta": 0.111, "negative_cases": 13, "positive_cases": 45, "present_cases": 96, "zeroish_cases": 38}, "adapter_selected_cases": 3, "adapter_selected_vs_selected": {"mean_delta": -0.001, "negative_cases": 1, "positive_cases": 0, "present_cases": 9...` | This admits conditional/replayable weights evidence only when routing and provenance separate production adapter use from shadow measurements. |
| `weights_routing_and_provenance_not_conflated` | `True` | `{"adapter_selected_cases": 3, "cases": 96, "production_adapter_count": 3, "routing_selected_adapter_cases_non_tool": 3, "routing_selected_adapter_positive_cases": 3, "same_surface_win_count": 3, "shadow_adapter_count": 96}` | Production adapter use must remain the small same-surface-winning subset; shadow adapter measurement must remain all cases. |
| `user_decision_cards_explain_layers` | `True` | `{"cases": 96, "decision_cards": 9, "matrix_cases": 96, "route_families": ["constrained_repair", "decision_tool", "extracted_decision_tool", "source_guard_tool", "sql_tool"], "runs": 9}` |  |
| `minimum_scope_matches_current_goal` | `True` | `{"admitted_layers": ["source_rag", "tools_execution", "repair", "selection", "lora_weights"], "cases": 96, "min_cases": 96, "required_layers": ["source_rag", "tools_execution", "repair", "selection", "lora_weights"], "runs": 9}` |  |

## Domain Summaries

| domain | cases | route families | weights |
|---|---:|---|---|
| `architect_studio_v1` | 4 | `['constrained_repair']` | `regression_or_noise` |
| `analytics_sql_v1` | 4 | `['sql_tool']` | `neutral_or_mixed` |
| `member_benefits_v4_noisy_manual` | 4 | `['extracted_decision_tool']` | `neutral_or_mixed` |
| `field_ops_v5_adversarial_scanned_pdf_sources` | 4 | `['extracted_decision_tool']` | `neutral_or_mixed` |
| `founder_comms_v2_augmented_style` | 4 | `['constrained_repair']` | `conditional_same_surface_signal` |
| `finance_recon_v1` | 4 | `['decision_tool']` | `neutral_or_mixed` |
| `tool_call_lora_probe_v2_seed2606` | 24 | `['source_guard_tool']` | `weights_only_signal` |
| `tool_call_lora_probe_v2_seed99` | 24 | `['source_guard_tool']` | `weights_only_signal` |
| `tool_call_lora_probe_v2_seed123` | 24 | `['source_guard_tool']` | `weights_only_signal` |

## Forbidden Claims

- LoRA/weights are globally promoted.
- Any single layer explains the entire factory lift.
- The layer-contribution proof replaces real/anonymized user material or blind review.
