# 9B v11 result and v12 freeze (policy consolidation)

Completed/frozen: 2026-07-15 (America/Sao_Paulo); v12 frozen before its
database existed.

## v11 result (first 9B campaign, v8 corpus, rank 64, 48 updates)

Deployed at 0.8006 (9B clean base 0.3125), retention 12/12, training peak
11.8 GB. Promotion 3/8 exact. Diagnostics on the frozen gates show a
profile exactly opposite to the 4B:

- **Long task 18 (33,155 tokens): 1.0 byte-exact — including the sentence
  template leaf that no 4B configuration ever produced.** The premise of
  the backbone step-up is confirmed: far-context template compliance is a
  capacity property.
- The misses are almost all *retrieval-policy* leaks, the class this
  corpus demonstrably trains: long task 17 called an `export_` distractor;
  H1R2 tasks 14/15 kept searching instead of answering; promotion task 5
  skipped the index tool; plus the audit-count attractor (4) and two
  fidelity slips on task 2.
- H1R2 without the policy leaks is 6/8 (five exact of the six it answered).

Retired per the ladder. The 9B needs what the 4B needed in its first
campaigns: policy consolidation — and it got only 48 updates against
stronger base tool-use priors.

## v12 freeze

Identical to v11 except three epochs (72 updates, `train_epochs: 3`,
`mlx_max_train_updates: 72`). Corpus, gates, rank, layer, guard, and
ladder unchanged.

- config: `configs/govmachine_challenge_qwen35_9b_v12_3ep.yaml` (SHA in
  repo shasum record);
- new empty database ending `backbone_campaign_qwen35_9b_v12_3ep`.

Execution note: the local Chrome extension remains disconnected; under the
owner's standing equivalence authorization, workspace creation, imports,
and the single Practice start go through the exact API endpoints the UI
calls, with the same byte-integrity audit as every prior campaign.
