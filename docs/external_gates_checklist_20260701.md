# External Gates — Bruno's Checklist

Date: 2026-07-01. These three returns are the ONLY things between the current
verified core proof and `goal_complete: true`. None can be simulated; the
pipeline rejects fixtures, template packs, and non-independent reviewers.

Drop zone for everything that comes back:
`docs/runs/v220_external_return_pipeline_interaction_review_gate_20260701/inbox/`

After anything lands in the inbox, rerun one command:

```bash
PYTHONPATH=src .venv/bin/python scripts/domain_learning_external_return_pipeline.py
```

It receives, intake-checks, and re-audits automatically; it will say exactly
what is still missing.

## Gate 1 — Standard blind review (needs >=2 humans)

1. Find at least 2 reviewers with professional familiarity in any of the six
   domains (architecture, analytics/SQL, HR benefits, field operations,
   founder communications, finance reconciliation). They must not be you, must
   not be each other's copies, and must not be an LLM — attestations are checked.
2. Send them ONLY the public bundle:
   `docs/runs/v81_blind_review_public_bundle_six_domains_previewed_20260630/`
   (24 blinded A/B items with artifact previews; the answer key never leaves
   this machine).
3. Each reviewer completes all 24 items with a choice, 1-5 confidence, and a
   rationale note of at least 30 characters per row, plus the reviewer
   manifest template in the bundle.
4. Returns go to `inbox/review_results/` + `inbox/reviewer_manifest.json`.

## Gate 2 — User-loop interaction review (same recruits OK, different IDs)

1. Send the user-perspective bundle:
   `docs/runs/v215_user_perspective_review_public_bundle_20260701/`
   with the form `docs/runs/v216_user_perspective_reviewer_form_20260701/review_form.html`.
2. Reviewers judge one thing: does the system genuinely ask, learn the user's
   answers, and reuse them later — versus giving a generic lookup answer.
3. Reviewer IDs must be DIFFERENT from Gate 1 rows (enforced).
4. Returns go to `inbox/interaction_review_results/` +
   `inbox/interaction_reviewer_manifest.json`.

## Gate 3 — Real/anonymized user material (only you can source this)

1. Pick ONE real domain you have authorized access to. Best candidates:
   a real small-business domain (e.g. hardware retail: catalog, pricing and
   discount policy, quote/recommendation workflows), Brazilian public
   procurement (public editais), or an anonymized pack from your own work.
2. Fill the scaffold: `docs/domain_packs/_templates/real_user_pack/`
   - source files: real/anonymized, >=40 words each, >=100 words total, no
     near-duplicates, no raw PII;
   - >=8 training examples, >=16 held-out tasks, frozen split, no overlap;
   - origin attestation + evaluation consent in the manifest.
3. Then the factory runs on it with the same gates (I can run this part):

```bash
PYTHONPATH=src .venv/bin/python scripts/domain_learning_real_user_proof_pipeline.py
```

## Also unblocks Phase C (frontier comparison, pre-registered)

Export the OpenRouter key and run the frozen protocol (24 pinned cases,
Opus-class vs the factory, dual-order neutral judging):

```bash
LC_OR_KEY=sk-... .venv/bin/python scripts/frontier_comparison_run.py
```

Pre-registration: `docs/runs/v236_frontier_comparison_prereg_20260701.json`
(hashes pinned before any frontier output was generated).
