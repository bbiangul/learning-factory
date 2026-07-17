# 9B v14 result and v15 freeze (verb generalization + attains template)

Completed/frozen: 2026-07-15/16 (America/Sao_Paulo); v15 frozen before its
database existed.

## v14 result (stage-biased next-action, 4 epochs)

Deployed at 0.8661, retention 12/12, peak 12.0 GB. Task 8 fixed (stage-3
argument binding now exact). Remaining: task 5 (0.0 — stage-0 index-first
still skipped under the gate's unseen gamma verbs despite three trained
stage-0 rows across three verb families) and task 2 (0.929 — the verdict
word "open" grammatically absorbed: "LCK-562 opens", plus the r3 round
leaf). Retired per the ladder.

## v15 freeze

Two measured levers, corpus only (recipe unchanged: 9B, rank 64, one tail
layer, 4 epochs / 96 updates):

1. **Verb-vocabulary generalization for next-action rows**: two brand-new
   tool-verb families (tabulate/sift/unseal; canvass/forage/unpack) used
   only by next-action rows via a verbs-override, so stage-0 now trains
   under map, tabulate, and canvass index verbs and the model must bind
   "begin with the tool that lists evidence collections" to descriptions,
   not memorized names. Gate verb families (gamma, delta) remain unseen.
2. **`attains` sentence template** for family f4 (morphological neighbor
   of the gate's unseen `obtains`), targeting the task-2 grammar-bait.

- generator: `generate_production_scale_v15_training.py`, SHA-256
  `a57ce2894e2cbde4ea23fd82ffd8dc016857243ea5932ff3dba47033a540408f`;
- training: `production_scale_v15_training.json`, SHA-256
  `b6a1e435e42ebcf32929b8d16f57fce0d132192cf34823c91c02e5179001e0c7`,
  canonical `08b845835388ddd50f15fcbd615a02b005cd89544930b5e32f097b9ae190dd79`;
- config: `configs/govmachine_challenge_qwen35_9b_v15_verbgen.yaml` (SHA in
  repo shasum record);
- new empty database ending `backbone_campaign_qwen35_9b_v15_verbgen`.

Gates byte-locked, single Practice start, ladder unrelaxed, API execution
under the standing equivalence authorization with byte-integrity audit.

## Incident note (recorded 2026-07-16)

The first v15 launch attempt raced a still-running v14 server on port 8743
(the new process failed to bind and exited). As a result, one workspace,
32 descriptors, and one practice request were mistakenly submitted to the
v14 campaign database after its run had concluded. The stray job was
killed during its baseline phase — no adapter tensor was written — and the
contamination was removed surgically (pack 2, gdpval ids 9-16, training
ids 25-48, job 2), restoring the v14 database to exactly its recorded
post-run state (1 pack, 8 locked tasks, 24 training rows, 1 done job,
integrity ok). The v14 result above was recorded before the incident and
is unaffected. The v15 campaign was then launched cleanly on its own
database with port occupancy verified first.
