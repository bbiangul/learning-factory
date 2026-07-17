# Qwen 3.5 4B production-scale v2 (schema-fair) campaign freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before database creation, UI import,
baseline evaluation, or training.

## Question

With the curriculum defect fixed — every final-packet task now declares its
complete output specification in the system message — can the one-tail-layer
rank-32 recipe reach 8/8 exact promotion in both lanes, making leaf-path
equality a valid measure of the skill GovMachine SIMPLE actually needs:
literally instantiating a declared schema from verified tool evidence, with
bounded retrieval?

This is the curriculum-design successor pre-registered by
`QWEN35_4B_PRODUCTION_SCALE_TRANSFER_1L_R32_RESULT.md`. It replaces the v1
semantic artifacts, whose promotion finals violated the project's own H1R2
schema-fair contract (undeclared nested shapes and sentence templates made
~9 of 42 expected leaves per task underivable by construction).

## What changed relative to v1, and what did not

Changed (curriculum only):

- every final task's system message now contains the exact output skeleton —
  key names, nesting, element shapes, boolean/empty-array literals, and the
  exact sentence template with `<placeholders>` — plus literal-copy rules;
- four distinct training key families (f1-f4) across 12 final tasks, so the
  reusable skill is spec-following, not one schema;
- two unseen promotion families (p1, p2) with unseen tool verbs (gamma), and
  one unseen long-gate family (g1) with unseen verbs (delta);
- constants now vary per row (sample counts 32-66, quality 0.94-0.99, floors,
  dates 2031-2033, revisions r2-r7) — nothing memorizable is shared between
  training and evaluation rows;
- a mechanical derivability audit passes: zero non-sentence leaves in any
  final are absent from the task's own prompt/tool text, and every sentence
  leaf is constructible from its declared template plus in-prompt values.

Unchanged:

- 24 training / 8 promotion / 2 long-gate task counts, 18 offered tools per
  task, 12 final + 12 next-action training mix, noise and budget structure;
- disjoint workspaces, entities, stores between splits (verified: empty
  overlaps); zero prohibited-content hits (procurement vocabulary and
  development identifiers);
- backbone `mlx-community/Qwen3.5-4B-MLX-4bit`, revision `32f3e8ec…`, one
  tail layer, rank 32, two epochs, 48 updates, lr `1e-5`, completion-only
  loss, 4,096 ceiling, fail-closed 18 GiB guard, service context 32,768 with
  4-bit KV after 16,384;
- UI-only imports (8 challenges first, then 24 practice), Practice exactly
  once, no prior adapter, H1R2 and long gate only after promotion;
- the nine-item qualification ladder, unrelaxed, now measured against the v2
  promotion and long gates: this freeze re-contracts WHICH promotion set the
  8/8 applies to (the v1 set is retired as not schema-fair — the same
  precedent that retired H1R Repair A), and relaxes nothing else.

## Frozen artifacts

- generator: `generate_production_scale_v2_campaign.py`, SHA-256
  `f384c5cd52a671a1374b9ecc147d71d104620b252e238a792ea17e1c8553afb9`;
- training: `production_scale_v2_training.json`, SHA-256
  `8b4042c70834e80757a6ed4230e1f79395be1a8fd08fbf263d5344e8cd066f99`,
  canonical `0e4a261f9898312ced2fc2eee3d565cfadd3ab3c633e9046e09e86f87a11da30`;
- promotion: `production_scale_v2_promotion_gate.json`, SHA-256
  `49cd33b7961323942dfc0363e3015980eaf4db3982657e9bd767e7e7e4e15f0d`,
  canonical `ec707101edbeda5f0b8effa32e2e010dde1e4e909093dc85e01b4271a9a27e13`;
- long gate: `production_scale_v2_long_gate.json`, SHA-256
  `3f3e3c692b7cf2ec1098b31f32057b0c92d08dbc095bdee93f2251d17548e27b`,
  canonical `dee328fedf17319e36746cd6be86adffe4c0b23f20c3aee5584aba0019a37e6e`;
- config: `configs/govmachine_challenge_qwen35_4b_production_scale_v2_1l_r32.yaml`,
  SHA-256 `08b9d8f1e1f3ff062f2f7463fbc42148ecc67b8e4737f5e347b2f7b24363bff5`;
- new empty database/registry ending in
  `backbone_campaign_qwen35_4b_production_scale_v2_1l_r32` (did not exist at
  freeze time).

Tokenizer-specific materialization must be re-audited after UI import and
must fail closed if any completion or ordered action pair is lost at the
4,096-token ceiling.

## Decision rule

UI promotion; 8/8 exact v2 promotion in whole-system and weights-only lanes
with material advantage over clean base; 8/8 H1R2 (unchanged, already
schema-fair); 2/2 exact no-extra-call v2 long finals within the frozen time
limits; fresh-process reproduction; 12/12 ordinary retention; clean lineage,
zero prohibited hits, SQLite integrity `ok`; training under 18 GiB with
production 8742 healthy. Any failure retires this candidate and blocks the
exact GovMachine rerun. The development PDF, sealed S1/H2, retired PE07, and
challenge 46 remain closed; MEDIUM and DEEP remain closed.
