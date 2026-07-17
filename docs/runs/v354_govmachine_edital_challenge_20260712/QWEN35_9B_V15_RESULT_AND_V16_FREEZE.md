# 9B v15 result and v16 freeze (ambiguous index verbs, six stage-0 rows)

Completed/frozen: 2026-07-16 (America/Sao_Paulo); v16 frozen before its
database existed.

## v15 result

Deployed at 0.8661, retention 12/12. Identical misses to v14: task 5 (0.0)
and task 2 (0.929: "LCK-562 opens" id/sentence absorption plus the r3
round leaf). Retired per the ladder.

A stage-0 probe across eight verb vocabularies on an unseen workspace
isolated the task-5 mechanism: the champion picks the correct
list-collections tool for five families (including the untrained delta
"scan") but substitutes the read/search tool exactly where the index verb
reads like an action on the subject — gamma "survey" → "open", alpha
"inventory" → "locate", epsilon "catalog" → "trace". The failure is verb
semantics, not workspace or family binding. Gamma stays reserved (never
trained), so the abstraction must be taught with different ambiguous
verbs.

## v16 freeze (corpus only; recipe unchanged)

1. Two new verb families whose index verbs are deliberately ambiguous
   action-words: assess/pinpoint/retrieve and explore/dig/lift.
2. Nine next-action rows: six stage-0 rows across map, tabulate, canvass,
   assess, explore, inventory; three stage-3 rows (catalog, roster,
   assess). Stages 1-2 dropped (exact for both backbones in every
   campaign, and the clean 9B base already passes them).
3. Two training verdicts changed to bare common verbs (start, close),
   targeting the task-2 verdict-absorption bait, following the precedent
   that the verdict vocabulary already overlaps the gate (map, trained
   since v1, passes as a gate verdict).
4. One packet final (the duplicate count-6 row) dropped to stay at 24;
   7/8/9 count coverage remains doubled.

- generator: `generate_production_scale_v16_training.py`, SHA-256
  `bf66081b1e311e3974b4e11966cc2d77c36fb04dc3c1b64f67ee028dea15bb97`;
- training: `production_scale_v16_training.json`, SHA-256
  `8f277f7c34ae00900520bf5621d163e419cc49d4ff7c7d7fa6cc1bffd0c8ae16`,
  canonical `3f1ed4ec1fd5f97244ef57086e34289c811c8fe1eeb534c53786e87ecaa20c2a`;
- config: `configs/govmachine_challenge_qwen35_9b_v16_stage0.yaml` (SHA in
  repo shasum record);
- new empty database ending `backbone_campaign_qwen35_9b_v16_stage0`.

Gates byte-locked, single Practice start, ladder unrelaxed, API execution
under the standing equivalence authorization with byte-integrity audit.
