# Learning Factory External Validity Status Audit

- Status: `external_validity_open`
- Goal complete: `False`
- Requirements satisfied: `1/4`
- Completion rule: V36 synthetic core proof must remain satisfied; V38 blind-review consensus must pass; V39 real/anonymized user pack intake must pass; V42 same-pack real-user proof admission must pass; and, when claimed, the user-perspective interaction review must pass.
- Current safe claim: Synthetic system-level learning and layer attribution are verified; external-validity gates are executable but not yet satisfied.

## Requirements

| requirement | status | evidence | caveat |
|---|---|---|---|
| `synthetic_core_system_proof` | `satisfied` | `{"source_goal_complete": false, "source_open_requirements": ["real_or_anonymized_user_domain_material", "blind_human_or_expert_review"], "source_requirement_count": 12, "source_satisfied_count": 10, "source_status": "system_proof_verified_external_validity_...` | This core proof remains synthetic/local unless the real-user proof path also passes. |
| `blind_human_or_expert_review` | `open` | `{"consensus_passed": false, "consensus_status": "waiting_for_reviews", "criteria": {"max_reviewer_decisive_side_fraction": 0.85, "min_decisive_fraction": 0.5, "min_factory_decisive_win_rate": 0.6, "min_reviewers": 2, "require_human_expert_attestation": true...` | Readiness bundles or blank templates do not satisfy completed human/expert review. |
| `real_or_anonymized_user_domain_material` | `open` | `{"pack_intake_goal_requirement_satisfied": false, "pack_intake_status": "real_user_pack_not_ready", "pack_summary": {"gdp_style_ready_heldout_tasks": 0, "heldout_tasks": 1, "material_status": "real_anonymized", "source_files": 1, "source_origin": "user_supp...` | Synthetic packs and templates cannot satisfy the real-user external-validity requirement. |
| `user_perspective_interaction_review` | `open` | `{"consensus_passed": false, "consensus_status": "waiting_for_reviews", "criteria": {"max_reviewer_decisive_side_fraction": 0.85, "min_decisive_fraction": 0.5, "min_factory_decisive_win_rate": 0.6, "min_reviewers": 2, "require_human_expert_attestation": true...` | The nontechnical plan/ask/learn/reuse behavior must be reviewed separately from artifact quality. |

## Remaining Open Requirements

- `blind_human_or_expert_review`
- `real_or_anonymized_user_domain_material`
- `user_perspective_interaction_review`

## Forbidden Claims

- The proof is complete.
- The current proof uses real/anonymized user material.
- The current proof is blind human/expert-reviewed.
- A passing real-user intake template is the same thing as a passing same-pack real-user proof admission.
