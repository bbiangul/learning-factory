# v7 result and v8 freeze (far-context binding: signal + rank)

Completed/frozen: 2026-07-15 (America/Sao_Paulo); the v8 freeze was written
before its database existed.

## v7 result

Deployed at 0.9881 (base 0.4375), retention 12/12. Promotion again 4/8 with
the identical audit-count leaf (all four finals wrote 5); the search/read
decorrelation did not restore the binding — probes show the champion now
emits degraded proxy counts (4→3, 7→5, 9→4), never the budget and never the
final-call id. Retired per the ladder.

Diagnostic fresh-process evaluations of the retired v7 champion against the
frozen gates (evaluation-only) show everything else converged:

- **H1R2: 7/8** (v3 champion: 4/8; clean base: 3/8) — the quote-stripping,
  short-flow answering, and structural fixes all transferred; only task 14's
  declared-label mapping still paraphrases ("obter anexos completos" instead
  of the declared "OBTER ANEXOS COMPLETOS"/"SOMENTE CAPA"/"NÃO" labels);
- **long gate: 0.952 / 0.952** — both finals miss exactly two leaves: the
  audit count, and the sentence `<metric>` placeholder filled with the
  reading instead of the metric name (a slip that appears only at 13k+
  tokens; all eight promotion sentences at 1.5-3k tokens are exact).

Complete residual defect set across all 18 gate tasks: the audit-count
leaf (six tasks), the far-context `<metric>` name binding (two tasks), and
one label-copy task. Every other leaf type is stable at exact across four
consecutive campaigns.

## v8 freeze — two levers, both measured and untried in combination

1. **Rank 64, one tail layer** (probe footprint 10.8 GiB, under the guard):
   the last unexhausted capacity axis, aimed at far-context numeric/name
   binding that four curricula could not teach at rank 32.
2. **Signal doubling in the training corpus**: 16 finals (counts
   7,8,9,4,5,6,2,3,7,8,9,6 — the gate's 7-9 range now trained twice),
   unified `<metric>` placeholder style across all families (16 sentence
   examples binding it to the metric name), and four contract finals across
   two distinct declared label vocabularies with an explicit byte-exact
   copy-the-option instruction (targets H1R2 task 14). Next-action rows
   reduced from 12 to 8 (stages 0-3 twice) — the gate's next-action tasks
   have been stable at exact throughout.

Mechanical checks: budget==calls in all 16 finals; searches+1 never equals
the true count; zero underivable leaves; namespaces disjoint from all gates;
zero prohibited hits.

- generator: `generate_production_scale_v8_training.py`, SHA-256
  `ac518b2f32127a489b396ad47d8f02ba98165d7cfbce5d10e3752b8cb72afd63`;
- training: `production_scale_v8_training.json`, SHA-256
  `2d7cb0f9bb91d2c70654841cce4c84eed1f2bcfce03b46e361e070e4e604893a`,
  canonical `9d4fc0017b7b22093bc5420bf2455c39a7e87788239b809e711c6e3e20bf6a17`;
- config (rank 64):
  `configs/govmachine_challenge_qwen35_4b_production_scale_v8_1l_r64.yaml`,
  SHA-256 `651ded15dc77fed644113e8d9a411a19f04b46b736dc21ecd269c4b20aadc0d1`;
- new empty database ending
  `backbone_campaign_qwen35_4b_production_scale_v8_1l_r64`.

UI-only flow, single Practice start, gates byte-locked at v3, ladder
unrelaxed. Pre-registered interpretation: if v8 still fails on the same
count leaf, one-tail-layer adaptation of this backbone cannot satisfy this
gate, and the next freeze must reconsider the backbone or the serving
architecture, not curriculum or rank.
