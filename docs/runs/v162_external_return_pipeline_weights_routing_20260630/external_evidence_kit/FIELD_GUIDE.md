# External Evidence Collection Field Guide

Purpose: collect the two evidence types still missing from the learning-factory proof.

Current proof state:

- Completion audit status: `core_synthetic_objective_verified_external_open`
- Core synthetic objective complete: `True`
- External admission complete: `False`

## Send To Human Reviewers

- Public reviewer bundle: `docs/runs/v81_blind_review_public_bundle_six_domains_previewed_20260630`
- Send only the public bundle files.
- Do not send `answer_key.json`.
- Require completed `review_results_template.jsonl` and `reviewer_manifest_template.json` from each reviewer.

## Send To Domain Owner

- Real-user pack scaffold: `docs/domain_packs/_templates/real_user_pack`
- Replace placeholders with authorized real/anonymized source files, training examples, and frozen held-out tasks.
- Keep held-out tasks excluded from training examples and adapter training.

## After Evidence Returns

- Run the blind-review consensus audit on completed reviewer rows.
- Run the real-user external proof pipeline on the admitted real/anonymized pack.
- Rerun the external proof dossier, the current completion audit, and this kit audit.

## Current Gate State

- Status: `external_evidence_collection_ready`
- Goal complete: `False`
- Pipeline status: `real_user_pipeline_not_ready`
- Dossier status: `core_proof_ready_external_admission_open`
- Completion status: `core_synthetic_objective_verified_external_open`
