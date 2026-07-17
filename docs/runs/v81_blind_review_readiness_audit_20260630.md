# Blind Review Readiness Audit

- Status: `blind_review_ready`
- Passed: `True`
- Packet: `docs/runs/v81_blind_review_packet_six_domains_previewed_20260630`
- Reviewer action: Collect completed review_results_template.jsonl from external human/expert reviewers.
- Caveat: Readiness does not equal completed human/expert review.

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `required_files_present` | `True` | `{"answer_key.json": true, "review_items.jsonl": true, "review_packet.md": true, "review_results_template.jsonl": true}` |  |
| `coverage_ready` | `True` | `{"domains": ["analytics_sql_v1", "architect_studio_v1", "field_ops_v5_adversarial_scanned_pdf_sources", "finance_recon_v1", "founder_comms_v2_augmented_style", "member_benefits_v4_noisy_manual"], "items": 24, "min_domains": 6, "min_items": 24, "missing_requ...` |  |
| `item_template_key_alignment` | `True` | `{"answer_key": 24, "duplicate_item_ids": [], "items": 24, "template": 24}` |  |
| `template_blank_and_scoreable` | `True` | `{"template_rows": 24}` |  |
| `public_packet_hides_answer_key_fields` | `True` | `{"leaked_markers": [], "public_item_keys": ["artifacts_a", "artifacts_b", "domain", "item_id", "prompt", "response_a", "response_b", "review_questions", "rubric", "task_id", "title"]}` |  |
| `artifact_refs_exist_and_hide_answer_key_fields` | `True` | `{"digest_mismatches": [], "escaped": [], "items_with_artifacts": 24, "leaked_markers": [], "missing": [], "missing_previews": [], "passed": true, "refs": 35, "require_artifact_previews": true, "require_artifacts": true, "total_items": 24, "unreadable_previe...` | This checks artifact file references, neutral paths, and optional readable previews, not the semantic quality of artifact contents. |
| `response_order_has_both_positions` | `True` | `{"A": 10, "B": 14}` |  |
| `public_bundle_excludes_answer_key` | `True` | `{"public_dir": "docs/runs/v81_blind_review_public_bundle_six_domains_previewed_20260630", "public_files": ["REVIEWER_INSTRUCTIONS.md", "artifact_manifest.json", "review_artifacts/item_001/response_A/pdf.pdf", "review_artifacts/item_002/response_A/docx.docx"...` |  |

## Public Reviewer Bundle

- Source packet: `docs/runs/v81_blind_review_packet_six_domains_previewed_20260630`
- `REVIEWER_INSTRUCTIONS.md`
- `artifact_manifest.json`
- `review_artifacts/item_001/response_A/pdf.pdf`
- `review_artifacts/item_002/response_A/docx.docx`
- `review_artifacts/item_002/response_A/xlsx.xlsx`
- `review_artifacts/item_003/response_A/docx.docx`
- `review_artifacts/item_004/response_B/pdf.pdf`
- `review_artifacts/item_005/response_B/docx.docx`
- `review_artifacts/item_006/response_B/docx.docx`
- `review_artifacts/item_006/response_B/xlsx.xlsx`
- `review_artifacts/item_007/response_B/pdf.pdf`
- `review_artifacts/item_008/response_B/docx.docx`
- `review_artifacts/item_008/response_B/xlsx.xlsx`
- `review_artifacts/item_009/response_B/docx.docx`
- `review_artifacts/item_009/response_B/xlsx.xlsx`
- `review_artifacts/item_010/response_B/pdf.pdf`
- `review_artifacts/item_011/response_A/docx.docx`
- `review_artifacts/item_011/response_A/xlsx.xlsx`
- `review_artifacts/item_012/response_A/pdf.pdf`
- `review_artifacts/item_013/response_B/docx.docx`
- `review_artifacts/item_013/response_B/xlsx.xlsx`
- `review_artifacts/item_014/response_B/pdf.pdf`
- `review_artifacts/item_015/response_B/docx.docx`
- `review_artifacts/item_015/response_B/xlsx.xlsx`
- `review_artifacts/item_016/response_A/pdf.pdf`
- `review_artifacts/item_017/response_A/docx.docx`
- `review_artifacts/item_018/response_B/pdf.pdf`
- `review_artifacts/item_019/response_A/docx.docx`
- `review_artifacts/item_020/response_A/docx.docx`
- `review_artifacts/item_021/response_B/docx.docx`
- `review_artifacts/item_021/response_B/xlsx.xlsx`
- `review_artifacts/item_022/response_B/docx.docx`
- `review_artifacts/item_022/response_B/xlsx.xlsx`
- `review_artifacts/item_023/response_B/docx.docx`
- `review_artifacts/item_023/response_B/xlsx.xlsx`
- `review_artifacts/item_024/response_A/docx.docx`
- `review_artifacts/item_024/response_A/xlsx.xlsx`
- `review_items.jsonl`
- `review_packet.md`
- `review_results_template.jsonl`
- `reviewer_manifest_template.json`

Private files excluded:
- `answer_key.json`

## Score Command

```bash
PYTHONPATH=src .venv/bin/python scripts/domain_learning_blind_review_score.py --answer-key docs/runs/v81_blind_review_packet_six_domains_previewed_20260630/answer_key.json --review-results <filled_review_results.jsonl> --out-json <review_score.json> --out-md <review_score.md>
```

## Consensus Command

```bash
PYTHONPATH=src .venv/bin/python scripts/domain_learning_blind_review_consensus_audit.py --answer-key docs/runs/v81_blind_review_packet_six_domains_previewed_20260630/answer_key.json --review-results <filled_review_results.jsonl> --reviewer-manifest <filled_reviewer_manifest.json> --out <review_consensus.json>
```
