# 9B v18 freeze (quirk-closing: action-verb stage-0 + sentence-copy drills)

Frozen: 2026-07-17 (America/Sao_Paulo), before database creation, import,
baseline evaluation, or training. Owner directive: close the 9B's two
promotion quirks, then run the owner-authorized SIMPLE diagnostic with the
resulting champion.

## Levers (all previously untried, each keyed to a probed mechanism)

1. **Stage-0 rows exclusively from the ambiguous action-verb class**
   (assess, explore, audit, review as index verbs) — the probe showed
   failures exactly where the index verb reads as an action on the
   subject (survey/inventory/catalog → read tool), while list-flavored
   verbs generalize even untrained. Four stage-0 rows, all ambiguous;
   gamma (survey) stays reserved and untrained.
2. **Sentence-copy drills** (three-key finals): statement follows a
   declared template with unusual head verbs (acquires, procures,
   collects, claims) combined with bare-verb verdicts (launch, run,
   start, close) — the exact "obtains open" absorption pattern trained
   with disjoint words; line_ref declared as the subject "with nothing
   appended"; stage_tag copies r-values (r3-r6) byte-exact, targeting the
   round leaf.
3. f3 profile key renamed to the number-flavored "cycle" holding
   r-values.

Corpus: 10 packet finals (counts 7,8,9,4,5,6,7,8,9,3; budget==calls), 4
contract finals, 4 drills, 6 next-action (4×stage-0 ambiguous verbs,
2×stage-3). Zero underivable leaves, zero prohibited/gate-verb hits.

- generator: `generate_production_scale_v18_training.py`, SHA-256
  `3b8dd86c9f97dbabd389591f802de9a3496ba5ee4abb85be79f5fffe1ffe957d`;
- training: `production_scale_v18_training.json`, SHA-256
  `dd09320a61c9370eeb6979a4702e936420560941c6cc8942e2be0af7e0522157`,
  canonical `57052bbfe7af18ece0c3d25142902b70c9205a4b2d397bf3f2cc4c898ca0c7bd`;
- recipe: rank 64, one tail layer, 4 epochs / 96 updates (the stable 9B
  point); config `configs/govmachine_challenge_qwen35_9b_v18_quirks.yaml`
  (SHA in repo shasum record);
- new empty database ending `backbone_campaign_qwen35_9b_v18_quirks`.

Gates byte-locked at v3, single Practice start, ladder reporting
unchanged, API execution under the standing equivalence authorization with
byte-integrity audit and port-occupancy check.

## v18 result (recorded 2026-07-17)

Deployed at 0.8036, retention 12/12. Task 5 unmoved by exclusively
ambiguous-action-verb stage-0 training (eighth failed intervention);
task 2 unmoved by the sentence-copy drills; task 8 regressed to 0.5 with
two stage-3 rows. Retired. The two quirks are established as prior-locked
synthetic-gate artifacts at one-tail-layer adaptation of this backbone.
Neither has a production analogue: GovMachine's SIMPLE harness has no
bare no-argument index tool named like "survey" and no free-text template
of the "obtains open" form. Per the owner directive, the diagnostic
proceeds with the best 9B champion (v14, 0.8661, next-action tasks 6-8
exact) rather than further gate iteration.
