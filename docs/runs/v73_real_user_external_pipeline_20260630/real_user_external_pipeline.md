# Real User External Proof Pipeline

- Status: `real_user_pipeline_not_ready`
- Passed: `False`
- Goal complete: `False`
- Pack: `/Users/brunobiangulo/projects/selflearning/docs/domain_packs/_templates/real_user_pack`
- Model: `google/gemma-4-E4B-it`
- Next action: Fix the pack intake and proof-admission failures before making any external-validity claim.

## Child Gates

| gate | status | passed | goal requirement |
|---|---|---:|---:|
| `pack_intake` | `real_user_pack_not_ready` | `False` | `False` |
| `proof_admission` | `real_user_proof_not_ready` | `False` | `False` |
| `external_validity` | `external_validity_open` | `False` | `False` |

## Artifacts

- `pack_intake`: `/Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/real_user_pack_intake_audit.json`
- `pack_intake_markdown`: `/Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/real_user_pack_intake_audit.md`
- `proof_admission`: `/Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/real_user_proof_admission_audit.json`
- `proof_admission_markdown`: `/Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/real_user_proof_admission_audit.md`
- `external_validity_status`: `/Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/external_validity_status_audit.json`
- `external_validity_status_markdown`: `/Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/external_validity_status_audit.md`
- `pipeline`: `/Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/real_user_external_pipeline.json`
- `pipeline_markdown`: `/Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/real_user_external_pipeline.md`

## Next Commands

```bash
# make_manifest
PYTHONPATH=src .venv/bin/python scripts/domain_learning_trial.py --pack /Users/brunobiangulo/projects/selflearning/docs/domain_packs/_templates/real_user_pack --manifest /Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/domain_manifest.json --model google/gemma-4-E4B-it --make-manifest

# run_trial
PYTHONPATH=src .venv/bin/python scripts/domain_learning_trial.py --pack /Users/brunobiangulo/projects/selflearning/docs/domain_packs/_templates/real_user_pack --manifest /Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/domain_manifest.json --out-dir /Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/domain_run --model google/gemma-4-E4B-it --no-resume

# build_matrix
PYTHONPATH=src .venv/bin/python scripts/domain_learning_proof_matrix.py /Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/domain_run --out /Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/domain_proof_matrix.json

# proof_audit
PYTHONPATH=src .venv/bin/python scripts/domain_learning_proof_audit.py /Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/domain_proof_matrix.json --pack-root /Users/brunobiangulo/projects/selflearning/docs/domain_packs/_templates --out /Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/domain_proof_audit.json

# rerun_pipeline_with_artifacts
PYTHONPATH=src .venv/bin/python scripts/domain_learning_real_user_proof_pipeline.py --pack-dir /Users/brunobiangulo/projects/selflearning/docs/domain_packs/_templates/real_user_pack --out-dir /Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630 --matrix /Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/domain_proof_matrix.json --proof-audit /Users/brunobiangulo/projects/selflearning/docs/runs/v73_real_user_external_pipeline_20260630/domain_proof_audit.json

```

## Caveats

- This pipeline is an orchestrator, not a shortcut: V42 still checks that every proof run manifest uses the same pack that passed intake.
- If heldout_tasks.json uses a domain id different from the pack folder name, proof_audit may need a matching pack_root/domain layout.
- A template, synthetic, or placeholder pack cannot satisfy the real-user external-validity requirement.
