# External Evidence Intake

- Status: `waiting_for_external_evidence`
- Passed: `True`
- Goal complete: `False`
- External evidence supplied: `False`
- Next action: Collect missing or corrected external review rows, user-loop interaction review rows, and real/anonymized same-pack proof artifacts, then rerun this intake.

## Child Statuses

| child | status | goal/completion |
|---|---|---|
| `blind_review_consensus` | `waiting_for_reviews` | `False` |
| `user_perspective_interaction_review` | `waiting_for_reviews` | `False` |
| `review_track_independence` | `None` | `None` |
| `real_user_pipeline` | `real_user_pipeline_not_ready` | `False` |
| `external_validity` | `external_validity_open` | `False` |
| `dossier` | `core_proof_ready_external_admission_open` | `False` |

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `blind_review_evidence_accounted` | `True` | `{"blind_consensus": "docs/runs/v114_blind_review_consensus_hardened_20260630.json", "blind_goal_requirement_satisfied": false, "blind_score": null, "blind_status": "waiting_for_reviews", "review_results_supplied": [], "review_rows_received": 0, "reviewer_manifest": null}` |  |
| `user_perspective_interaction_review_accounted` | `True` | `{"interaction_answer_key": "docs/runs/v214_user_perspective_review_packet_20260701/answer_key.json", "interaction_consensus": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/user_perspective_interaction_review_consensus_audit.json...` | The user-loop behavior review is separate from the older artifact-quality blind review. |
| `external_review_tracks_use_distinct_reviewers` | `True` | `{"interaction_reviewers": [], "overlap_reviewer_ids": [], "passed": true, "required": false, "standard_reviewers": []}` | When both review gates are supplied, the supplemental user-loop review must use distinct reviewer IDs from the standard review. |
| `real_user_evidence_accounted` | `True` | `{"matrix": null, "pack_intake": "docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_pack_intake_audit.json", "pipeline": "docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_external_pipeline.json", "pipeline_status": "real_user_pipeline_not_...` |  |
| `external_validity_recomputed` | `True` | `{"external_goal_complete": false, "external_status": "external_validity_open", "open_requirements": ["blind_human_or_expert_review", "real_or_anonymized_user_domain_material", "user_perspective_interaction_review"], "path": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/n...` |  |
| `dossier_recomputed_without_overclaim` | `True` | `{"computed_goal_complete": false, "dossier_goal_complete": false, "dossier_passed": true, "dossier_status": "core_proof_ready_external_admission_open", "path": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/external_proof_dossier...` |  |
| `completion_requires_both_external_gates` | `True` | `{"blind_goal_requirement_satisfied": false, "goal_complete": false, "interaction_goal_requirement_satisfied": false, "pack_goal_requirement_satisfied": false, "proof_goal_requirement_satisfied": false}` |  |

## Artifacts

- `blind_score`: `None`
- `blind_score_markdown`: `None`
- `blind_consensus`: `docs/runs/v114_blind_review_consensus_hardened_20260630.json`
- `blind_consensus_markdown`: `docs/runs/v114_blind_review_consensus_hardened_20260630.md`
- `interaction_review_score`: `None`
- `interaction_review_score_markdown`: `None`
- `interaction_review_consensus`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/user_perspective_interaction_review_consensus_audit.json`
- `interaction_review_consensus_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/user_perspective_interaction_review_consensus_audit.md`
- `real_user_pipeline`: `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_external_pipeline.json`
- `external_validity_status`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/external_validity_status_audit.json`
- `external_validity_status_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/external_validity_status_audit.md`
- `goal_status_after_external_intake`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/goal_status_after_external_intake.json`
- `external_proof_dossier`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/external_proof_dossier.json`
- `external_proof_dossier_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/external_proof_dossier.md`
- `intake`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/external_evidence_intake.json`
- `intake_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/no_evidence_waits/run/inbox_run/intake_run/external_evidence_intake.md`

## Forbidden Claims

- External proof is complete.
- Blank reviewer templates satisfy human review.
- Artifact-quality blind review alone externally validates the user-perspective learning loop.
- The same reviewer IDs can satisfy both external review gates.
- A real-user pack is admitted without same-pack proof artifacts.
