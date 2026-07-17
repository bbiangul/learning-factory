# External Evidence Inbox Audit

- Status: `external_evidence_inbox_failed`
- Passed: `False`
- Goal complete: `False`
- Next action: Drop completed reviewer rows, user-loop interaction rows, reviewer manifest, real-user pack, and proof artifacts into the inbox, then rerun this audit.

## Discovery

- `review_results`: `['docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/review_results/reviewer_results.jsonl']`
- `reviewer_manifest`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/reviewer_manifest.json`
- `interaction_review_results`: `['docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/interaction_review_results/interaction_reviewer_results.jsonl']`
- `interaction_reviewer_manifest`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/interaction_reviewer_manifest.json`
- `real_user_pack`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/real_user_pack`
- `real_user_matrix`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/proof_artifacts/domain_proof_matrix.json`
- `real_user_proof_audit`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/proof_artifacts/domain_proof_audit.json`
- `issues`: `[{'kind': 'forbidden_answer_key_in_inbox', 'paths': ['docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/answer_key.json']}]`
- `evidence_supplied`: `True`

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `inbox_structure_present` | `True` | `{"inbox_dir": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox", "interaction_review_results_dir": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/interaction_review_results", "proof_artif...` |  |
| `evidence_discovery_unambiguous` | `False` | `{"evidence_supplied": true, "interaction_review_results": ["docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/interaction_review_results/interaction_reviewer_results.jsonl"], "interaction_reviewer_manifest": "docs/runs/v221_external_return_false...` | Returned evidence must not be ambiguous or include the private answer key. |
| `returned_evidence_receipt_written` | `True` | `{"discovery_ok": false, "ready_for_intake": false, "real_user_evidence_state": "same_pack_proof_candidate", "receipt_markdown": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/external_evidence_receipt.md", "receipt_path": "docs/runs/...` |  |
| `v50_intake_ran_when_discovery_clean` | `True` | `{"discovery_ok": false, "intake_passed": null, "intake_status": null}` |  |

## Artifacts

- `inbox_readme`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/inbox/README.md`
- `receipt`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/external_evidence_receipt.json`
- `receipt_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/external_evidence_receipt.md`
- `intake`: `None`
- `intake_markdown`: `None`
- `audit`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/external_evidence_inbox_audit.json`
- `audit_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/external_evidence_inbox_audit.md`

## Forbidden Claims

- The inbox itself is external proof.
- Ambiguous returned files can be admitted.
- A private answer key can be placed in the reviewer return inbox.
