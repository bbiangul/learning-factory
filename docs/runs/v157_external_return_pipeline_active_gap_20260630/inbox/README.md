# External Evidence Inbox

Drop returned evidence here, then run the inbox audit.

Current proof state: V155 marks the core synthetic objective complete under the GDP-style layer-coverage and active-gap gates, with external admission open.
This inbox is for the two missing returns named by V157: blind human/domain review and real/anonymized user material.

## Human Review Evidence

- Use the current six-domain public reviewer bundle from V81.
- Put completed reviewer result JSONL files in `review_results/`.
- Put the completed reviewer manifest at `reviewer_manifest.json`.
- Do not put `answer_key.json` in this inbox.

## Real User Evidence

- Put the authorized anonymized pack in `real_user_pack/`.
- If proof artifacts already exist, put them in `proof_artifacts/` as:
  - `domain_proof_matrix.json`
  - `domain_proof_audit.json`

If only the real-user pack is present, the intake will report that the pack is ready or blocked before proof.

After evidence returns, rerun the current external return pipeline, currently V157.
