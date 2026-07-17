# External Evidence Intake

- Status: `external_evidence_intake_failed`
- Passed: `False`
- Goal complete: `False`
- External evidence supplied: `True`
- Next action: Collect missing or corrected external review rows, user-loop interaction review rows, and real/anonymized same-pack proof artifacts, then rerun this intake.

## Child Statuses

| child | status | goal/completion |
|---|---|---|
| `blind_review_consensus` | `blind_review_consensus_passed` | `True` |
| `user_perspective_interaction_review` | `blind_review_consensus_failed` | `False` |
| `review_track_independence` | `None` | `None` |
| `real_user_pipeline` | `real_user_external_validity_complete` | `True` |
| `external_validity` | `external_validity_open` | `False` |
| `dossier` | `core_proof_ready_external_admission_open` | `False` |

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `blind_review_evidence_accounted` | `True` | `{"blind_consensus": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/blind_review_consensus_audit.json", "blind_goal_requirement_satisfied": true, "blind_score": "docs/runs/v221_external_return_false_po...` |  |
| `user_perspective_interaction_review_accounted` | `True` | `{"interaction_answer_key": "docs/runs/v214_user_perspective_review_packet_20260701/answer_key.json", "interaction_consensus": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/user_perspective_interactio...` | The user-loop behavior review is separate from the older artifact-quality blind review. |
| `external_review_tracks_use_distinct_reviewers` | `False` | `{"interaction_reviewers": ["standard_reviewer_a", "standard_reviewer_b"], "overlap_reviewer_ids": ["standard_reviewer_a", "standard_reviewer_b"], "passed": false, "required": true, "standard_reviewers": ["standard_reviewer_a", "standard_reviewer_b"]}` | When both review gates are supplied, the supplemental user-loop review must use distinct reviewer IDs from the standard review. |
| `real_user_evidence_accounted` | `True` | `{"matrix": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/inbox/proof_artifacts/domain_proof_matrix.json", "pack_intake": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_...` |  |
| `external_validity_recomputed` | `True` | `{"external_goal_complete": false, "external_status": "external_validity_open", "open_requirements": ["user_perspective_interaction_review"], "path": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/exte...` |  |
| `dossier_recomputed_without_overclaim` | `True` | `{"computed_goal_complete": false, "dossier_goal_complete": false, "dossier_passed": true, "dossier_status": "core_proof_ready_external_admission_open", "path": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/inta...` |  |
| `completion_requires_both_external_gates` | `True` | `{"blind_goal_requirement_satisfied": true, "goal_complete": false, "interaction_goal_requirement_satisfied": false, "pack_goal_requirement_satisfied": true, "proof_goal_requirement_satisfied": true}` |  |

## Artifacts

- `blind_score`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/blind_review_score.json`
- `blind_score_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/blind_review_score.md`
- `blind_consensus`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/blind_review_consensus_audit.json`
- `blind_consensus_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/blind_review_consensus_audit.md`
- `interaction_review_score`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/user_perspective_interaction_review_score.json`
- `interaction_review_score_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/user_perspective_interaction_review_score.md`
- `interaction_review_consensus`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/user_perspective_interaction_review_consensus_audit.json`
- `interaction_review_consensus_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/user_perspective_interaction_review_consensus_audit.md`
- `real_user_pipeline`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/real_user_external_pipeline/real_user_external_pipeline.json`
- `external_validity_status`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/external_validity_status_audit.json`
- `external_validity_status_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/external_validity_status_audit.md`
- `goal_status_after_external_intake`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/goal_status_after_external_intake.json`
- `external_proof_dossier`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/external_proof_dossier.json`
- `external_proof_dossier_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/external_proof_dossier.md`
- `intake`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/external_evidence_intake.json`
- `intake_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/inbox_run/intake_run/external_evidence_intake.md`

## Forbidden Claims

- External proof is complete.
- Blank reviewer templates satisfy human review.
- Artifact-quality blind review alone externally validates the user-perspective learning loop.
- The same reviewer IDs can satisfy both external review gates.
- A real-user pack is admitted without same-pack proof artifacts.
