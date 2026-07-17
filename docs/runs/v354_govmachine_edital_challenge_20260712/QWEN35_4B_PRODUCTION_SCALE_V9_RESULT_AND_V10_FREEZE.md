# v9 result and v10 freeze (rank back to 64; sentence-binding drills)

Completed/frozen: 2026-07-15 (America/Sao_Paulo); v10 frozen before its
database existed.

## v9 result

Rank 128 destabilized: promotion 7/8 (task 1 fell to 0.0), mean 0.875,
retention 12/12. Rank 64 remains the best operating point (v8: 8/8 fresh).
Retired.

## Resource finding

An 8,192-token training-ceiling probe at rank 64 peaked at a 22.4 GiB
footprint — over the guard. The 4,096 ceiling stands; training cannot be
brought closer to the 13k/33k long-gate regime on this machine.

## v10 freeze

Rank 64 (the proven point), v9's per-field label-assignment contract tasks,
plus four **sentence-binding drills**: two-key finals whose statement follows
a declared template, with the metric NAME stated early, heavy catalog noise,
and the numeric reading adversarially placed immediately before the answer —
so the linguistic prior toward substituting the number is directly penalized.
Drill templates are structurally similar to, but textually disjoint from,
every gate template (verified: the gate's sentence fragment occurs zero
times in training). Next-action rows reduced to stages 0-3 once (gate tasks
5-8 stable at exact since v4 except one measured collision, now removed).

- generator: `generate_production_scale_v10_training.py`, SHA-256
  `dbc936fec557258b372bf1e15f0fc2188e4ec3d624c6e9542a9aeea567297d00`;
- training: `production_scale_v10_training.json`, SHA-256
  `fa6a08ccc646e7eedf7071ac554fe96c942bca497eb6bb31b7d705962b30f1e9`,
  canonical `eaee2b0d5a5c53a4ede9aa7bf768c6f33b6a8c18d657069b3587b5114cfd7aa4`;
- config (rank 64):
  `configs/govmachine_challenge_qwen35_4b_production_scale_v10_1l_r64.yaml`,
  SHA-256 `1b213024e92894019cc36a6bcf032a4df7e4c0cdd8502e396be1335a1947e8f3`;
- new empty database ending
  `backbone_campaign_qwen35_4b_production_scale_v10_1l_r64`.

UI-only flow, single Practice start, gates byte-locked, ladder unrelaxed.
Pre-registered: if v10 clears promotion but still slips the long-gate
sentence leaf, the finding is that far-context template compliance beyond
the training ceiling is out of reach for one-tail-layer adaptation of this
backbone on this machine, and the decision on how to proceed (new backbone
screen vs. gate re-contract vs. stop) goes to the owner.
