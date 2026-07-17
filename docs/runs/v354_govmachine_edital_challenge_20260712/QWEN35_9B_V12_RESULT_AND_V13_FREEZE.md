# 9B v12 result and v13 freeze (rotated next-action families)

Completed/frozen: 2026-07-15 (America/Sao_Paulo); v13 frozen before its
database existed.

## v12 result (3 epochs)

Deployed at 0.8036, retention 12/12, peak 11.8 GB. The extra epoch fixed
the audit counts (tasks 1, 3, 4 now exact). Residual misses: task 5
(index-first skipped under unseen gamma verbs), task 8 (search argument
bound to the store id instead of the subject), task 2 (verdict word
"open" grammatically absorbed into the id and sentence: "LCK-562 opens").
Retired per the ladder.

## Root cause found in the corpus

In every corpus version since v3, the pairing `train_fams[index % 4]`
with `stages = [0,1,2,3] * k` assigned family f1 (alpha verbs) to every
stage-0 next-action row: the "start with the index tool" behavior was
never trained under any other verb vocabulary. The 4B compensated via the
in-prompt instruction; the 9B's stronger tool priors do not.

## v13 freeze

Identical to v12 (9B, rank 64, one tail layer, 3 epochs / 72 updates)
with one corpus change: next-action rows use rotated families
(f1,f2,f3,f4,f3,f4,f1,f2), so every stage 0-3 is trained under two
distinct verb vocabularies. Finals and contract rows byte-unchanged from
v8's corpus.

- generator: `generate_production_scale_v13_training.py`, SHA-256
  `ec23f334138040ee3806be9ad41258620c3e8bf71ffbf2b42eff57c3f5e23416`;
- training: `production_scale_v13_training.json`, SHA-256
  `8ad1487828700e5571b4870f875b294608d108c69761402d7c626028c80b8137`,
  canonical `91c2b63987c6d5cdde7ba224a47dc002d19df0c3823c39a24d55873a215208d3`;
- config: `configs/govmachine_challenge_qwen35_9b_v13_rotated.yaml` (SHA
  in repo shasum record);
- new empty database ending `backbone_campaign_qwen35_9b_v13_rotated`.

Gates byte-locked, single Practice start, ladder unrelaxed. API execution
under the owner's standing equivalence authorization (local Chrome still
disconnected), byte-integrity audit after import as always.
