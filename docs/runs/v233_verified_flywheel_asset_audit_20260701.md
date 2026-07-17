# Verified Flywheel Asset Audit

- Status: `verified_flywheel_assets_verified`
- Passed: `True`
- Goal complete: `False`
- Caveat: This audits reusable synthetic/local learning assets; external evidence is still required.

## Summary

- Verified outcome cases: `96`
- Verified asset classes: `7`
- Learning asset domains: `7`
- Adapter artifact hashes: `9`
- Production adapter cases: `3`
- Weights global promotion: `False`
- External requirements: `0/3`

## Asset Classes

- `eval_cases`
- `verifier_controls`
- `playbooks`
- `learned_context`
- `product_learning_plan`
- `gated_adapters`
- `external_return_contract`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `input_audits_passed` | `True` | `{"completion": "core_synthetic_objective_verified_external_open", "contribution_budget": "contribution_budget_verified", "domain_layer_budget": "domain_layer_budget_verified", "eval_surface_coverage": "eval_surface_coverage_verified", "evaluator_calibration": "evaluator_calibration_passed", "external_gate_readiness"...` |  |
| `verified_outcomes_have_strong_factory_signal` | `True` | `{"completion_status": "core_synthetic_objective_verified_external_open", "core_requirements": "33/33", "core_synthetic_objective_complete": true, "matrix_aggregate": {"base_mean": 0.342, "n_cases": 96, "n_runs": 9, "production_clean_base_mean": 0.342, "production_clean_cases": 96, "production_clean_delta_vs_base": 0...` | This is synthetic/local outcome evidence, not external admission. |
| `eval_assets_are_reusable_and_calibrated` | `True` | `{"calibration_summary": {"cases": 96, "control_types": {"negative": ["corrupt_executable_block", "drop_artifacts", "inject_forbidden_token", "inject_placeholder_meta", "invalid_json_plan", "remove_required_token", "wrong_numeric_or_schema_input", "wrong_tool_name"], "positive": ["harmless_review_footer", "normalized...` | Verifier controls reduce self-reward risk but do not replace independent human/domain review. |
| `playbooks_are_induced_from_training_and_heldout_guarded` | `True` | `{"activation_summary": {"api_surface": "POST /knowledge-gap/playbooks -> POST /knowledge-gap", "domain_count": 6, "domains": ["analytics_sql_v1", "architect_studio_v1", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1", "founder_comms_v2_augmented_style", "member_benefits_v4_noisy_manual"], "min_ind...` |  |
| `learned_context_is_reused_and_persistent` | `True` | `{"interview_context_summary": {"answer_from_learned_context_correct": 7, "answer_surface": "Engine.answer_with_knowledge_gap_guard / POST /knowledge-gap/answer", "computer_context_cases": 1, "context_learning_correct": 7, "domain_count": 7, "domains": ["analytics_sql_v1", "architect_studio_v1", "computer_recommendat...` |  |
| `nontechnical_product_path_exposes_learning_plan_and_blocks_shortcuts` | `True` | `{"unified_learning_surface_summary": {"activation_surface": "Engine.diagnose_knowledge_gap / POST /knowledge-gap", "domain_count": 6, "domains": ["analytics_sql_v1", "architect_studio_v1", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1", "founder_comms_v2_augmented_style", "member_benefits_v4_nois...` |  |
| `adapters_are_replayable_gated_and_not_the_main_driver` | `True` | `{"contribution_budget": {"base_mean": 0.342, "budget_type": "non_additive_layer_evidence_budget", "cases": 96, "gdp_style_non_tool_slice": {"adapter_only_mean_delta": -0.008, "adapter_selected_cases": 3, "adapter_selected_mean_delta": -0.005, "cases": 24, "repair_mean_delta_vs_unrepaired": 0.123, "repair_selection_m...` | Adapters are replayable and measured, but current evidence admits sparse conditional routing only. |
| `external_contract_blocks_false_completion` | `True` | `{"completion_external_open": ["real_or_anonymized_user_domain_material", "blind_human_or_domain_expert_review", "user_perspective_interaction_review"], "false_positive_status": "external_return_false_positive_audit_passed", "fixture_only": true, "readiness_summary": {"completion_open_requirements": ["blind_human_or_...` | The current chain is ready to receive external evidence but has not received it. |

## Allowed Claims

- The current synthetic/local proof includes a verified flywheel asset chain from outcomes to reusable evals, playbooks, learned context, product routing, and gated adapter artifacts.
- Inference-time experience is only counted as learning-factory evidence when connected to verifier, split, persistence, and promotion/rollback gates.

## Forbidden Claims

- The full learning-factory goal is externally complete.
- The system can safely self-reward without verifiers or human/domain review.
- LoRA/weights are globally promoted.
- The current proof uses admitted real/anonymized user material.
