# Real User Pack Builder Inbox

Use this folder to assemble an authorized real/anonymized domain pack.

Required files:

- `user_domain_manifest.json`
- `training_examples.jsonl`
- `heldout_tasks.json`
- `source/` with at least two `.md` or `.pdf` files for the goal proof

Rules:

- Training examples may be used for learning.
- Held-out tasks must be frozen before proof and excluded from training.
- Held-out tasks must be GDP-style work samples with action-oriented prompts, requested artifacts, and itemized rubrics.
- Remove or replace raw personal identifiers before placing material here.
- Do not use placeholders in the final pack.
