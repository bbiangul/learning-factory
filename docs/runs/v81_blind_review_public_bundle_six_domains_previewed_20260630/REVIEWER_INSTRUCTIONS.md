# Blind Domain Review Instructions

Review each item without access to the answer key.

For each item choose exactly one of: `A`, `B`, `tie`, or `neither`.

Use these questions:

- Which response is more useful to the intended nontechnical user?
- Which response better follows the domain style and workflow?
- Which response is more factually grounded in the prompt/source constraints?
- Which response would you be more willing to send or iterate from?

Fill `review_results_template.jsonl` with your `reviewer_id`, `choice`, `confidence`, and a 30+ character rationale note for each item.
Fill `reviewer_manifest_template.json` with reviewer identity, reviewer type, domain expertise, independence, answer-key blindness, and conflict-of-interest attestation.
Do not edit `item_id` values.
When artifact files are present, inspect them as part of the corresponding A/B response.

The answer key is intentionally not included in this reviewer bundle.
