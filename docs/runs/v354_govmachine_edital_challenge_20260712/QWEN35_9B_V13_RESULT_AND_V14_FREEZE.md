# 9B v13 result and v14 freeze (stage-biased next-action, 4 epochs)

Completed/frozen: 2026-07-15 (America/Sao_Paulo); v14 frozen before its
database existed.

## v13 result

Deployed at 0.8036 — identical per-task profile to v12 (tasks 2: 0.929,
5: 0.0, 8: 0.5; all else exact, retention 12/12). Rotating next-action
verb families alone did not shift the 9B's direct-read prior at stage 0
or its argument binding at stage 3. Retired per the ladder.

## v14 freeze

Two measured levers:

1. next-action rows biased to the failing stages: stages
   (0,3,0,3,0,3,1,2) across families (f2,f1,f4,f3,f3,f2,f1,f4) — stage 0
   and stage 3 now trained three times each under three verb vocabularies
   (stages 1-2, exact in every campaign on both backbones, keep one row
   each);
2. four epochs (96 updates) for policy consolidation against the 9B's
   stronger tool priors.

Finals and contract rows byte-unchanged from v8's corpus.

- generator: `generate_production_scale_v14_training.py`, SHA-256
  `e606f71c753579347593e5a69843b4d59018d8093d233f4c8db6e47c3b5b8ab7`;
- training: `production_scale_v14_training.json`, SHA-256
  `a606c4b3af2e2d2722e690e01ec150ed1e3e55df842ff32a020ceb9014a4cea2`,
  canonical `faef5d255880e52db3008c17a56d3ad0b25999567efd16179bab1424b844d6e9`;
- config: `configs/govmachine_challenge_qwen35_9b_v14_biased.yaml` (SHA in
  repo shasum record);
- new empty database ending `backbone_campaign_qwen35_9b_v14_biased`.

Gates byte-locked, single Practice start, ladder unrelaxed, API execution
under the standing equivalence authorization with byte-integrity audit.
