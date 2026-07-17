# Blind Review Consensus Audit

- Status: `waiting_for_reviews`
- Passed: `False`
- Goal requirement satisfied: `False`
- Reviewers: 0
- Reviewer manifest entries: 1
- Review rows received: 0
- Expected items: 24
- Expected domains: analytics_sql_v1, architect_studio_v1, field_ops_v5_adversarial_scanned_pdf_sources, finance_recon_v1, founder_comms_v2_augmented_style, member_benefits_v4_noisy_manual
- Next action: Collect completed review_results_template.jsonl rows from at least 2 independent human/expert reviewers.

## Outcome Summary

- Factory decisive win rate: `None`
- Factory all-row win rate: `None`
- Mean confidence: `None`

Counts:
- `factory`: 0
- `base`: 0
- `tie`: 0
- `neither`: 0
- `missing`: 0

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `minimum_reviewer_count` | `False` | `{"minimum": 2, "reviewers": []}` |  |
| `all_reviewers_cover_all_items` | `False` | `{"expected_items": 24, "missing_by_reviewer": {}}` |  |
| `reviewer_attestations_present` | `True` | `{"duplicate_manifest_reviewer_ids": [], "manifest_reviewers": ["replace_with_same_id_used_in_review_results"], "missing_reviewer_attestations": []}` |  |
| `reviewers_are_human_or_domain_experts` | `True` | `{"accepted_reviewer_types": ["domain_expert", "expert", "human_expert"], "human_requires_domain_expertise": true, "nonhuman_or_unqualified_reviewers": []}` |  |
| `reviewers_are_independent_and_blind` | `True` | `{"nonindependent_or_unblind_reviewers": [], "required": {"blind_to_answer_key": true, "conflict_of_interest": ["", "n/a", "na", "no", "none"], "independent": true}}` |  |
| `reviewer_attestations_are_not_placeholders` | `True` | `{"placeholder_reviewer_attestations": []}` |  |
| `no_extra_item_ids` | `True` | `{"extra_item_ids": []}` |  |
| `no_duplicate_reviewer_item_rows` | `True` | `{"duplicate_pairs": []}` |  |
| `choices_are_complete_and_scoreable` | `False` | `{"choice_issues": []}` |  |
| `confidence_is_numeric_1_to_5` | `False` | `{"confidence_issues": []}` |  |
| `reviewers_not_extremely_side_biased` | `True` | `{"maximum_decisive_side_fraction": 0.85, "side_bias_issues": []}` | Prevents a low-effort always-A or always-B review from satisfying blind review even when the answer key is imbalanced. |
| `factory_decisive_win_rate_gate` | `False` | `{"decisive_rows": 0, "factory_decisive_win_rate": null, "minimum": 0.6}` | Outcome gate only becomes meaningful after enough completed review rows exist. |
| `minimum_decisive_fraction` | `False` | `{"decisive_fraction": 0.0, "decisive_rows": 0, "expected_review_rows": 48, "minimum": 0.5}` |  |
| `no_domain_base_advantage` | `True` | `{"domain_base_advantages": {}}` | Prevents a global pass from hiding a domain-specific human preference for the base response. |

## By Domain
