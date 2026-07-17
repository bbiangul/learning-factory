# Real User External Proof Pipeline

- Status: `real_user_external_validity_complete`
- Passed: `True`
- Goal complete: `True`
- Pack: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/inbox/real_user_pack`
- Model: `google/gemma-4-E4B-it`
- Next action: The real-user same-pack proof and external-validity overlay passed.

## Child Gates

| gate | status | passed | goal requirement |
|---|---|---:|---:|
| `pack_intake` | `real_user_pack_ready` | `True` | `True` |
| `proof_admission` | `real_user_proof_admitted` | `True` | `True` |
| `external_validity` | `goal_complete` | `True` | `True` |

## Artifacts

- `pack_intake`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/real_user_pack_intake_audit.json`
- `pack_intake_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/real_user_pack_intake_audit.md`
- `proof_admission`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/real_user_proof_admission_audit.json`
- `proof_admission_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/real_user_proof_admission_audit.md`
- `external_validity_status`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/external_validity_status_audit.json`
- `external_validity_status_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/external_validity_status_audit.md`
- `pipeline`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/real_user_external_pipeline.json`
- `pipeline_markdown`: `docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/real_user_external_pipeline.md`

## Next Commands

```bash
# make_manifest
PYTHONPATH=src .venv/bin/python scripts/domain_learning_trial.py --pack docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/inbox/real_user_pack --manifest docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/domain_manifest.json --model google/gemma-4-E4B-it --make-manifest

# run_trial
PYTHONPATH=src .venv/bin/python scripts/domain_learning_trial.py --pack docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/inbox/real_user_pack --manifest docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/domain_manifest.json --out-dir docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/domain_run --model google/gemma-4-E4B-it --no-resume

# build_matrix
PYTHONPATH=src .venv/bin/python scripts/domain_learning_proof_matrix.py docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/domain_run --out docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/domain_proof_matrix.json

# proof_audit
PYTHONPATH=src .venv/bin/python scripts/domain_learning_proof_audit.py docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/domain_proof_matrix.json --pack-root docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/inbox --out docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/domain_proof_audit.json

# rerun_pipeline_with_artifacts
PYTHONPATH=src .venv/bin/python scripts/domain_learning_real_user_proof_pipeline.py --pack-dir docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/inbox/real_user_pack --out-dir docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline --matrix docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/domain_proof_matrix.json --proof-audit docs/runs/v221_external_return_false_positive_audit_20260701/scenarios/standard_plus_real_without_interaction_rejected/run/inbox_run/intake_run/real_user_external_pipeline/domain_proof_audit.json

```

## Caveats

- This pipeline is an orchestrator, not a shortcut: V42 still checks that every proof run manifest uses the same pack that passed intake.
- If heldout_tasks.json uses a domain id different from the pack folder name, proof_audit may need a matching pack_root/domain layout.
- A template, synthetic, or placeholder pack cannot satisfy the real-user external-validity requirement.
