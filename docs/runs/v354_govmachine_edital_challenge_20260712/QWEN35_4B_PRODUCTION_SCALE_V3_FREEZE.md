# Qwen 3.5 4B production-scale v3 (evidence-bound placeholders) freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before database creation, UI import,
baseline evaluation, or training.

## Question

With the two residual v2 defects repaired — placeholder-to-evidence binding
and verb-independent opening policy — does the unchanged one-tail-layer
rank-32 recipe reach 8/8 exact promotion in both lanes?

This is the curriculum successor pre-registered by
`QWEN35_4B_PRODUCTION_SCALE_V2_RESULT.md` (candidate 0.8155, misses confined
to `<workspace>`→store-id substitution, numeric row misbinding, and an
index-first policy keyed to seen tool names).

## What changed relative to v2 (curriculum only)

1. Every `<placeholder>` is renamed to the exact evidence field that
   supplies it: `<class>`, `<outcome>`, `<observed number>`,
   `<limit number>`, `<sample_count number>`, `<quality_index number>`,
   `<quality_floor number>`, `<valid_from date>`, `<primary store>`,
   `<control store>`, `<owner store>`, `<zone site>`, `<lab site>`,
   `<primary team>`, `<reviewer team>`, `<evidence call count>`.
2. The declared skeleton now fully enumerates every array row (three
   measurement rows and two constraint rows with distinct bound
   placeholders); the "one element per verified item" instruction is gone,
   removing all row-alignment ambiguity.
3. The system message states the retrieval procedure descriptively —
   "Begin with the tool that lists evidence collections, search before
   reading, and read only exact hits" — so the correct opening action is
   derivable from tool descriptions for any verb vocabulary (the v2 task-5
   failure that even clean base shares).
4. Training next-action tasks now span four tool-verb families
   (inventory/locate/fetch, map/probe/inspect, catalog/trace/pull,
   roster/scout/grab); promotion keeps unseen gamma (survey/seek/open) and
   the long gate unseen delta (scan/hunt/view).

Derivability audit: zero non-sentence leaves absent from their own task
prompt; sentence leaves constructible from declared templates. Split
workspaces/stores/entities disjoint; prohibited-content scan zero hits.

## Frozen artifacts

- generator: `generate_production_scale_v3_campaign.py`, SHA-256
  `f4f7b83f28abf6e89c9065310b8f66e82bab842045b03c7e5080669c79e1660c`;
- training: `production_scale_v3_training.json`, SHA-256
  `6d4c8c412e019eb1ef95909c6ad4cc515bb9c57778885aa17b33db1c56ddbeb1`,
  canonical `e99ee36f268c8645992adffd7b7387b7337649d9d7d1ea2107313bc400b13591`;
- promotion: `production_scale_v3_promotion_gate.json`, SHA-256
  `cd550f56e770d972999977029d4c5f2566685cd1cb043900e5f62f45b1379c67`,
  canonical `48a2be122ecd9549b17980bc5580d9b9542698ab97e974184200ecdbdf5a6e53`;
- long gate: `production_scale_v3_long_gate.json`, SHA-256
  `bb6f1f9f6b0f4f80189aaff224e0e2d8244923a2c38e3c42d4b293876b5ad97c`,
  canonical `4c0110cdc0cadc99cefaa82a2b411f57a9ff210311a09c0ad653ff4c6536a151`;
- config: `configs/govmachine_challenge_qwen35_4b_production_scale_v3_1l_r32.yaml`,
  SHA-256 `60ee7f5d2bb18a2dd661db3cd554760eb5919828643523b8f313014e96559bff`;
- new empty database/registry ending in
  `backbone_campaign_qwen35_4b_production_scale_v3_1l_r32` (did not exist at
  freeze time).

Backbone, recipe, guard, UI-only flow, single Practice start, and the
nine-item ladder are unchanged from the v2 freeze. Materialization must be
re-audited after import, fail-closed. Development PDF, sealed S1/H2, PE07,
challenge 46, MEDIUM, and DEEP remain closed.
