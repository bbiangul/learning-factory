# Real User External Proof Pipeline

- Status: `real_user_pipeline_not_ready`
- Passed: `False`
- Goal complete: `False`
- Pack: `docs/domain_packs/_templates/real_user_pack`
- Model: `google/gemma-4-E4B-it`
- Next action: Fix the pack intake and proof-admission failures before making any external-validity claim.

## Child Gates

| gate | status | passed | goal requirement |
|---|---|---:|---:|
| `pack_intake` | `real_user_pack_not_ready` | `False` | `False` |
| `proof_admission` | `real_user_proof_not_ready` | `False` | `False` |
| `external_validity` | `external_validity_open` | `False` | `False` |

## Artifacts

- `pack_intake`: `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_pack_intake_audit.json`
- `pack_intake_markdown`: `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_pack_intake_audit.md`
- `proof_admission`: `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_proof_admission_audit.json`
- `proof_admission_markdown`: `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_proof_admission_audit.md`
- `external_validity_status`: `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/external_validity_status_audit.json`
- `external_validity_status_markdown`: `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/external_validity_status_audit.md`
- `pipeline`: `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_external_pipeline.json`
- `pipeline_markdown`: `docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/real_user_external_pipeline.md`

## Next Commands

```bash
# make_manifest
PYTHONPATH=src .venv/bin/python scripts/domain_learning_trial.py --pack docs/domain_packs/_templates/real_user_pack --manifest docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/domain_manifest.json --model google/gemma-4-E4B-it --make-manifest

# run_trial
PYTHONPATH=src .venv/bin/python scripts/domain_learning_trial.py --pack docs/domain_packs/_templates/real_user_pack --manifest docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/domain_manifest.json --out-dir docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/domain_run --model google/gemma-4-E4B-it --no-resume

# build_matrix
PYTHONPATH=src .venv/bin/python scripts/domain_learning_proof_matrix.py docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/domain_run --out docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/domain_proof_matrix.json

# proof_audit
PYTHONPATH=src .venv/bin/python scripts/domain_learning_proof_audit.py docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/domain_proof_matrix.json --pack-root docs/domain_packs/_templates --out docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/domain_proof_audit.json

# rerun_pipeline_with_artifacts
PYTHONPATH=src .venv/bin/python scripts/domain_learning_real_user_proof_pipeline.py --pack-dir docs/domain_packs/_templates/real_user_pack --out-dir docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630 --matrix docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/domain_proof_matrix.json --proof-audit docs/runs/v138_real_user_external_pipeline_gdp_style_intake_20260630/domain_proof_audit.json

```

## Caveats

- This pipeline is an orchestrator, not a shortcut: V42 still checks that every proof run manifest uses the same pack that passed intake.
- If heldout_tasks.json uses a domain id different from the pack folder name, proof_audit may need a matching pack_root/domain layout.
- A template, synthetic, or placeholder pack cannot satisfy the real-user external-validity requirement.
