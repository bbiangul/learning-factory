# External Evidence Collection Kit Audit

- Status: `external_evidence_collection_ready`
- Passed: `True`
- Goal complete: `False`
- Next action: Send the public reviewer bundle to independent human/domain reviewers and replace the real-user template with an authorized anonymized domain pack; then rerun the current external return pipeline and this kit.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `blind_review_public_bundle_key_free_and_checksum_clean` | `True` | `{"checksum_results": {"REVIEWER_INSTRUCTIONS.md": true, "artifact_manifest.json": true, "review_artifacts/item_001/response_A/pdf.pdf": true, "review_artifacts/item_002/response_A/docx.docx": true, "review_artifacts/item_002/response_A/xlsx.xlsx": true, "review_artifacts/item_003/response_A/docx....` | The public bundle can be sent to reviewers; the answer key stays private. |
| `blind_review_templates_actionable` | `True` | `{"blind_readiness_passed": true, "blind_readiness_status": "blind_review_ready", "forbidden_public_keys": [], "instructions_mentions_answer_key_excluded": true, "reviewer_manifest_fields": ["blind_to_answer_key", "conflict_of_interest", "domain_expertise", "independent", "reviewer_id", "reviewer_...` |  |
| `real_user_template_is_intake_ready_scaffold` | `True` | `{"anonymization_attested": false, "eval_consent": false, "files": ["README.md", "heldout_tasks.json", "source/README.md", "training_examples.jsonl", "user_domain_manifest.json"], "has_placeholders": true, "material_status": "real_anonymized", "readme_mentions_audit_command": true, "readme_mention...` | The template must remain a scaffold; it is not admitted evidence until replaced with real/anonymized material. |
| `real_user_pipeline_next_commands_present` | `True` | `{"child_statuses": {"external_validity": {"goal_complete": false, "open_requirements": ["blind_human_or_expert_review", "real_or_anonymized_user_domain_material"], "status": "external_validity_open"}, "pack_intake": {"goal_requirement_satisfied": false, "passed": false, "status": "real_user_pack_...` |  |
| `external_dossier_open_and_consistent` | `True` | `{"expected_open_requirements_present": ["blind_human_or_expert_review", "real_or_anonymized_user_domain_material"], "external_complete": false, "goal_complete": false, "open_requirements": ["blind_human_or_expert_review", "real_or_anonymized_user_domain_material"], "passed": true, "status": "core...` | The evidence kit must not claim final proof before the external gates pass. |
| `completion_audit_core_ready_external_open` | `True` | `{"core_requirements": 12, "core_requirements_satisfied": 12, "core_synthetic_objective_complete": true, "external_admission_complete": false, "external_open_requirements": ["real_or_anonymized_user_domain_material", "blind_human_or_domain_expert_review"], "external_requirements": 2, "external_req...` | The handoff starts from the current completion audit: core synthetic proof is complete, external admission is still open. |

## Kit Inputs

- `reviewer_bundle_dir`: `docs/runs/v81_blind_review_public_bundle_six_domains_previewed_20260630`
- `blind_readiness`: `docs/runs/v81_blind_review_readiness_audit_20260630.json`
- `real_user_template_dir`: `docs/domain_packs/_templates/real_user_pack`
- `real_user_pipeline`: `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_external_pipeline.json`
- `external_proof_dossier`: `docs/runs/v147_external_return_pipeline_layer_contribution_decision_20260630/inbox_run/intake_run/external_proof_dossier.json`
- `completion_audit`: `docs/runs/v147_external_return_pipeline_layer_contribution_decision_20260630/completion/learning_factory_completion_audit.json`

## Forbidden Claims

- This kit is completed external proof.
- The template pack is real/anonymized evidence.
- A reviewer bundle without completed reviewer rows satisfies human review.
