# Learning Factory External Proof Dossier

- Status: `core_proof_ready_external_admission_open`
- Passed: `True`
- Goal complete: `False`
- External complete: `False`
- User verdict: The synthetic learning-factory proof is presentation-ready and guarded against the current leakage, validator, layer-attribution, and weights-overclaim critiques. External admission is still open until real/anonymized user proof and blind human/domain-expert review pass.
- Next action: Collect a real/anonymized user pack and completed blind human/domain-expert review rows, then rerun the external return pipeline and this dossier.

## Evidence Summary

- Lead model: `google/gemma-4-E4B-it`
- Runs: `9`
- Cases: `96`
- Base mean: `0.342`
- Selected delta vs base: `0.658`
- Selected wins vs base: `96`
- Production-clean cases: `96`
- Matrix integrity: `matrix_integrity_verified`
- Weights decision: `do_not_globally_promote_lora`
- Weights admission: `weights_lane_exercised_conditional_not_globally_admitted`
- Weights routing: `weights_routing_decision_verified`
- Weights selection provenance: `weights_selection_provenance_verified`
- User contribution audit: `user_contribution_view_verified`
- Eval surface coverage: `eval_surface_coverage_verified`
- Matrix breadth: `matrix_breadth_verified`
- GDP-style eval cases: `gdp_style_eval_cases_verified`
- Verified flywheel assets: `verified_flywheel_assets_verified`
- Active gap learning: `active_gap_learning_verified`
- Playbook induction: `playbook_induction_verified`
- Playbook activation: `playbook_activation_verified`
- Playbook persistence: `playbook_persistence_verified`
- Unified learning surface: `unified_learning_surface_verified`
- Active gap answer guard: `active_gap_answer_guard_verified`
- Specialist interview: `specialist_interview_verified`
- Interview context learning: `interview_context_learning_verified`
- User-perspective learning loop: `user_perspective_learning_loop_verified`
- Selection integrity: `selection_integrity_verified`
- Selection policy: `selection_policy_verified`
- Layer metric integrity: `layer_metric_integrity_verified`
- Rubric traceability: `rubric_traceability_verified`
- Rubric item anchors: `rubric_item_anchors_verified`
- Artifact rubric evidence: `artifact_rubric_evidence_verified`
- User layer decision: `user_layer_decision_verified`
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
| `all_dossier_artifacts_present` | `True` | `{"artifact_count": 52, "missing": []}` |  |
| `core_synthetic_proof_ready` | `True` | `{"active_gap_answer_guard_status": "active_gap_answer_guard_verified", "active_gap_answer_guard_summary": {"answer_after_context_correct": 6, "ask_first_correct": 6, "domain_count": 6, "domains": ["analytics_sql_v1", "architect_studio_v1", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_...` |  |
| `interview_context_learned_and_reused` | `True` | `{"status": "interview_context_learning_verified", "summary": {"answer_from_learned_context_correct": 7, "answer_surface": "Engine.answer_with_knowledge_gap_guard / POST /knowledge-gap/answer", "computer_context_cases": 1, "context_learning_correct": 7, "domain_count": 7, "domains": ["analytics_sq...` | This proves interview answers become durable reusable context through the guarded answer path; it does not prove live web recommendation quality or weights internalization. |
| `user_perspective_learning_loop_passed` | `True` | `{"status": "user_perspective_learning_loop_verified", "summary": {"answer_surface": "Engine.answer_with_knowledge_gap_guard / POST /knowledge-gap/answer", "computer_recommendation_cases": 1, "context_learning_correct": 7, "domain_count": 7, "domains": ["analytics_sql_v1", "architect_studio_v1", "...` | This verifies the nontechnical user learning loop: plan, ask, learn context, answer through sources/tools/repair/selection, and keep weights gated. |
| `layer_and_weights_attribution_present` | `True` | `{"conditional_weight_signal_admitted": true, "contribution_budget": {"base_mean": 0.342, "budget_type": "non_additive_layer_evidence_budget", "cases": 96, "gdp_style_non_tool_slice": {"adapter_only_mean_delta": -0.008, "adapter_selected_cases": 3, "adapter_selected_mean_delta": -0.005, "cases": 2...` |  |
| `evaluator_falsification_passed` | `True` | `{"aggregate": {"cases": 96, "caught_mutations": 328, "false_positive_mutations": 0, "mutation_count": 328, "original_selected_validation_failures": 0, "runs": 9}, "eval_surface_status": "eval_surface_coverage_verified", "eval_surface_summary": {"base_substantive_failures": 96, "cases": 96, "categ...` | Falsification checks corrupted outputs; calibration adds conservative benign positive controls to reduce false-negative risk. |
| `gdp_style_eval_cases_passed` | `True` | `{"diversity_status": "gdp_style_diversity_verified", "diversity_summary": {"artifact_signatures": ["docx", "docx+xlsx", "pdf"], "cross_family_pairs": 240, "duplicate_prompt_groups": 0, "duplicate_rubric_groups": 0, "duplicate_task_id_groups": 0, "duplicate_title_groups": 0, "families": ["analytic...` | This checks GDP-style structure plus deterministic semantic-facet coverage of synthetic/local work samples; it does not replace external GDPval or real-user review. |
| `rubric_traceability_passed` | `True` | `{"status": "rubric_traceability_verified", "summary": {"category_evidenced_counts": {"artifact": 24, "decision_execution": 26, "safety_forbidden": 5, "source_fact": 117, "spreadsheet_execution": 4, "sql_execution": 4, "structure": 36}, "category_expected_counts": {"artifact": 24, "decision_execut...` | This traces rubric items to machine hooks; it does not replace blind human/domain quality judgment. |
| `rubric_item_anchors_passed` | `True` | `{"status": "rubric_item_anchors_verified", "summary": {"anchor_counts": {"artifact_type": 28, "decision_execution": 26, "safety_forbidden": 4, "schema_or_check_terms": 92, "source_label": 20, "spreadsheet_execution": 8, "sql_execution": 4, "structure_sections": 24, "structure_table": 12}, "anchor...` | This checks item-specific machine anchors for rubric promises; it still does not judge qualitative usefulness. |
| `artifact_rubric_evidence_passed` | `True` | `{"status": "artifact_rubric_evidence_verified", "summary": {"artifact_evidenced_rubric_items": 167, "artifact_readable_cases": 24, "evidence_counts": {"artifact_type": 28, "decision_execution": 26, "safety_forbidden": 4, "schema_or_check_terms": 92, "source_label": 20, "spreadsheet_execution": 8,...` | This verifies visible evidence inside selected artifact files, including active workbook sheets; it still does not replace human usefulness review. |
| `user_layer_decision_passed` | `True` | `{"status": "user_layer_decision_verified", "summary": {"artifact_evidenced_rubric_items": 167, "base_mean": 0.342, "cases": 96, "decision_cards": 9, "non_tool_artifact_visible_domains": 6, "non_tool_domains": 6, "route_families": ["constrained_repair", "decision_tool", "extracted_decision_tool", ...` | This verifies the user-facing layer decision story over synthetic/local evidence; it does not replace external review. |
| `split_contamination_passed` | `True` | `{"aggregate": {"answer_leak_count": 0, "domain_pack_runs": 6, "exact_leak_count": 0, "heldout_tasks": 96, "input_tuple_overlap_count": 0, "near_duplicate_count": 0, "record_tasks": 96, "runs": 9, "tool_contract_runs": 3, "training_examples": 94}, "matrix_cases": 96, "matrix_runs": 9, "status": "s...` | This is lexical/exact-answer split screening, not full semantic independence. |
| `negative_controls_passed` | `True` | `{"cross_domain_status": "cross_domain_negative_control_passed", "cross_domain_summary": {"cross_domain_validations": 480, "domain_runs": 6, "max_wrong_domain_score": 0.513, "mean_wrong_domain_score": 0.226, "own_domain_selected_clean": 24, "source_cases": 24, "target_tasks": 24, "wrong_domain_pas...` | These are synthetic/local negative controls; they do not replace real-user evidence or human review. |
| `external_status_matches_child_gates` | `True` | `{"blind_satisfied": true, "expected_open_requirements": ["user_perspective_interaction_review"], "external_blind_status": "satisfied", "external_goal_complete": false, "external_open_requirements": ["user_perspective_interaction_review"], "external_real_user_status": "satisfied", "interaction_rev...` | The dossier must not admit external validity until real-user proof, blind human/expert review, and any claimed user-loop interaction review are satisfied. |
| `blind_review_has_human_attestation_if_admitted` | `True` | `{"blind_goal_requirement_satisfied": true, "blind_status": "blind_review_consensus_passed", "review_rows_received": 48}` |  |
| `real_user_admission_requires_same_pack_proof` | `True` | `{"admission_status": "real_user_proof_admitted", "pack_satisfied": true, "pipeline_complete": true, "proof_admission_satisfied": true}` |  |
| `goal_completion_not_overclaimed` | `True` | `{"external_complete": false, "external_status": "external_validity_open", "goal_complete": false, "goal_status": "goal_complete"}` |  |

## Artifact Manifest

- `matrix`: `docs/runs/v69_domain_learning_proof_matrix_20260630.json` sha256 `aceb3a1931dbdb4a81a7c5cdb66e7e7806caee017d6fbd21462616a1f24fa734`
- `matrix_integrity`: `docs/runs/v132_proof_matrix_integrity_audit_20260630.json` sha256 `f53d6295d333bc58e04ba1adc143c8311894803ae35a5507a5eaf04d4b61347b`
- `layer_audit`: `docs/runs/v70_layer_isolation_audit_20260630.json` sha256 `a7f74257c17dc91865ca000f8d646bfd55702f46a962053e549059650641e239`
- `goal_status`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/goal_status_after_external_intake.json` sha256 `2936ec20bfc263e07bebc2303ef7b326602b59bdc737b1cad979fdfc46ed2a30`
- `blind_review_consensus`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/blind_review_consensus_audit.json` sha256 `e6779dab8317ad10e64882ce5340b0b3f2dfe1294dd15c9a913a890a81a6f3ea`
- `real_user_pack_intake`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/real_user_pack_intake_audit.json` sha256 `a6f06b61b88d1e04f635aaae9be880255ed4e6a9e611d1a184a1dd2ed3af1e80`
- `external_validity_status`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/external_validity_status_audit.json` sha256 `32d02a47eb09d184ce5a3004e68a736711b96dbc03c2287b4a98dc2016f6d06c`
- `real_user_proof_admission`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/real_user_proof_admission_audit.json` sha256 `f32ce23fe81e1c01cd6b27d55732ac6b9f166de9d108b01137e82794cf6c523e`
- `real_user_pipeline`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/real_user_external_pipeline.json` sha256 `0badc4126fd37371312d52573b8fda157a60fd1eadb4fcf498d1cdf97bf0a024`
- `weights_contribution`: `docs/runs/v70_weights_contribution_audit_20260630.json` sha256 `e880b617f7bcf822f823fcfa9ece494b485a44bdece0d095daa25b0851dad1d0`
- `weights_lane_admission`: `docs/runs/v99_weights_lane_admission_audit_20260630.json` sha256 `896b34bfa6084c7b03224364bb1ed006f809b42ab2c7fcf3a47a3c24e008ae13`
- `weights_routing_decision`: `docs/runs/v158_weights_routing_decision_audit_20260630.json` sha256 `420f3de937431835291b79f46b465044b7e9e436c89616ec8901f9bc2af054d2`
- `weights_selection_provenance`: `docs/runs/v193_weights_selection_provenance_audit_20260630.json` sha256 `146900268fca898f2d37b6c4736d03aaf40ac900ee908237614611236f6cc329`
- `weights_benefit_boundary`: `docs/runs/v230_weights_benefit_boundary_audit_20260701.json` sha256 `ed74aa4a1359fe1e6183109fad09ce45de9ec3d2a5926235516b9a770e3abfcf`
- `contribution_budget`: `docs/runs/v231_contribution_budget_audit_20260701.json` sha256 `c54c6d985655d18502fc9aa2c6394c00f5d50eb421755ac2567d3b5638f077e3`
- `user_contribution`: `docs/runs/v70_user_contribution_audit_20260630.json` sha256 `4f2ef03ff82d5c43a7b108f2b33e553a505f76d03559014574a02e361edc32c5`
- `eval_surface_coverage`: `docs/runs/v69_eval_surface_coverage_audit_20260630.json` sha256 `3604a5488b47451fc6c643aef84d7beb5c5c47c99c57dd7cc7e717067d723520`
- `evaluator_calibration`: `docs/runs/v222_evaluator_calibration_audit_20260701.json` sha256 `4e2a95708040f32307fbdba2b009c7eb1671339bcb2ffacd8697021efd9ac0e9`
- `matrix_breadth`: `docs/runs/v69_matrix_breadth_audit_20260630.json` sha256 `2e29dc99eb3093c87e572d96c9e6d321574aed77ea97202666c02ea2202a11f2`
- `gdp_style_eval_cases`: `docs/runs/v78_gdp_style_eval_case_audit_20260630.json` sha256 `210007bd766290f8542ed7d9c1e90bcb1adf8947530ce0529cdf2ff036664066`
- `gdp_style_diversity`: `docs/runs/v223_gdp_style_diversity_audit_20260701.json` sha256 `100fe852c2d851eadeaf0bfd7f84f8c0461c2dd4f40812c5a570f542cb21027d`
- `gdp_style_semantic_coverage`: `docs/runs/v225_gdp_style_semantic_coverage_audit_20260701.json` sha256 `0ff0a82b1f5823d027d8a8f35bfabee20542a50f0d811fc2d3f7c815e3056810`
- `gdp_style_layer_coverage`: `docs/runs/v148_gdp_style_layer_coverage_audit_20260630.json` sha256 `63f8fe32bd03c128ee2392be800c4dadfec1b827bbc008432cbeee689873ec43`
- `domain_balance`: `docs/runs/v226_domain_balance_audit_20260701.json` sha256 `3d317ab674ff8f016119f6ba3a298a521f0af830dcf2c1e020ea30cc083749c2`
- `domain_layer_budget`: `docs/runs/v232_domain_layer_budget_audit_20260701.json` sha256 `37a5f607d5c95d76c9dbf8a7fd6ecf57025836eee77785ebc0b6cc47b5c70cb4`
- `verified_flywheel_assets`: `docs/runs/v233_verified_flywheel_asset_audit_20260701.json` sha256 `4d0cb51f61292d21af8ba3b951c812d7e5e8ed9af8685f15900530f4de8ba007`
- `active_gap_learning`: `docs/runs/v153_active_gap_self_learning_audit_20260630.json` sha256 `08a149ef448ecbea63059dc418ad0a101df7724e5336150d0a617977b416b044`
- `playbook_induction`: `docs/runs/v168_playbook_induction_audit_20260630.json` sha256 `dda0c8c138a4947df12661ccaf6e899a19cdd514eef0f319c8625e32c51597f7`
- `playbook_activation`: `docs/runs/v173_playbook_activation_audit_20260630.json` sha256 `268d6acf38d1f0dc9dc7b18e093ac3ea93ad59ed53b23a021089a3b101f3761e`
- `playbook_persistence`: `docs/runs/v178_playbook_persistence_audit_20260630.json` sha256 `670194652e5c2b840edd04ecd98cbdaadf642b8ab2c9aa55237c6120566c80c1`
- `unified_learning_surface`: `docs/runs/v183_unified_learning_surface_audit_20260630.json` sha256 `ef154b910989a1b2fe184b80871b4025c39fa993b6675957a112da9fca4bf643`
- `active_gap_answer_guard`: `docs/runs/v188_active_gap_answer_guard_audit_20260630.json` sha256 `43ea78e15afdce1c05205d4536295dd64e27db3fba09c90591c0662cf9a197f6`
- `specialist_interview`: `docs/runs/v198_specialist_interview_audit_20260630.json` sha256 `154965b64f2d619219f81fff29cd3597bdc5a28522ffab84f3503564c8e9312b`
- `interview_context_learning`: `docs/runs/v203_interview_context_learning_audit_20260630.json` sha256 `7fcab8d1fbe7268b59bcffa4763049393d41bc800ec5fd0690eee50833eb3693`
- `user_perspective_learning_loop`: `docs/runs/v209_user_perspective_learning_loop_audit_20260701.json` sha256 `dd7b7b9c6beef600629381df297b4afdaa0725edf1324e0c31c2a7dc34b51cbc`
- `selection_integrity`: `docs/runs/v120_selection_integrity_audit_20260630.json` sha256 `685054bf3b190da5947b18b70a62a5b50de666df3958acfa71b6a3ac5270a505`
- `selection_policy`: `docs/runs/v163_selection_policy_audit_20260630.json` sha256 `0223c234a9393e9bf86c18d5a129337ed7eef07ddf558d7fbcf28e67c7c518cf`
- `layer_metric_integrity`: `docs/runs/v126_layer_metric_integrity_audit_20260630.json` sha256 `e45b78b5cffabb78542114161f4671c9bd26f6880544819948dfa01af4b4ef39`
- `layer_contribution_decision`: `docs/runs/v143_layer_contribution_decision_audit_20260630.json` sha256 `aef77e44f4ba5c9530c95962e81d985ec79d66fadf2c80aa8fa2a4baedc6b3d3`
- `rubric_traceability`: `docs/runs/v83_rubric_traceability_audit_20260630.json` sha256 `3111526a907416825289ccfe42bbccf791f10facce39039b2d863b9f26c26d24`
- `rubric_item_anchors`: `docs/runs/v86_rubric_item_anchor_audit_20260630.json` sha256 `69140147ebe3afb5098fa94a9eb1d90192ecd922883131f96fcc95d88da9545f`
- `artifact_rubric_evidence`: `docs/runs/v89_artifact_rubric_evidence_audit_20260630.json` sha256 `1c186c2f0e6e689ce52cebb23243bf34af98c53fc9c3b151802f9865ca25f774`
- `user_layer_decision`: `docs/runs/v92_user_layer_decision_audit_20260630.json` sha256 `6f2b79250d98ab991274c29abbbf181dfca86acbe4dd218d49313a3be77711ea`
- `evaluator_falsification`: `docs/runs/v70_evaluator_falsification_audit_20260630.json` sha256 `c1310b98c3b3e7e1c4246edae508b69982104bbddeb90116b4a705d3b046e63a`
- `evidence_ledger`: `docs/runs/v229_learning_factory_evidence_ledger_current_claim_boundary_20260701.json` sha256 `b764387a6e25adff3708891fb5784856221ac525521cbaeb44836d3ad831f6ef`
- `split_contamination`: `docs/runs/v70_split_contamination_audit_20260630.json` sha256 `8a1bd743c479bd99cf3a8a0b77f284bd729ad57957cb9f19d058616a8ec17fa1`
- `cross_domain_negative_control`: `docs/runs/v70_cross_domain_negative_control_audit_20260630.json` sha256 `7b4124236b32ddcc52321e95b50000213cb94ec2c8e73e1dd6c305b5f3d1da6d`
- `wrong_source_dependency`: `docs/runs/v55_wrong_source_dependency_audit_20260630.json` sha256 `bbc8230f39b3856940a8ae4307d120a5df399bc7dd85e936adf9545f9969cb40`
- `open_ended_source_mutation`: `docs/runs/v57_open_ended_source_mutation_audit_20260630.json` sha256 `f45e43eaaf803bc6436955847ff500f713cc5b7a42ac295986c7ff812abecbb3`
- `wrong_source_generation_probe`: `docs/runs/v59_wrong_source_generation_probe_20260630/wrong_source_generation_probe.json` sha256 `0719ac64042522eef62c39803efb6f12c1139ac67677f0b0970b94cbf6838855`
- `wrong_source_generation_expanded`: `docs/runs/v61_wrong_source_generation_expanded_20260630/wrong_source_generation_probe.json` sha256 `7103a9dc7d7f574c74543688418d0c563a569938a707b3c5b93480236fec1a2e`
- `user_perspective_review_consensus`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/user_perspective_interaction_review_consensus_audit.json` sha256 `8655bb6e58dd71ff838318082c22cfe9d81d46e07bb648727c96796aee776732`

## Forbidden Claims

- The full learning-factory goal is complete.
- The proof has passed real/anonymized user-domain admission.
- The proof has completed blind human/domain-expert review.
- LoRA/weights are globally promoted.
