# v6 result and v7 freeze (audit-count heuristic isolated)

Completed/frozen: 2026-07-15 (America/Sao_Paulo); the v7 freeze was written
before its database existed.

## v6 result

Deployed at 0.9256 (base 0.4375), retention 12/12. Same four count-leaf
misses (all 5), plus a stochastic next-action regression on task 8 whose
search phrase collided with a phrase v6's medium flows introduced
("controls sites"). Restoring budget==calls did not fix the count. Retired.

## Diagnostic probes (evaluation-only, synthetic unseen workspace)

Direct probes of the v6 champion isolated the learned heuristic: the audit
count it emits equals the number of SEARCH calls in the trajectory plus one
(budget-7 flow with 3 searches → 4; budget-8/9 flows with 4 searches → 5) —
exactly reproducing every gate miss. All prior corpora (v3-v6) kept search
count monotonically correlated with total calls, so the shortcut was never
penalized; v3 passed only because its narrow 7-9 distribution happened to
align.

## v7 freeze (training only; gates unchanged)

1. Flow compositions are decorrelated: across counts 2-9 the search/read
   mix varies so `searches+1` never equals the true count anywhere in
   training; the only derivation rules that survive are the gate-valid ones
   (copy the declared budget, or read the final tool-call id) plus true
   counting. budget==calls==final-call-id retained everywhere.
2. The "controls sites" phrase collision is removed from final flows
   (guard ledger / custody register phrasing), keeping the stage-3
   next-action target phrase unique.

- generator: `generate_production_scale_v7_training.py`, SHA-256
  `0459a4fe8a7d4a83447f9e29e6725564d757b0d8f63761d68039a76db92694ed`;
- training: `production_scale_v7_training.json`, SHA-256
  `b7bcc83daad7d6c16cc048673f7789493782e29da4d20e46d743acc81c492404`,
  canonical `e493cd683ff10abb272d662d91c1fc137080f3b4a39da803c90553a08f4645b2`;
- config: `configs/govmachine_challenge_qwen35_4b_production_scale_v7_1l_r32.yaml`,
  SHA-256 `d4c4299ffd2bbcb8531ffddc6c46ba096f80b7effe1e3c5382ee020ecdf28e62`;
- new empty database ending `backbone_campaign_qwen35_4b_production_scale_v7_1l_r32`;
- mechanical checks: searches+1 never equals calls; budget==calls in all 12
  finals; zero underivable leaves; zero prohibited hits; zero phrase
  collisions. Everything else unchanged; ladder unrelaxed.
