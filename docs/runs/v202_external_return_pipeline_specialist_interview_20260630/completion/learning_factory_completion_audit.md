# Learning Factory Completion Audit

- Status: `core_synthetic_objective_verified_external_open`
- Passed: `True`
- Goal complete: `False`
- Core synthetic objective complete: `True`
- External admission complete: `False`
- Completion decision: Do not mark the full goal complete until real/anonymized user material and blind human/domain review are admitted.

## Objective

Prove the learning factory by showing a deliberately weak local base model becomes materially stronger after the factory across held-out GDP-style domain eval cases, while isolating source/RAG, tools, repair, selection, and LoRA/weights.

## Summary

- Runs: `9`
- Cases: `96`
- Base mean: `0.342`
- Selected mean: `1.0`
- Selected delta vs base: `0.658`
- Selected wins vs base: `96`
- Production-clean cases: `96`
- Core requirements: `23/23`
- External requirements: `0/2`

## Checks

| group | requirement | passed | evidence | caveat |
|---|---|---|---|---|
| `core` | `all_completion_artifacts_present` | `True` | `{"artifact_count": 25, "missing": []}` |  |
| `core` | `deliberately_weak_local_base_model` | `True` | `{"base_mean": 0.342, "lead_model": "google/gemma-4-E4B-it", "matrix_integrity_status": "matrix_integrity_verified", "matrix_integrity_summary": {"aggregate_diff_count": 0, "cases": 96, "input_issues": [], "proof_critical_aggregate": {"base_mean": 0.342, "n_cases": 96, "n_runs": 9, "production_cle...` | Weak means weak on the current held-out synthetic/local matrix, not universally weak. |
| `core` | `material_factory_lift_vs_base` | `True` | `{"cases": 96, "delta": 0.658, "matrix_integrity_status": "matrix_integrity_verified", "matrix_integrity_summary": {"aggregate_diff_count": 0, "cases": 96, "input_issues": [], "proof_critical_aggregate": {"base_mean": 0.342, "n_cases": 96, "n_runs": 9, "production_clean_cases": 96, "production_cle...` |  |
| `core` | `heldout_gdp_style_domain_eval_cases` | `True` | `{"families": ["analytics_sql", "architecture_design", "benefits_policy", "field_ops_ocr", "finance_reconciliation", "founder_comms"], "gdp_style_ready_cases": 24, "non_tool_cases": 24, "status": "gdp_style_eval_cases_verified"}` | This is GDP-style local evaluation, not official GDPval external certification. |
| `core` | `gdp_style_layer_coverage_separated` | `True` | `{"status": "gdp_style_layer_coverage_verified", "summary": {"adapter_only_non_tool_mean_delta": -0.008, "adapter_only_tool_contract_mean_delta": 0.151, "adapter_selected_non_tool_mean_delta": -0.005, "gdp_style_ready_cases": 24, "matrix_cases": 96, "matrix_runs": 9, "non_tool_adapter_selected_cas...` | This separates GDP-style non-tool layer evidence from tool-contract seed evidence; it does not make the seed cases GDP-style work samples. |
| `core` | `active_gap_self_learning_behavior` | `True` | `{"status": "active_gap_learning_verified", "summary": {"ask_cases_correct": 6, "base_mean": 0.3, "cases": 8, "delta_vs_base": 0.7, "domains": ["analytics_sql", "architecture_design", "benefits_policy", "computer_recommendation", "field_ops_ocr", "finance_reconciliation"], "layer_source": "special...` | This proves an auditable missing-context/question-policy layer; it does not prove weights-only internalization of specialist question asking. |
| `core` | `domain_playbook_induction_from_material` | `True` | `{"status": "playbook_induction_verified", "summary": {"ask_cases_correct": 6, "base_mean": 0.367, "cases": 12, "delta_vs_base": 0.633, "domain_count": 6, "domains": ["analytics_sql_v1", "architect_studio_v1", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1", "founder_comms_v2_au...` | This proves training-example-induced question playbooks over synthetic packs; held-out tasks score relevance but are not used for induction. |
| `core` | `learned_playbooks_activated_in_product_path` | `True` | `{"status": "playbook_activation_verified", "summary": {"api_surface": "POST /knowledge-gap/playbooks -> POST /knowledge-gap", "domain_count": 6, "domains": ["analytics_sql_v1", "architect_studio_v1", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1", "founder_comms_v2_augmented_s...` | This proves induced playbooks are used through the ordinary engine/API diagnosis path; it does not prove persistence or weights internalization. |
| `core` | `learned_playbooks_persist_across_restart` | `True` | `{"status": "playbook_persistence_verified", "summary": {"domain_count": 6, "domains": ["analytics_sql_v1", "architect_studio_v1", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1", "founder_comms_v2_augmented_style", "member_benefits_v4_noisy_manual"], "loaded_after_restart": 6, ...` | This proves learned question playbooks persist and reload after an engine restart; it does not prove weights internalization. |
| `core` | `active_gap_learning_available_through_unified_learn_surface` | `True` | `{"status": "unified_learning_surface_verified", "summary": {"activation_surface": "Engine.diagnose_knowledge_gap / POST /knowledge-gap", "domain_count": 6, "domains": ["analytics_sql_v1", "architect_studio_v1", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1", "founder_comms_v2_...` | This proves active-gap playbook learning is reachable through the normal learn-content surface; it does not prove weights internalization. |
| `core` | `active_gap_guarded_answer_path` | `True` | `{"status": "active_gap_answer_guard_verified", "summary": {"answer_after_context_correct": 6, "ask_first_correct": 6, "domain_count": 6, "domains": ["analytics_sql_v1", "architect_studio_v1", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1", "founder_comms_v2_augmented_style", "...` | This proves the learned active-gap layer guards the answer path and then answers through source/RAG after context is supplied; it does not prove weights internalization. |
| `core` | `specialist_interview_loop_learned_and_reused` | `True` | `{"status": "specialist_interview_verified", "summary": {"answer_after_context_correct": 7, "answer_surface": "Engine.answer_with_knowledge_gap_guard / POST /knowledge-gap/answer", "computer_expected_term_hits": 6, "computer_recommendation_cases": 1, "domain_count": 7, "domains": ["analytics_sql_v...` | This proves learned specialist interview behavior through the normal learn and answer surfaces; it rejects generic list/retrieval answers but is not live web recommendation quality. |
| `core` | `source_rag_benefit_isolated` | `True` | `{"layer_metric_integrity_status": "layer_metric_integrity_verified", "layer_metric_integrity_summary": {"aggregate_diff_count": 0, "cases": 96, "denominator_issues": [], "proof_critical_metrics": {"adapter_only_vs_base": {"mean_delta": 0.111, "negative_cases": 13, "positive_cases": 45, "present_c...` |  |
| `core` | `tools_execution_benefit_isolated` | `True` | `{"layer_metric_integrity_status": "layer_metric_integrity_verified", "layer_metric_integrity_summary": {"aggregate_diff_count": 0, "cases": 96, "denominator_issues": [], "proof_critical_metrics": {"adapter_only_vs_base": {"mean_delta": 0.111, "negative_cases": 13, "positive_cases": 45, "present_c...` |  |
| `core` | `repair_selection_benefit_isolated` | `True` | `{"layer_metric_integrity_status": "layer_metric_integrity_verified", "layer_metric_integrity_summary": {"aggregate_diff_count": 0, "cases": 96, "denominator_issues": [], "proof_critical_metrics": {"adapter_only_vs_base": {"mean_delta": 0.111, "negative_cases": 13, "positive_cases": 45, "present_c...` |  |
| `core` | `bounded_selection_policy_not_oracle` | `True` | `{"status": "selection_policy_verified", "summary": {"alias_counts": {"full_selected": 24, "full_with_adapter_selected": 24, "production_selected": 24, "tool_user_lane_order": 72, "user_lane_order": 24}, "issue_counts": {}, "matrix_cases": 96, "optional_missing_alias_counts": {"production_selected...` | This verifies selected outputs follow a fixed strict-pass, clean, then score policy plus fixed top-level lane order; it does not replace human quality review. |
| `core` | `lora_weights_exercised_and_gated` | `True` | `{"adapter_only_vs_base": {"mean_delta": 0.111, "negative_cases": 13, "positive_cases": 45, "present_cases": 96, "zeroish_cases": 38}, "adapter_selected_vs_selected": {"mean_delta": -0.001, "negative_cases": 1, "positive_cases": 0, "present_cases": 96, "zeroish_cases": 95}, "adapter_tools_vs_tools...` | This proves weights were exercised with replayable adapters and gated; it does not prove global LoRA promotion. |
| `core` | `weights_routing_decision_audited` | `True` | `{"status": "weights_routing_decision_verified", "summary": {"adapter_only_non_tool_mean_delta": -0.008, "adapter_only_tool_contract_mean_delta": 0.151, "adapter_selected_non_tool_mean_delta": -0.005, "neutral_or_regressive_non_tool_domains": ["architect_studio_v1", "field_ops_v5_adversarial_scann...` | This upgrades the weights claim from measured/gated to selectively routed; it still forbids global LoRA promotion. |
| `core` | `weights_selection_provenance_audited` | `True` | `{"status": "weights_selection_provenance_verified", "summary": {"artifact_issue_count": 0, "cases": 96, "count_mismatch_count": 0, "production_adapter_count": 3, "runs": 9, "same_surface_win_count": 3, "shadow_adapter_count": 96, "weights_global_promotion": false}}` | This proves production-selected adapter use is recomputed from raw records and not conflated with the shadow adapter-selection measurement. |
| `core` | `layer_contribution_decision_story` | `True` | `{"status": "layer_contribution_decision_verified", "summary": {"adapter_only_mean_delta": 0.111, "adapter_selected_cases": 3, "adapter_selected_mean_delta": -0.001, "adapter_tools_mean_delta": -0.003, "admitted_layers": ["source_rag", "tools_execution", "repair_selection", "selection", "lora_weig...` | This is a decision audit over already measured layers; it does not prove external validity. |
| `core` | `selected_outputs_production_clean` | `True` | `{"cases": 96, "matrix_integrity_status": "matrix_integrity_verified", "matrix_integrity_summary": {"aggregate_diff_count": 0, "cases": 96, "input_issues": [], "proof_critical_aggregate": {"base_mean": 0.342, "n_cases": 96, "n_runs": 9, "production_clean_cases": 96, "production_clean_delta_vs_base...` | Validator-clean does not replace human usefulness review. |
| `core` | `artifact_evidence_visible` | `True` | `{"artifact_evidenced_rubric_items": 167, "rubric_items": 167, "status": "artifact_rubric_evidence_verified", "unevidenced_rubric_items": 0}` |  |
| `core` | `false_positive_and_leakage_controls` | `True` | `{"cross_domain_negative_control_passed": true, "evaluator_falsification_matches_matrix": true, "open_ended_source_mutation_passed": true, "split_contamination_passed": true, "wrong_source_dependency_passed": true, "wrong_source_generation_expanded_passed": true}` | These controls are local/synthetic; they reduce but do not eliminate overfit risk. |
| `core` | `user_facing_layer_decision_story` | `True` | `{"decision_cards": 9, "route_families": ["constrained_repair", "decision_tool", "extracted_decision_tool", "source_guard_tool", "sql_tool"], "selected_clean_cases": 96, "selected_wins_vs_base": 96, "status": "user_layer_decision_verified"}` |  |
| `external` | `real_or_anonymized_user_domain_material` | `False` | `{"external_complete": false, "external_open_requirements": ["blind_human_or_expert_review", "real_or_anonymized_user_domain_material"], "real_user_pipeline_status": "real_user_pipeline_not_ready"}` | Open until an admitted real/anonymized user pack runs through the same proof chain. |
| `external` | `blind_human_or_domain_expert_review` | `False` | `{"external_complete": false, "external_open_requirements": ["blind_human_or_expert_review", "real_or_anonymized_user_domain_material"]}` | Open until completed independent blind human/domain review is admitted. |

## External Open Requirements

- `real_or_anonymized_user_domain_material`
- `blind_human_or_domain_expert_review`
