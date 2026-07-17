# Blind Reviewer Form

Open `review_form.html` in a browser.

Reviewer steps:

1. Fill the reviewer attestation fields.
2. Choose A, B, tie, or neither for every item.
3. Pick confidence 1-5 for every item.
4. Add a 30+ character rationale note for every item.
5. Download both return files.

Return files:
- `review_results_<reviewer_id>.jsonl`
- `reviewer_manifest_<reviewer_id>.json`

Place returned files in `docs/runs/v51_external_evidence_inbox_20260630/inbox`:

- JSONL review results go in `review_results/`.
- Reviewer manifest JSON goes at `reviewer_manifest.json`.

The answer key is not included in this form.
