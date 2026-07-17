# v4 result and v5 freeze (evidence-call counting)

v4 completed and v5 frozen: 2026-07-15 (America/Sao_Paulo). The v5 freeze
below was written before its database existed.

## v4 result

Deployed at 0.9881 both lanes (base 0.4375), retention 12/12, peak 9.46 GB.
Promotion exactness fell to 4/8: every final task now misses exactly one
leaf — the audit block's evidence-call count. The reference expects the true
count of prior evidence calls (7, 9, 7, 8 across tasks 1-4); the candidate
wrote 5 in all four. v4's training counts were {7,8,9,7,3,3,2,2}: the gap at
4-6 shows the model interpolates a typical count instead of counting the
calls in its own context. All other v3 defects appear fixed at the
promotion level (sentences, bindings, structures exact). Candidate retired
per the unrelaxed rule; H1R2 and long gate were not reached.

Evidence: checkpointed DB `31309275d9fd978f2cc2502c57606e93…`, integrity
`ok`; gate JSON `ee866b6b0f50285029e109ee6baa9144…`; adapter
`2e9dd0e1eeaba6aed923a2cbcca78807…` (full values in the campaign directory).
UI-only provenance and byte-exact imports as before.

## v5 freeze (training corpus only; every gate stays byte-locked at v3)

Single change: packet-final flows now cover every evidence-call count from
2 to 9 — flows long(7,8,9), four, five, six, two, three across the eight
packet finals (plus four 2-call contract finals). Medium flows consolidate
control/ownership reads so each count is a natural sufficient trajectory,
and every training target's audit count equals the true number of prior
evidence calls in its own context. Nothing else moves: quoting, labels,
placeholder variety, next-action rows, recipe, guard, UI flow, ladder.

- generator: `generate_production_scale_v5_training.py`, SHA-256
  `8ac51197ddf68deec00446e19149491806715fdc5bea0eeff19c16e3857c90f7`;
- training: `production_scale_v5_training.json`, SHA-256
  `e7b0fc2e61c56e0a10082aaf3822412acbf72607b8c957118394c515fe3cfcc0`,
  canonical `f1c9389ee9e0464a886a008dd7b6540b7fc765d72a683cae2c18f26134a53dfe`;
- config: `configs/govmachine_challenge_qwen35_4b_production_scale_v5_1l_r32.yaml`,
  SHA-256 `d25f9f2a09dc5a5e8f1309edfc1d3409db36f0da2dba6f5c843c4277b80edb5f`;
- new empty database/registry ending in
  `backbone_campaign_qwen35_4b_production_scale_v5_1l_r32`;
- derivability audit zero misses; audit-count consistency verified;
  prohibited-content zero hits.

If v5 clears 8/8 promotion, proceed immediately to fresh-process H1R2 and
the v3 long finals under the unchanged ladder.

## Addendum: v5 result and v6 freeze (2026-07-15, same day)

v5 deployed at 0.9881 with the identical four count-leaf misses (all wrote
5). Full 2-9 count coverage did not fix it, which falsifies the counting
hypothesis and reveals the true derivable rule: in v3 and in the frozen
gate, the audit count always equals the retrieval budget declared in the
system message — a copy task, not a counting task. v4/v5 broke that
correlation (short flows said "no more than 8" while making 2-3 calls), so
the binding was unlearned. v5 candidate retired.

v6 freeze (training only, one change): every training final's declared
budget equals its actual evidence-call count, restoring the same invariant
the gate carries while keeping all v4/v5 fixes (count variety, quoting,
labels, placeholder styles).

- generator: `generate_production_scale_v6_training.py`, SHA-256
  `49f7b45bfb3880e13a863068b472bfb27f5d8915b0c7790357c0c485059dc871`;
- training: `production_scale_v6_training.json`, SHA-256
  `473c8686a706acec0093109c24fd8829f749037c4f6a5ad3430e2160f3b5c5fa`,
  canonical `d3e79c95629d342a19ad432d75e9d7640b0361bb99cdbb7204f31ed8fd7b84a1`;
- config: `configs/govmachine_challenge_qwen35_4b_production_scale_v6_1l_r32.yaml`,
  SHA-256
  `becfa4ae63a4218d89f3934da547d6364deaec6ab6b5c48a014bdec18ca3587d`;
  new empty database ending
  `backbone_campaign_qwen35_4b_production_scale_v6_1l_r32`; budget==calls
  verified mechanically for all twelve finals. Frozen before the database
  existed. Everything else unchanged, ladder unrelaxed.
