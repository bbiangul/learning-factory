# External Evidence Inbox

Drop returned evidence here, then run the inbox audit.

## Human Review Evidence

- Put completed reviewer result JSONL files in `review_results/`.
- Put the completed reviewer manifest at `reviewer_manifest.json`.
- Do not put `answer_key.json` in this inbox.

## Real User Evidence

- Put the authorized anonymized pack in `real_user_pack/`.
- If proof artifacts already exist, put them in `proof_artifacts/` as:
  - `domain_proof_matrix.json`
  - `domain_proof_audit.json`

If only the real-user pack is present, V50 will report that the pack is ready or blocked before proof.
