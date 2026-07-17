# External Evidence Collection Field Guide

Purpose: collect the three external returns still missing from the learning-factory proof.

Current proof state:

- Completion audit status: `core_synthetic_objective_verified_external_open`
- Core synthetic objective complete: `True`
- External admission complete: `False`

## Send To Human Reviewers

- Public reviewer bundle: `docs/runs/v81_blind_review_public_bundle_six_domains_previewed_20260630`
- Send only the public bundle files.
- Do not send `answer_key.json`.
- Require a 30+ character rationale note for every completed review row.
- Put completed result rows under `review_results/`.
- Put the completed standard reviewer manifest at `reviewer_manifest.json`.

## Send Supplemental User-Loop Review

- User-perspective reviewer bundle: `docs/runs/v215_user_perspective_review_public_bundle_20260701`
- User-perspective reviewer form status: `external_reviewer_form_ready`
- This packet reviews whether the system asks, learns user context, and reuses it instead of giving a generic direct answer.
- Do not send its `answer_key.json`.
- Require a 30+ character rationale note for every completed user-loop review row.
- Put completed user-loop result rows under `interaction_review_results/`.
- Put the completed user-loop reviewer manifest at `interaction_reviewer_manifest.json` or `interaction_review_results/reviewer_manifest.json`.
- Use reviewer IDs distinct from the standard review track: `True`.

## Send To Domain Owner

- Real-user pack scaffold: `docs/domain_packs/_templates/real_user_pack`
- Replace placeholders with authorized real/anonymized source files, training examples, and frozen held-out tasks.
- Text source files must be substantive: at least 40 words per file, at least 100 total source words, and not near-duplicate copies.
- Keep held-out tasks excluded from training examples and adapter training.

## After Evidence Returns

- Run the blind-review consensus audit on completed reviewer rows.
- Run the supplemental user-loop review with its separate manifest and distinct reviewer IDs.
- Run the real-user external proof pipeline on the admitted real/anonymized pack.
- Rerun the V220 external return pipeline, the external proof dossier, the current completion audit, and this kit audit.

## Current Gate State

- Status: `external_evidence_collection_ready`
- Goal complete: `False`
- Pipeline status: `real_user_pipeline_not_ready`
- Dossier status: `core_proof_ready_external_admission_open`
- Completion status: `core_synthetic_objective_verified_external_open`
