# Learning Factory Evidence Ledger Audit

- Status: `evidence_ledger_verified_external_validity_open`
- Passed: `True`
- Goal complete: `False`
- Core synthetic proof complete: `True`
- Current safe claim: The synthetic/local proof chain is internally consistent: weak base, material factory lift, layer attribution, weights accounting, evaluator falsification, split screening, cross-domain negative controls, wrong-source dependency controls, open-ended source mutations, actual wrong-source generation probes, user-facing contribution accounting, eval-surface coverage, and matrix breadth are verified. External validity remains open.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `all_artifacts_present` | `True` | `{"artifact_count": 19, "missing": []}` |  |
| `weak_base_and_material_lift` | `True` | `{"base_mean": 0.344, "cases": 92, "delta": 0.656, "wins": 92}` |  |
| `production_clean_matrix` | `True` | `{"cases": 92, "production_clean_cases": 92, "production_clean_runs": 8, "runs": 8}` |  |
| `core_proof_audit_passed` | `True` | `{"passed": true, "status": "synthetic_system_proof_verified"}` |  |
| `layer_audit_matches_matrix` | `True` | `{"layer_cases": 92, "layer_runs": 8, "layer_selected_wins": 92, "layer_status": "layer_isolation_verified", "matrix_cases": 92, "matrix_runs": 8, "matrix_selected_wins": 92}` |  |
| `layer_attribution_present` | `True` | `{"repair_selection": {"mean_delta": 0.094, "negative_cases": 0, "positive_cases": 34, "present_cases": 92, "zeroish_cases": 58}, "runs_with_adapter_only": 8, "runs_with_adapter_tools": 8, "source_rag": {"mean_delta": 0.415, "negative_cases": 4, "positive_cases": 84, "present_cases": 92, "zeroish_...` |  |
| `weights_accounting_consistent` | `True` | `{"matrix_weights_promoted_runs": 0, "promotion_decision": "do_not_globally_promote_lora", "weights_matrix": {"cases": 92, "runs": 8, "weights_promoted_runs": 0}, "weights_status": "weights_contribution_audited_not_promoted"}` |  |
| `user_contribution_view_passed` | `True` | `{"status": "user_contribution_view_verified", "summary": {"adapter_only_mean_delta": 0.116, "adapter_selected_cases": 3, "adapter_selected_mean_delta": -0.001, "adapter_tools_mean_delta": -0.003, "base_mean": 0.344, "cases": 92, "repair_or_selection_selected_cases": 92, "repair_selection_mean_del...` | This is a user-facing attribution readout over existing matrix/layer evidence, not a new model run. |
| `eval_surface_coverage_passed` | `True` | `{"status": "eval_surface_coverage_verified", "summary": {"base_substantive_failures": 92, "cases": 92, "category_counts": {"artifact": 20, "decision_execution": 8, "safety_forbidden": 20, "source_fact": 20, "sql_execution": 4, "structure": 20, "tool_contract_execution": 72}, "executable_cases": 8...` | This verifies machine-validator surface coverage; it does not replace external human/domain review. |
| `matrix_breadth_passed` | `True` | `{"status": "matrix_breadth_verified", "summary": {"artifact_types": ["docx", "pdf", "xlsx"], "cases": 92, "category_counts": {"artifact": 20, "decision_execution": 8, "safety_forbidden": 20, "source_fact": 20, "sql_execution": 4, "structure": 20, "tool_contract_execution": 72}, "executable_cases"...` | This verifies local/synthetic matrix breadth; it does not replace external real-user domain breadth. |
| `evaluator_falsification_matches_matrix` | `True` | `{"falsification_aggregate": {"cases": 92, "caught_mutations": 308, "false_positive_mutations": 0, "mutation_count": 308, "original_selected_validation_failures": 0, "runs": 8}, "falsification_status": "evaluator_falsification_passed", "matrix_cases": 92, "matrix_runs": 8}` |  |
| `extraction_provenance_passed` | `True` | `{"status": "extraction_provenance_verified", "summary": {"packs": 2, "passed_tasks": 8, "tasks": 8}}` |  |
| `split_contamination_passed` | `True` | `{"aggregate": {"answer_leak_count": 0, "domain_pack_runs": 5, "exact_leak_count": 0, "heldout_tasks": 92, "input_tuple_overlap_count": 0, "near_duplicate_count": 0, "record_tasks": 92, "runs": 8, "tool_contract_runs": 3, "training_examples": 90}, "matrix_cases": 92, "matrix_runs": 8, "status": "s...` | This is lexical/exact-answer split screening, not full semantic independence. |
| `cross_domain_negative_control_passed` | `True` | `{"status": "cross_domain_negative_control_passed", "summary": {"cross_domain_validations": 320, "domain_runs": 5, "max_wrong_domain_score": 0.341, "mean_wrong_domain_score": 0.209, "own_domain_selected_clean": 20, "source_cases": 20, "target_tasks": 20, "wrong_domain_passes": 0}}` | This checks validator specificity over existing selected outputs; it is not a full wrong-source generation run. |
| `wrong_source_dependency_passed` | `True` | `{"status": "wrong_source_dependency_passed", "summary": {"correct_source_passes": 8, "cross_pack_wrong_source_controls": 8, "cross_pack_wrong_source_passes": 0, "decision_tasks": 8, "domains": ["member_benefits_v4_noisy_manual", "field_ops_v5_adversarial_scanned_pdf_sources"], "empty_source_contr...` | This covers current machine-checkable extracted-decision domains, not every open-ended artifact domain. |
| `open_ended_source_mutation_passed` | `True` | `{"status": "open_ended_source_mutation_passed", "summary": {"cases": 12, "cases_with_mutations": 12, "clean_passes": 12, "domains": ["architect_studio_v1", "analytics_sql_v1", "founder_comms_v2_augmented_style"], "exclusions": 0, "max_mutated_score": 0.933, "mean_mutated_score": 0.757, "mutated_p...` | This is a mutation-based wrong-source/fact/citation control, not a fresh wrong-source generation run. |
| `wrong_source_generation_probe_passed` | `True` | `{"status": "wrong_source_generation_passed", "summary": {"artifact_passes": 3, "cases": 3, "domains": ["architect_studio_v1", "analytics_sql_v1", "founder_comms_v2_augmented_style"], "max_domain_score": 0.735, "mean_domain_score": 0.553, "model_load_seconds": 16.88, "source_failure_detected": 3, ...` | This is a small actual-generation wrong-source probe, not a full-domain wrong-source generation proof. |
| `wrong_source_generation_expanded_passed` | `True` | `{"status": "wrong_source_generation_passed", "summary": {"artifact_passes": 12, "cases": 12, "domains": ["architect_studio_v1", "architect_studio_v1", "architect_studio_v1", "architect_studio_v1", "analytics_sql_v1", "analytics_sql_v1", "analytics_sql_v1", "analytics_sql_v1", "founder_comms_v2_au...` | This is an expanded local wrong-source generation control, not real-user evidence or human review. |
| `claim_boundary_and_goal_status_agree` | `True` | `{"claim_status": "claim_boundary_verified", "forbidden_claims": ["The current proof uses real/anonymized user material.", "The current proof is blind human/expert-reviewed.", "LoRA/weights are globally promoted.", "The base model weights alone reliably learned the domains."], "goal_complete": fal...` |  |
| `external_validity_gates_still_open` | `True` | `{"blind_goal_requirement_satisfied": false, "blind_review_status": "waiting_for_reviews", "real_user_child_statuses": {"external_validity": {"goal_complete": false, "open_requirements": ["blind_human_or_expert_review", "real_or_anonymized_user_domain_material"], "status": "external_validity_open"...` | The ledger intentionally keeps the full goal open until real/anonymized material and blind human/expert review pass. |

## Open Requirements

- `real_or_anonymized_user_domain_material`
- `blind_human_or_expert_review`

## Artifact Manifest

- `matrix`: `docs/runs/v32_domain_learning_proof_matrix_20260630.json` sha256 `c070e976b4fd62415c1188b8e9505241c94396db8fcd6dcbe46b8381a01ae21b`
- `proof_audit`: `docs/runs/v32_learning_factory_goal_proof_audit_20260630.json` sha256 `820da431b7e05317dc3ae5a0b7089ef3647c43527159c9e28faa7c4cbec791b7`
- `extraction_audit`: `docs/runs/v33_extraction_provenance_audit_20260630.json` sha256 `b2a5d5f3fdf3e7ebdf3aa1e540ccd48dbe93b5a810d0efb04958255ae1936397`
- `layer_audit`: `docs/runs/v34_layer_isolation_audit_20260630.json` sha256 `3b92e5e06e4b35e138ee727e273364a62a540a8d653054d97e54e9ddab32467e`
- `claim_audit`: `docs/runs/v35_claim_boundary_audit_20260630.json` sha256 `2473da069ad1b3499d6f9c5ed7e2aa250ce270697392c47e00b12d0559a332ba`
- `goal_status`: `docs/runs/v36_goal_status_audit_20260630.json` sha256 `d56d42f16ba68b55e12418f86deab6833e1bd3d44bee717c246540b7ee1f003e`
- `blind_review_consensus`: `docs/runs/v38_blind_review_consensus_audit_20260630.json` sha256 `9547771fe7f192a800ebef033f9251fa64578b69a8488a9a1b39bd8a67fd1899`
- `real_user_pipeline`: `docs/runs/v43_real_user_external_pipeline_20260630/real_user_external_pipeline.json` sha256 `5f336da32d03f58dfc357aff9b53c2fd63c58df5c34cb45cff948a16bd5dd86b`
- `weights_contribution`: `docs/runs/v44_weights_contribution_audit_20260630.json` sha256 `2452a86b224cdc52f1b1df7462656862ad6cde0cb3e5e78ed649d52193d5b6dc`
- `user_contribution`: `docs/runs/v63_user_contribution_audit_20260630.json` sha256 `6b0124b84527fdcca07b64604a7caf1befc62d4ef2010e56af03c46cba16c400`
- `eval_surface_coverage`: `docs/runs/v65_eval_surface_coverage_audit_20260630.json` sha256 `2a29df146c6132c7cdc1c946a6f80a6ef973d5725c6025031cd75cde6fd6e01a`
- `matrix_breadth`: `docs/runs/v67_matrix_breadth_audit_20260630.json` sha256 `6ab4b89a120d19ece7ef0b67bcb34b56b757aed2c30f1fb1fa1d168e93fc9d4e`
- `evaluator_falsification`: `docs/runs/v45_evaluator_falsification_audit_20260630.json` sha256 `0c4bbb103ffe8b4d5901a8074b66ec1ef5d54044c3ecfcb8fd2b717e4ec30e41`
- `split_contamination`: `docs/runs/v47_split_contamination_audit_20260630.json` sha256 `ce19e8d5f3541b7b5203d464240974ef1f7e625a64f992db00eae86685e3999c`
- `cross_domain_negative_control`: `docs/runs/v54_cross_domain_negative_control_audit_20260630.json` sha256 `17ee1abb45612fce56c2e9e94e2a1c4f2761acb381c3c6e55ff9b7b5c34eef98`
- `wrong_source_dependency`: `docs/runs/v55_wrong_source_dependency_audit_20260630.json` sha256 `bbc8230f39b3856940a8ae4307d120a5df399bc7dd85e936adf9545f9969cb40`
- `open_ended_source_mutation`: `docs/runs/v57_open_ended_source_mutation_audit_20260630.json` sha256 `f45e43eaaf803bc6436955847ff500f713cc5b7a42ac295986c7ff812abecbb3`
- `wrong_source_generation_probe`: `docs/runs/v59_wrong_source_generation_probe_20260630/wrong_source_generation_probe.json` sha256 `0719ac64042522eef62c39803efb6f12c1139ac67677f0b0970b94cbf6838855`
- `wrong_source_generation_expanded`: `docs/runs/v61_wrong_source_generation_expanded_20260630/wrong_source_generation_probe.json` sha256 `7103a9dc7d7f574c74543688418d0c563a569938a707b3c5b93480236fec1a2e`

## Forbidden Claims

- The full learning-factory goal is complete.
- The proof uses real/anonymized user material.
- The proof has completed blind human/domain-expert review.
- LoRA/weights are globally promoted.
