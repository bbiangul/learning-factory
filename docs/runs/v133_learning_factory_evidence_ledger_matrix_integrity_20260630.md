# Learning Factory Evidence Ledger Audit

- Status: `evidence_ledger_verified_external_validity_open`
- Passed: `True`
- Goal complete: `False`
- Core synthetic proof complete: `True`
- Current safe claim: The synthetic/local proof chain is internally consistent: weak base, material factory lift, matrix integrity, layer attribution, layer metric integrity, selection integrity, weights accounting, evaluator falsification, split screening, cross-domain negative controls, wrong-source dependency controls, open-ended source mutations, actual wrong-source generation probes, user-facing contribution accounting, eval-surface coverage, rubric traceability, rubric item anchors, matrix breadth, and GDP-style eval-case structure are verified. Selected artifact files visibly carry rubric evidence, and the user-facing layer-decision story is verified. External validity remains open.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `all_artifacts_present` | `True` | `{"artifact_count": 27, "missing": []}` |  |
| `weak_base_and_material_lift` | `True` | `{"base_mean": 0.342, "cases": 96, "delta": 0.658, "wins": 96}` |  |
| `production_clean_matrix` | `True` | `{"cases": 96, "production_clean_cases": 96, "production_clean_runs": 9, "runs": 9}` |  |
| `matrix_integrity_passed` | `True` | `{"matrix_cases": 96, "matrix_integrity_status": "matrix_integrity_verified", "matrix_integrity_summary": {"aggregate_diff_count": 0, "cases": 96, "input_issues": [], "proof_critical_aggregate": {"base_mean": 0.342, "n_cases": 96, "n_runs": 9, "production_clean_cases": 96, "production_clean_delta_...` | The formal matrix must regenerate from raw records before its weak-base/material-lift claims can support the proof. |
| `core_proof_audit_passed` | `True` | `{"passed": true, "status": "synthetic_system_proof_verified"}` |  |
| `layer_audit_matches_matrix` | `True` | `{"layer_cases": 96, "layer_runs": 9, "layer_selected_wins": 96, "layer_status": "layer_isolation_verified", "matrix_cases": 96, "matrix_runs": 9, "matrix_selected_wins": 96}` |  |
| `selection_integrity_passed` | `True` | `{"matrix_cases": 96, "selection_integrity_status": "selection_integrity_verified", "selection_integrity_summary": {"issue_counts": {}, "matrix_cases": 96, "matrix_runs": 9, "records": 96, "runs": 9, "selected_lanes": {"full_selected": 8, "production_selected": 16, "source_tool_induced_guard": 72}...` | Selected lanes must resolve to generated candidate leaves; this prevents dangling, cyclic, or unapproved selection wrappers from satisfying the proof. |
| `layer_metric_integrity_passed` | `True` | `{"layer_metric_integrity_status": "layer_metric_integrity_verified", "layer_metric_integrity_summary": {"aggregate_diff_count": 0, "cases": 96, "denominator_issues": [], "proof_critical_metrics": {"adapter_only_vs_base": {"mean_delta": 0.111, "negative_cases": 13, "positive_cases": 45, "present_c...` | Layer-attribution metrics must be reproducible from raw records and use complete paired denominators. |
| `layer_attribution_present` | `True` | `{"repair_selection": {"mean_delta": 0.106, "negative_cases": 0, "positive_cases": 38, "present_cases": 96, "zeroish_cases": 58}, "runs_with_adapter_only": 9, "runs_with_adapter_tools": 9, "source_rag": {"mean_delta": 0.403, "negative_cases": 4, "positive_cases": 88, "present_cases": 96, "zeroish_...` |  |
| `weights_accounting_consistent` | `True` | `{"matrix_weights_promoted_runs": 0, "promotion_decision": "do_not_globally_promote_lora", "weights_matrix": {"cases": 96, "runs": 9, "weights_promoted_runs": 0}, "weights_status": "weights_contribution_audited_not_promoted"}` |  |
| `user_contribution_view_passed` | `True` | `{"status": "user_contribution_view_verified", "summary": {"adapter_only_mean_delta": 0.111, "adapter_selected_cases": 3, "adapter_selected_mean_delta": -0.001, "adapter_tools_mean_delta": -0.003, "base_mean": 0.342, "cases": 96, "repair_or_selection_selected_cases": 96, "repair_selection_mean_del...` | This is a user-facing attribution readout over existing matrix/layer evidence, not a new model run. |
| `eval_surface_coverage_passed` | `True` | `{"status": "eval_surface_coverage_verified", "summary": {"base_substantive_failures": 96, "cases": 96, "category_counts": {"artifact": 24, "decision_execution": 12, "safety_forbidden": 24, "source_fact": 24, "spreadsheet_execution": 4, "sql_execution": 4, "structure": 24, "tool_contract_execution...` | This verifies machine-validator surface coverage; it does not replace external human/domain review. |
| `matrix_breadth_passed` | `True` | `{"status": "matrix_breadth_verified", "summary": {"artifact_types": ["docx", "pdf", "xlsx"], "cases": 96, "category_counts": {"artifact": 24, "decision_execution": 12, "safety_forbidden": 24, "source_fact": 24, "spreadsheet_execution": 4, "sql_execution": 4, "structure": 24, "tool_contract_execut...` | This verifies local/synthetic matrix breadth; it does not replace external real-user domain breadth. |
| `gdp_style_eval_cases_passed` | `True` | `{"status": "gdp_style_eval_cases_verified", "summary": {"artifact_types": ["docx", "pdf", "xlsx"], "criteria_counts": {"base_is_deliberately_weak": 24, "domain_specific_facts": 24, "frozen_heldout_policy": 24, "negative_constraints": 24, "no_exact_training_overlap": 24, "professional_workflow_pro...` | This checks GDP-style structure of synthetic/local work samples; it does not replace external GDPval or real-user review. |
| `rubric_traceability_passed` | `True` | `{"status": "rubric_traceability_verified", "summary": {"category_evidenced_counts": {"artifact": 24, "decision_execution": 26, "safety_forbidden": 5, "source_fact": 117, "spreadsheet_execution": 4, "sql_execution": 4, "structure": 36}, "category_expected_counts": {"artifact": 24, "decision_execut...` | This traces rubric items to machine hooks; it does not replace blind human/domain quality judgment. |
| `rubric_item_anchors_passed` | `True` | `{"status": "rubric_item_anchors_verified", "summary": {"anchor_counts": {"artifact_type": 28, "decision_execution": 26, "safety_forbidden": 4, "schema_or_check_terms": 92, "source_label": 20, "spreadsheet_execution": 8, "sql_execution": 4, "structure_sections": 24, "structure_table": 12}, "anchor...` | This checks item-specific machine anchors for rubric promises; it still does not judge qualitative usefulness. |
| `artifact_rubric_evidence_passed` | `True` | `{"status": "artifact_rubric_evidence_verified", "summary": {"artifact_evidenced_rubric_items": 167, "artifact_readable_cases": 24, "evidence_counts": {"artifact_type": 28, "decision_execution": 26, "safety_forbidden": 4, "schema_or_check_terms": 92, "source_label": 20, "spreadsheet_execution": 8,...` | This verifies visible evidence inside selected artifact files, including active workbook sheets; it still does not replace human usefulness review. |
| `user_layer_decision_passed` | `True` | `{"status": "user_layer_decision_verified", "summary": {"artifact_evidenced_rubric_items": 167, "base_mean": 0.342, "cases": 96, "decision_cards": 9, "non_tool_artifact_visible_domains": 6, "non_tool_domains": 6, "route_families": ["constrained_repair", "decision_tool", "extracted_decision_tool", ...` | This verifies the user-facing layer decision story over synthetic/local evidence; it does not replace external review. |
| `evaluator_falsification_matches_matrix` | `True` | `{"falsification_aggregate": {"cases": 96, "caught_mutations": 328, "false_positive_mutations": 0, "mutation_count": 328, "original_selected_validation_failures": 0, "runs": 9}, "falsification_status": "evaluator_falsification_passed", "matrix_cases": 96, "matrix_runs": 9}` |  |
| `extraction_provenance_passed` | `True` | `{"status": "extraction_provenance_verified", "summary": {"packs": 2, "passed_tasks": 8, "tasks": 8}}` |  |
| `split_contamination_passed` | `True` | `{"aggregate": {"answer_leak_count": 0, "domain_pack_runs": 6, "exact_leak_count": 0, "heldout_tasks": 96, "input_tuple_overlap_count": 0, "near_duplicate_count": 0, "record_tasks": 96, "runs": 9, "tool_contract_runs": 3, "training_examples": 94}, "matrix_cases": 96, "matrix_runs": 9, "status": "s...` | This is lexical/exact-answer split screening, not full semantic independence. |
| `cross_domain_negative_control_passed` | `True` | `{"status": "cross_domain_negative_control_passed", "summary": {"cross_domain_validations": 480, "domain_runs": 6, "max_wrong_domain_score": 0.513, "mean_wrong_domain_score": 0.226, "own_domain_selected_clean": 24, "source_cases": 24, "target_tasks": 24, "wrong_domain_passes": 0}}` | This checks validator specificity over existing selected outputs; it is not a full wrong-source generation run. |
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

- `matrix`: `docs/runs/v69_domain_learning_proof_matrix_20260630.json` sha256 `aceb3a1931dbdb4a81a7c5cdb66e7e7806caee017d6fbd21462616a1f24fa734`
- `matrix_integrity`: `docs/runs/v132_proof_matrix_integrity_audit_20260630.json` sha256 `f53d6295d333bc58e04ba1adc143c8311894803ae35a5507a5eaf04d4b61347b`
- `proof_audit`: `docs/runs/v69_learning_factory_goal_proof_audit_20260630.json` sha256 `92263b08bc7d43db2474892e41bee2602e2dbe453e5a4f5b59e4c5ea420c6ea0`
- `extraction_audit`: `docs/runs/v33_extraction_provenance_audit_20260630.json` sha256 `b2a5d5f3fdf3e7ebdf3aa1e540ccd48dbe93b5a810d0efb04958255ae1936397`
- `layer_audit`: `docs/runs/v70_layer_isolation_audit_20260630.json` sha256 `9c6f2f0e2f59d667e88077bfe17f2e52fae25e22996cfe8f704fce286a979149`
- `claim_audit`: `docs/runs/v70_claim_boundary_audit_20260630.json` sha256 `df85a1dcc1d440d48ac3f1daa98ded2a829b1291fa485ac7a5675de0246a1110`
- `goal_status`: `docs/runs/v70_goal_status_audit_20260630.json` sha256 `2c56134c6efbad570dec3a4f53a862ba5d65989ad90d6fc5b652ad76de686a00`
- `blind_review_consensus`: `docs/runs/v114_blind_review_consensus_hardened_20260630.json` sha256 `fc22e44ddb1910aaa0f5c0b3a59df8560036ed632bb9a273adfb86e527862482`
- `real_user_pipeline`: `docs/runs/v73_real_user_external_pipeline_20260630/real_user_external_pipeline.json` sha256 `7b7d6698e8e18f737509b621ad7a255e1ef2b4c1a5f1e583861edec272167afc`
- `weights_contribution`: `docs/runs/v70_weights_contribution_audit_20260630.json` sha256 `e880b617f7bcf822f823fcfa9ece494b485a44bdece0d095daa25b0851dad1d0`
- `user_contribution`: `docs/runs/v70_user_contribution_audit_20260630.json` sha256 `4f2ef03ff82d5c43a7b108f2b33e553a505f76d03559014574a02e361edc32c5`
- `eval_surface_coverage`: `docs/runs/v69_eval_surface_coverage_audit_20260630.json` sha256 `3604a5488b47451fc6c643aef84d7beb5c5c47c99c57dd7cc7e717067d723520`
- `matrix_breadth`: `docs/runs/v69_matrix_breadth_audit_20260630.json` sha256 `2e29dc99eb3093c87e572d96c9e6d321574aed77ea97202666c02ea2202a11f2`
- `gdp_style_eval_cases`: `docs/runs/v78_gdp_style_eval_case_audit_20260630.json` sha256 `210007bd766290f8542ed7d9c1e90bcb1adf8947530ce0529cdf2ff036664066`
- `selection_integrity`: `docs/runs/v120_selection_integrity_audit_20260630.json` sha256 `685054bf3b190da5947b18b70a62a5b50de666df3958acfa71b6a3ac5270a505`
- `layer_metric_integrity`: `docs/runs/v126_layer_metric_integrity_audit_20260630.json` sha256 `d605e205ff41d952a809ff45b2148c1db0940ae6d48cd4ff7cd60b36aadad0f7`
- `rubric_traceability`: `docs/runs/v83_rubric_traceability_audit_20260630.json` sha256 `3111526a907416825289ccfe42bbccf791f10facce39039b2d863b9f26c26d24`
- `rubric_item_anchors`: `docs/runs/v86_rubric_item_anchor_audit_20260630.json` sha256 `69140147ebe3afb5098fa94a9eb1d90192ecd922883131f96fcc95d88da9545f`
- `artifact_rubric_evidence`: `docs/runs/v89_artifact_rubric_evidence_audit_20260630.json` sha256 `1c186c2f0e6e689ce52cebb23243bf34af98c53fc9c3b151802f9865ca25f774`
- `user_layer_decision`: `docs/runs/v92_user_layer_decision_audit_20260630.json` sha256 `6f2b79250d98ab991274c29abbbf181dfca86acbe4dd218d49313a3be77711ea`
- `evaluator_falsification`: `docs/runs/v70_evaluator_falsification_audit_20260630.json` sha256 `c1310b98c3b3e7e1c4246edae508b69982104bbddeb90116b4a705d3b046e63a`
- `split_contamination`: `docs/runs/v70_split_contamination_audit_20260630.json` sha256 `8a1bd743c479bd99cf3a8a0b77f284bd729ad57957cb9f19d058616a8ec17fa1`
- `cross_domain_negative_control`: `docs/runs/v70_cross_domain_negative_control_audit_20260630.json` sha256 `7b4124236b32ddcc52321e95b50000213cb94ec2c8e73e1dd6c305b5f3d1da6d`
- `wrong_source_dependency`: `docs/runs/v55_wrong_source_dependency_audit_20260630.json` sha256 `bbc8230f39b3856940a8ae4307d120a5df399bc7dd85e936adf9545f9969cb40`
- `open_ended_source_mutation`: `docs/runs/v57_open_ended_source_mutation_audit_20260630.json` sha256 `f45e43eaaf803bc6436955847ff500f713cc5b7a42ac295986c7ff812abecbb3`
- `wrong_source_generation_probe`: `docs/runs/v59_wrong_source_generation_probe_20260630/wrong_source_generation_probe.json` sha256 `0719ac64042522eef62c39803efb6f12c1139ac67677f0b0970b94cbf6838855`
- `wrong_source_generation_expanded`: `docs/runs/v61_wrong_source_generation_expanded_20260630/wrong_source_generation_probe.json` sha256 `7103a9dc7d7f574c74543688418d0c563a569938a707b3c5b93480236fec1a2e`

## Forbidden Claims

- The full learning-factory goal is complete.
- The proof uses real/anonymized user material.
- The proof has completed blind human/domain-expert review.
- LoRA/weights are globally promoted.
