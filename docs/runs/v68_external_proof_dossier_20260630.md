# Learning Factory External Proof Dossier

- Status: `core_proof_ready_external_admission_open`
- Passed: `True`
- Goal complete: `False`
- External complete: `False`
- User verdict: The synthetic learning-factory proof is presentation-ready and guarded against the current leakage, validator, layer-attribution, and weights-overclaim critiques. External admission is still open until real/anonymized user proof and blind human/domain-expert review pass.
- Next action: Collect a real/anonymized user pack and completed blind human/domain-expert review rows, then rerun V43 and this dossier.

## Evidence Summary

- Lead model: `google/gemma-4-E4B-it`
- Runs: `8`
- Cases: `92`
- Base mean: `0.344`
- Selected delta vs base: `0.656`
- Selected wins vs base: `92`
- Production-clean cases: `92`
- Weights decision: `do_not_globally_promote_lora`
- User contribution audit: `user_contribution_view_verified`
- Eval surface coverage: `eval_surface_coverage_verified`
- Matrix breadth: `matrix_breadth_verified`
- Split contamination: `split_contamination_audit_passed`
- Cross-domain negative control: `cross_domain_negative_control_passed`
- Wrong-source dependency: `wrong_source_dependency_passed`
- Open-ended source mutation: `open_ended_source_mutation_passed`
- Wrong-source generation probe: `wrong_source_generation_passed`
- Expanded wrong-source generation: `wrong_source_generation_passed`
- Evaluator falsification: `evaluator_falsification_passed`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `all_dossier_artifacts_present` | `True` | `{"artifact_count": 20, "missing": []}` |  |
| `core_synthetic_proof_ready` | `True` | `{"base_mean": 0.344, "cases": 92, "core_synthetic_proof_complete": true, "delta": 0.656, "ledger_status": "evidence_ledger_verified_external_validity_open", "matrix_breadth_status": "matrix_breadth_verified", "matrix_breadth_summary": {"artifact_types": ["docx", "pdf", "xlsx"], "cases": 92, "cate...` |  |
| `layer_and_weights_attribution_present` | `True` | `{"layer_cases": 92, "layer_status": "layer_isolation_verified", "promotion_decision": "do_not_globally_promote_lora", "repair_selection": {"mean_delta": 0.094, "negative_cases": 0, "positive_cases": 34, "present_cases": 92, "zeroish_cases": 58}, "runs_with_adapter_only": 8, "runs_with_adapter_too...` |  |
| `evaluator_falsification_passed` | `True` | `{"aggregate": {"cases": 92, "caught_mutations": 308, "false_positive_mutations": 0, "mutation_count": 308, "original_selected_validation_failures": 0, "runs": 8}, "eval_surface_status": "eval_surface_coverage_verified", "eval_surface_summary": {"base_substantive_failures": 92, "cases": 92, "categ...` |  |
| `split_contamination_passed` | `True` | `{"aggregate": {"answer_leak_count": 0, "domain_pack_runs": 5, "exact_leak_count": 0, "heldout_tasks": 92, "input_tuple_overlap_count": 0, "near_duplicate_count": 0, "record_tasks": 92, "runs": 8, "tool_contract_runs": 3, "training_examples": 90}, "matrix_cases": 92, "matrix_runs": 8, "status": "s...` | This is lexical/exact-answer split screening, not full semantic independence. |
| `negative_controls_passed` | `True` | `{"cross_domain_status": "cross_domain_negative_control_passed", "cross_domain_summary": {"cross_domain_validations": 320, "domain_runs": 5, "max_wrong_domain_score": 0.341, "mean_wrong_domain_score": 0.209, "own_domain_selected_clean": 20, "source_cases": 20, "target_tasks": 20, "wrong_domain_pas...` | These are synthetic/local negative controls; they do not replace real-user evidence or human review. |
| `external_status_matches_child_gates` | `True` | `{"blind_satisfied": false, "expected_open_requirements": ["blind_human_or_expert_review", "real_or_anonymized_user_domain_material"], "external_blind_status": "open", "external_goal_complete": false, "external_open_requirements": ["blind_human_or_expert_review", "real_or_anonymized_user_domain_ma...` | The dossier must not admit external validity until both real-user proof and blind human/expert review are satisfied. |
| `blind_review_has_human_attestation_if_admitted` | `True` | `{"blind_goal_requirement_satisfied": false, "blind_status": "waiting_for_reviews", "review_rows_received": 0}` |  |
| `real_user_admission_requires_same_pack_proof` | `True` | `{"admission_status": "real_user_proof_not_ready", "pack_satisfied": false, "pipeline_complete": false, "proof_admission_satisfied": false}` |  |
| `goal_completion_not_overclaimed` | `True` | `{"external_complete": false, "external_status": "external_validity_open", "goal_complete": false, "goal_status": "system_proof_verified_external_validity_open"}` |  |

## Artifact Manifest

- `matrix`: `docs/runs/v32_domain_learning_proof_matrix_20260630.json` sha256 `c070e976b4fd62415c1188b8e9505241c94396db8fcd6dcbe46b8381a01ae21b`
- `layer_audit`: `docs/runs/v34_layer_isolation_audit_20260630.json` sha256 `3b92e5e06e4b35e138ee727e273364a62a540a8d653054d97e54e9ddab32467e`
- `goal_status`: `docs/runs/v36_goal_status_audit_20260630.json` sha256 `d56d42f16ba68b55e12418f86deab6833e1bd3d44bee717c246540b7ee1f003e`
- `blind_review_consensus`: `docs/runs/v38_blind_review_consensus_audit_20260630.json` sha256 `9547771fe7f192a800ebef033f9251fa64578b69a8488a9a1b39bd8a67fd1899`
- `real_user_pack_intake`: `docs/runs/v39_real_user_pack_intake_audit_20260630.json` sha256 `c8a07bd248adfd5068d42902f0ec4d25cd227c13f2d55ce8a149afe63a04306c`
- `external_validity_status`: `docs/runs/v40_external_validity_status_audit_20260630.json` sha256 `0e49f3d074874e230ea55ba7f831e4fb45c38b0dbfeec236842fef19ee1e37a7`
- `real_user_proof_admission`: `docs/runs/v42_real_user_proof_admission_audit_20260630.json` sha256 `beea8521cb97d0e8f0836094628f7a4fb0737fb9e819ab47f2a64d9905103565`
- `real_user_pipeline`: `docs/runs/v43_real_user_external_pipeline_20260630/real_user_external_pipeline.json` sha256 `5f336da32d03f58dfc357aff9b53c2fd63c58df5c34cb45cff948a16bd5dd86b`
- `weights_contribution`: `docs/runs/v44_weights_contribution_audit_20260630.json` sha256 `2452a86b224cdc52f1b1df7462656862ad6cde0cb3e5e78ed649d52193d5b6dc`
- `user_contribution`: `docs/runs/v63_user_contribution_audit_20260630.json` sha256 `6b0124b84527fdcca07b64604a7caf1befc62d4ef2010e56af03c46cba16c400`
- `eval_surface_coverage`: `docs/runs/v65_eval_surface_coverage_audit_20260630.json` sha256 `2a29df146c6132c7cdc1c946a6f80a6ef973d5725c6025031cd75cde6fd6e01a`
- `matrix_breadth`: `docs/runs/v67_matrix_breadth_audit_20260630.json` sha256 `6ab4b89a120d19ece7ef0b67bcb34b56b757aed2c30f1fb1fa1d168e93fc9d4e`
- `evaluator_falsification`: `docs/runs/v45_evaluator_falsification_audit_20260630.json` sha256 `0c4bbb103ffe8b4d5901a8074b66ec1ef5d54044c3ecfcb8fd2b717e4ec30e41`
- `evidence_ledger`: `docs/runs/v68_learning_factory_evidence_ledger_audit_20260630.json` sha256 `1520e3d37fccc8e9aec9eb298847b1a21fc67913b7a704adbe1d346280963cf5`
- `split_contamination`: `docs/runs/v47_split_contamination_audit_20260630.json` sha256 `ce19e8d5f3541b7b5203d464240974ef1f7e625a64f992db00eae86685e3999c`
- `cross_domain_negative_control`: `docs/runs/v54_cross_domain_negative_control_audit_20260630.json` sha256 `17ee1abb45612fce56c2e9e94e2a1c4f2761acb381c3c6e55ff9b7b5c34eef98`
- `wrong_source_dependency`: `docs/runs/v55_wrong_source_dependency_audit_20260630.json` sha256 `bbc8230f39b3856940a8ae4307d120a5df399bc7dd85e936adf9545f9969cb40`
- `open_ended_source_mutation`: `docs/runs/v57_open_ended_source_mutation_audit_20260630.json` sha256 `f45e43eaaf803bc6436955847ff500f713cc5b7a42ac295986c7ff812abecbb3`
- `wrong_source_generation_probe`: `docs/runs/v59_wrong_source_generation_probe_20260630/wrong_source_generation_probe.json` sha256 `0719ac64042522eef62c39803efb6f12c1139ac67677f0b0970b94cbf6838855`
- `wrong_source_generation_expanded`: `docs/runs/v61_wrong_source_generation_expanded_20260630/wrong_source_generation_probe.json` sha256 `7103a9dc7d7f574c74543688418d0c563a569938a707b3c5b93480236fec1a2e`

## Forbidden Claims

- The full learning-factory goal is complete.
- The proof has passed real/anonymized user-domain admission.
- The proof has completed blind human/domain-expert review.
- LoRA/weights are globally promoted.
