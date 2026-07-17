# Blind Review Readiness Audit

- Status: `blind_review_ready`
- Passed: `True`
- Packet: `docs/runs/v214_user_perspective_review_packet_20260701`
- Reviewer action: Collect completed review_results_template.jsonl from external human/expert reviewers.
- Caveat: Readiness does not equal completed human/expert review.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `required_files_present` | `True` | `{"answer_key.json": true, "review_items.jsonl": true, "review_packet.md": true, "review_results_template.jsonl": true}` |  |
| `coverage_ready` | `True` | `{"domains": ["analytics_sql_v1", "architect_studio_v1", "computer_recommendation_learned", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1", "founder_comms_v2_augmented_style", "member_benefits_v4_noisy_manual"], "items": 7, "min_domains":...` |  |
| `item_template_key_alignment` | `True` | `{"answer_key": 7, "duplicate_item_ids": [], "items": 7, "template": 7}` |  |
| `template_blank_and_scoreable` | `True` | `{"template_rows": 7}` |  |
| `public_packet_hides_answer_key_fields` | `True` | `{"leaked_markers": [], "public_item_keys": ["domain", "item_id", "prompt", "response_a", "response_b", "review_questions", "rubric", "task_id", "title"]}` |  |
| `response_order_has_both_positions` | `True` | `{"A": 4, "B": 3}` |  |
| `public_bundle_excludes_answer_key` | `True` | `{"public_dir": "docs/runs/v215_user_perspective_review_public_bundle_20260701", "public_files": ["REVIEWER_INSTRUCTIONS.md", "review_items.jsonl", "review_packet.md", "review_results_template.jsonl", "reviewer_manifest_template.json"]}` |  |

## Public Reviewer Bundle

- Source packet: `docs/runs/v214_user_perspective_review_packet_20260701`
- `REVIEWER_INSTRUCTIONS.md`
- `review_items.jsonl`
- `review_packet.md`
- `review_results_template.jsonl`
- `reviewer_manifest_template.json`

Private files excluded:
- `answer_key.json`

## Score Command

```bash
PYTHONPATH=src .venv/bin/python scripts/domain_learning_blind_review_score.py --answer-key docs/runs/v214_user_perspective_review_packet_20260701/answer_key.json --review-results <filled_review_results.jsonl> --out-json <review_score.json> --out-md <review_score.md>
```

## Consensus Command

```bash
PYTHONPATH=src .venv/bin/python scripts/domain_learning_blind_review_consensus_audit.py --answer-key docs/runs/v214_user_perspective_review_packet_20260701/answer_key.json --review-results <filled_review_results.jsonl> --reviewer-manifest <filled_reviewer_manifest.json> --out <review_consensus.json>
```
