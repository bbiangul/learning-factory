# External Return False-Positive Audit

- Status: `external_return_false_positive_audit_passed`
- Passed: `True`
- Goal complete: `False`
- Fixture only: `True`
- Next action: Use V220 with real returned reviewer rows and real/anonymized same-pack proof artifacts. Do not count this fixture audit as external evidence.

## Scenarios

| scenario | status | goal complete | open requirements |
|---|---|---:|---|
| `no_evidence_waits` | `external_return_pipeline_waiting` | `False` | `blind_human_or_expert_review, real_or_anonymized_user_domain_material, user_perspective_interaction_review` |
| `standard_review_only_rejected` | `external_return_pipeline_received_not_admitted` | `False` | `real_or_anonymized_user_domain_material, user_perspective_interaction_review` |
| `interaction_review_only_rejected` | `external_return_pipeline_received_not_admitted` | `False` | `blind_human_or_expert_review, real_or_anonymized_user_domain_material` |
| `real_user_only_rejected` | `external_return_pipeline_received_not_admitted` | `False` | `blind_human_or_expert_review, user_perspective_interaction_review` |
| `standard_plus_real_without_interaction_rejected` | `external_return_pipeline_received_not_admitted` | `False` | `user_perspective_interaction_review` |
| `standard_plus_interaction_without_real_user_rejected` | `external_return_pipeline_received_not_admitted` | `False` | `real_or_anonymized_user_domain_material` |
| `all_three_fixture_admits_mechanically` | `external_return_pipeline_goal_complete` | `True` | `` |
| `swapped_review_bundles_rejected` | `external_return_pipeline_received_not_admitted` | `False` | `blind_human_or_expert_review, user_perspective_interaction_review` |
| `answer_key_leak_rejected` | `external_return_pipeline_failed` | `False` | `real_or_anonymized_user_domain_material, blind_human_or_domain_expert_review, user_perspective_interaction_review` |
| `shared_reviewers_across_review_tracks_rejected` | `external_return_pipeline_failed` | `False` | `user_perspective_interaction_review` |
| `bare_review_notes_rejected` | `external_return_pipeline_received_not_admitted` | `False` | `blind_human_or_expert_review, user_perspective_interaction_review` |
| `item_base_advantage_rejected` | `external_return_pipeline_received_not_admitted` | `False` | `blind_human_or_expert_review, user_perspective_interaction_review` |

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `partial_returns_do_not_complete_goal` | `True` | `{"partial_issues": [], "partial_scenarios": ["no_evidence_waits", "standard_review_only_rejected", "interaction_review_only_rejected", "real_user_only_rejected", "standard_plus_real_without_interaction_rejected", "standard_plus_interaction_without_real_user...` | No subset of the three external gates may close the learning-factory goal. |
| `standard_review_plus_real_user_still_requires_interaction_review` | `True` | `{"artifacts": {"completion": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/completion/learning_factory_completion_audit.json", "external_validity_status": "docs/runs/v221_external...` |  |
| `standard_and_interaction_reviews_still_require_real_user_proof` | `True` | `{"artifacts": {"completion": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_interaction_without_real_user_rejected/run/completion/learning_factory_completion_audit.json", "external_validity_status": "docs/runs/v221_ext...` |  |
| `all_three_fixture_is_positive_control_only` | `True` | `{"artifacts": {"completion": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/all_three_fixture_admits_mechanically/run/completion/learning_factory_completion_audit.json", "external_validity_status": "docs/runs/v221_external_return_fa...` | This uses generated fixture evidence to prove gate mechanics only; it is not real external evidence for the project goal. |
| `swapped_review_bundles_do_not_admit` | `True` | `{"artifacts": {"completion": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/swapped_review_bundles_rejected/run/completion/learning_factory_completion_audit.json", "external_validity_status": "docs/runs/v221_external_return_false_po...` | Rows from one reviewer bundle must not be accepted under the other bundle's answer key. |
| `answer_key_leak_blocks_intake` | `True` | `{"artifacts": {"completion": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/completion/learning_factory_completion_audit.json", "external_validity_status": null, "intake": null, "pipeline": "docs/runs/v2...` | Returned inboxes must fail closed if a private answer key is present. |
| `shared_reviewers_across_review_tracks_do_not_admit` | `True` | `{"artifacts": {"completion": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/shared_reviewers_across_review_tracks_rejected/run/completion/learning_factory_completion_audit.json", "external_validity_status": "docs/runs/v221_external_...` | The standard review gate and supplemental user-loop review gate must be independently reviewed. |
| `bare_review_notes_do_not_admit` | `True` | `{"artifacts": {"completion": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/bare_review_notes_rejected/run/completion/learning_factory_completion_audit.json", "external_validity_status": "docs/runs/v221_external_return_false_positiv...` | Reviewer choices must include substantive per-item rationale notes before either review gate can be admitted. |
| `item_base_advantage_does_not_admit` | `True` | `{"artifacts": {"completion": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/item_base_advantage_rejected/run/completion/learning_factory_completion_audit.json", "external_validity_status": "docs/runs/v221_external_return_false_posit...` | A global review win must not hide any held-out item where reviewers prefer the base response. |
| `fixture_inboxes_keep_answer_keys_private` | `True` | `{"intentional_leak_scenario": "answer_key_leak_rejected", "unexpected_leaked_answer_keys": []}` |  |
| `scenario_completion_uses_bootstrap_false_positive_artifact` | `True` | `{"bootstrap_notice": "Scenario-level completion audits use this bootstrap to avoid recursive dependence on the V221 output being generated.", "completion_bootstrap": "docs/runs/v221_external_return_false_positive_audit_20260701/completion_bootstrap_external...` | The final V221 audit remains fixture-only and must not be counted as real external evidence. |

## Forbidden Claims

- The V221 positive-control fixture is real external evidence.
- Any two of the three V220 external gates are enough to close the goal.
- Standard artifact review externally validates the user-loop interaction behavior.
- Reviewer rows from one bundle can be reused under another bundle's answer key.
- The same reviewer IDs can satisfy both external review gates.
- Bare review choices without substantive rationale notes can satisfy external review.
- A global external-review win can hide item-level human preference for the base response.
- Returned inboxes may include private answer keys.
- The V221 scenario completion bootstrap is real external evidence.
