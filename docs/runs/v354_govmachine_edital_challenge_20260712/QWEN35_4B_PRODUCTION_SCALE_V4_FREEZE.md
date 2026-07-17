# Qwen 3.5 4B production-scale v4 (sufficiency-keyed) campaign freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before database creation, UI import,
baseline evaluation, or training.

## Question

With the four measured v3 generalization defects repaired in the training
corpus only, does the unchanged recipe pass the complete frozen ladder —
8/8 v3 promotion, 8/8 H1R2, 2/2 v3 long finals — in one campaign?

Pre-registered by `QWEN35_4B_PRODUCTION_SCALE_V3_RESULT.md`. Every
evaluation artifact stays byte-locked at v3: the promotion gate
(`production_scale_v3_promotion_gate.json`, SHA `49cd33b7…4e15f0d`), H1R2
(`h1r2_edital85_schema_fair_tool_challenges.json`, SHA `70f5359b…881da0c8`),
and the long gate (`production_scale_v3_long_gate.json`, SHA
`bb6f1f9f…5ad97c`). Only the 24 training rows change.

## Training changes (all keyed to measured v3 failures)

1. Final-packet tasks now occur at 2, 3, and 7-9 prior evidence calls
   (distribution 7,8,9,7,3,3,2,2 across the eight packet finals), so
   answering keys to evidence sufficiency, not call count (v3 H1R2 task-9
   failure).
2. Short-flow evidence prints several values inside quotation marks while
   targets keep them unquoted, and states that archive quotes are not part
   of the value (v3 H1R2 task-10/13 failure).
3. Four new compact six-key contract finals: quoted archive values copied
   without quotes plus two declared uppercase label sets (FULL RECORD /
   HEADER ONLY / ABSENT; PROCEED / OBTAIN FULL FILES / ESCALATE) that must
   be copied exactly, with all three states covered (v3 H1R2 task-14
   failure). Generic English domains; zero H1R2 vocabulary or language.
4. Placeholder-style variety: families f2/f4 declare `<metric name>` where
   f1/f3 declare `<metric>`, so name-versus-value binding is learned, not
   memorized (v3 long task-17 slip).

Derivability audit: zero underivable non-sentence leaves. Prohibited-content
scan: zero hits. Next-action rows unchanged (12, four verb families).

## Frozen artifacts

- generator: `generate_production_scale_v4_training.py`, SHA-256
  `715ba56a1c0be8b395ca25f56b1b7b2f06d9a60d4c408271e3e3f8e1cd21bd82`;
- training: `production_scale_v4_training.json`, SHA-256
  `14f0bf58363f5b46f069c248a3fe93d0fa997e61de1fbfe64de6ba5c95a173a8`,
  canonical `35daaba008a3450af99e03b8f6f4da38c718fa330d1261dff2b8eb645ec8b70b`;
- config: `configs/govmachine_challenge_qwen35_4b_production_scale_v4_1l_r32.yaml`,
  SHA-256 `eea41e1ae199252c5b9fea2bea1d7b3f3cdfcab6b7e2fded3a142b898d730987`;
- new empty database/registry ending in
  `backbone_campaign_qwen35_4b_production_scale_v4_1l_r32`.

Backbone `mlx-community/Qwen3.5-4B-MLX-4bit` rev `32f3e8ec…`, one tail
layer, rank 32, two epochs, 48 updates, completion-only loss, 4,096 ceiling,
18 GiB guard, UI-only imports (8 v3 promotion challenges first, then 24 v4
training rows), Practice exactly once, H1R2 and long gate imported only
after promotion, nine-item ladder unrelaxed. Development PDF, sealed
sources, MEDIUM, and DEEP remain closed.
