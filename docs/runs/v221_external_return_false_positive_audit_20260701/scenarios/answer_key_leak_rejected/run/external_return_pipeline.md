# External Return Pipeline

- Status: `external_return_pipeline_failed`
- Passed: `False`
- Goal complete: `False`
- External evidence supplied: `True`
- Next action: Collect the missing external review rows and real/anonymized same-pack proof artifacts, then rerun this pipeline.

## Child Statuses

| child | status | passed | goal complete |
|---|---|---:|---:|
| `inbox` | `external_evidence_inbox_failed` | `False` | `False` |
| `intake` | `None` | `None` | `None` |
| `completion` | `core_synthetic_objective_verified_external_open` | `False` | `False` |
| `external_evidence_kit` | `external_evidence_collection_not_ready` | `False` | `False` |

## Checks

| check | passed | evidence | caveat |
|---|---|---|---|
| `inbox_ran` | `False` | `{"inbox_goal_complete": false, "inbox_status": "external_evidence_inbox_failed", "intake_path": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/intake_run/external_evidence_intake.json", "receipt_path": "docs/runs/v221_external_return...` |  |
| `completion_refreshed_from_return_dossier` | `False` | `{"completion_goal_complete": false, "completion_path": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/completion/learning_factory_completion_audit.json", "completion_status": "core_synthetic_objective_verified_external_open", "dossier_path": "...` |  |
| `kit_refreshed_or_not_needed` | `False` | `{"goal_complete": false, "kit_goal_complete": false, "kit_path": "docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/external_evidence_kit/external_evidence_collection_kit_audit.json", "kit_status": "external_evidence_collection_not_ready"}` |  |
| `goal_completion_follows_completion_audit` | `True` | `{"completion_external_admission_complete": false, "completion_goal_complete": false, "pipeline_goal_complete": false}` |  |

## Artifacts

- `pipeline`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/external_return_pipeline.json`
- `pipeline_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/external_return_pipeline.md`
- `inbox`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/external_evidence_inbox_audit.json`
- `receipt`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/external_evidence_receipt.json`
- `receipt_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/external_evidence_receipt.md`
- `intake`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/intake_run/external_evidence_intake.json`
- `return_dossier`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/inbox_run/intake_run/external_proof_dossier.json`
- `completion`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/completion/learning_factory_completion_audit.json`
- `completion_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/completion/learning_factory_completion_audit.md`
- `external_evidence_kit`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/external_evidence_kit/external_evidence_collection_kit_audit.json`
- `external_evidence_field_guide`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/answer_key_leak_rejected/run/external_evidence_kit/FIELD_GUIDE.md`
