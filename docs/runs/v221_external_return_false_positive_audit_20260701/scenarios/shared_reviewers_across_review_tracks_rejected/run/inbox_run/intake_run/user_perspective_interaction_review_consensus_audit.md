# Blind Review Consensus Audit

- Status: `blind_review_consensus_failed`
- Passed: `False`
- Goal requirement satisfied: `False`
- Reviewers: 2
- Reviewer manifest entries: 2
- Review rows received: 14
- Expected items: 7
- Expected domains: analytics_sql_v1, architect_studio_v1, computer_recommendation_learned, field_ops_v5_adversarial_scanned_pdf_sources, finance_recon_v1, founder_comms_v2_augmented_style, member_benefits_v4_noisy_manual
- Next action: Collect supplemental user-loop review rows and a manifest from reviewers whose reviewer IDs do not appear in the standard blind-review return.

## Outcome Summary

- Factory decisive win rate: `1.0`
- Factory all-row win rate: `1.0`
- Mean confidence: `4.0`

Counts:
- `factory`: 14
- `base`: 0
- `tie`: 0
- `neither`: 0
- `missing`: 0

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `minimum_reviewer_count` | `True` | `{"minimum": 2, "reviewers": ["standard_reviewer_a", "standard_reviewer_b"]}` |  |
| `all_reviewers_cover_all_items` | `True` | `{"expected_items": 7, "missing_by_reviewer": {}}` |  |
| `reviewer_attestations_present` | `True` | `{"duplicate_manifest_reviewer_ids": [], "manifest_reviewers": ["standard_reviewer_a", "standard_reviewer_b"], "missing_reviewer_attestations": []}` |  |
| `reviewers_are_human_or_domain_experts` | `True` | `{"accepted_reviewer_types": ["domain_expert", "expert", "human_expert"], "human_requires_domain_expertise": true, "nonhuman_or_unqualified_reviewers": []}` |  |
| `reviewers_are_independent_and_blind` | `True` | `{"nonindependent_or_unblind_reviewers": [], "required": {"blind_to_answer_key": true, "conflict_of_interest": ["", "n/a", "na", "no", "none"], "independent": true}}` |  |
| `reviewer_attestations_are_not_placeholders` | `True` | `{"placeholder_reviewer_attestations": []}` |  |
| `no_extra_item_ids` | `True` | `{"extra_item_ids": []}` |  |
| `no_duplicate_reviewer_item_rows` | `True` | `{"duplicate_pairs": []}` |  |
| `choices_are_complete_and_scoreable` | `True` | `{"choice_issues": []}` |  |
| `confidence_is_numeric_1_to_5` | `True` | `{"confidence_issues": []}` |  |
| `review_notes_are_substantive` | `True` | `{"minimum_note_chars": 30, "review_note_issues": []}` | Prevents bare choice rows from satisfying blind review without visible reviewer rationale. |
| `review_notes_not_reused_verbatim` | `True` | `{"maximum_reused_note_fraction": 0.85, "reused_note_issues": []}` | Prevents a single boilerplate rationale from being copied across an entire review. |
| `reviewers_not_extremely_side_biased` | `True` | `{"maximum_decisive_side_fraction": 0.85, "side_bias_issues": []}` | Prevents a low-effort always-A or always-B review from satisfying blind review even when the answer key is imbalanced. |
| `factory_decisive_win_rate_gate` | `True` | `{"decisive_rows": 14, "factory_decisive_win_rate": 1.0, "minimum": 0.6}` | Outcome gate only becomes meaningful after enough completed review rows exist. |
| `minimum_decisive_fraction` | `True` | `{"decisive_fraction": 1.0, "decisive_rows": 14, "expected_review_rows": 14, "minimum": 0.5}` |  |
| `no_domain_base_advantage` | `True` | `{"domain_base_advantages": {}}` | Prevents a global pass from hiding a domain-specific human preference for the base response. |
| `no_item_base_advantage` | `True` | `{"item_base_advantages": {}}` | Prevents a global or domain-level pass from hiding a held-out item where reviewers prefer the base response. |
| `supplemental_reviewers_are_distinct_from_standard_reviewers` | `False` | `{"interaction_reviewers": ["standard_reviewer_a", "standard_reviewer_b"], "overlap_reviewer_ids": ["standard_reviewer_a", "standard_reviewer_b"], "passed": false, "required": true, "standard_reviewers": ["standard_reviewer_a", "standard_reviewer_b"]}` | The supplemental user-loop review is an independent external gate and cannot reuse the same reviewer IDs as the standard artifact-quality review. |

## By Domain

- `analytics_sql_v1`: {'factory': 2}
- `architect_studio_v1`: {'factory': 2}
- `computer_recommendation_learned`: {'factory': 2}
- `field_ops_v5_adversarial_scanned_pdf_sources`: {'factory': 2}
- `finance_recon_v1`: {'factory': 2}
- `founder_comms_v2_augmented_style`: {'factory': 2}
- `member_benefits_v4_noisy_manual`: {'factory': 2}
