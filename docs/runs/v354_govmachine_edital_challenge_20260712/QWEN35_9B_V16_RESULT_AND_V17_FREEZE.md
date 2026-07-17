# 9B v16 result and v17 freeze (rank 96 on the proven v14 corpus)

Completed/frozen: 2026-07-16 (America/Sao_Paulo); v17 frozen before its
database existed.

## v16 result

Deployed at 0.8036, retention 12/12. Task 5 unmoved (six stage-0 rows
across six verb families, including deliberately ambiguous assess/explore
index verbs, did not shift the "survey"→read prior); task 2 unmoved
(bare-verb verdicts start/close did not transfer to "obtains open"); task
8 regressed to 0.5 when its stage-3 verb assignments churned. Retired.

The 9B now shows the same signature the 4B showed at its v8-v10 frontier:
targeted curriculum levers stop moving their targets and perturb
previously exact behavior.

## v17 freeze

Rank 96 (the untried point between the stable 64 and the destabilizing
128 measured on the 4B), one tail layer, 4 epochs / 96 updates, on the
byte-unchanged v14 corpus — the most stable operating point measured for
this backbone (0.8661; tasks 1,3,4,6,7,8 exact). Pre-registered: if tasks
5 and 2 do not clear, the 9B capacity/corpus frontier is established and
the consolidated cross-backbone decision goes to the owner.

- training: `production_scale_v14_training.json` byte-unchanged, SHA-256
  `a606c4b3af2e2d2722e690e01ec150ed1e3e55df842ff32a020ceb9014a4cea2`;
- config: `configs/govmachine_challenge_qwen35_9b_v17_r96.yaml` (SHA in
  repo shasum record);
- new empty database ending `backbone_campaign_qwen35_9b_v17_r96`.

Gates byte-locked, single Practice start, ladder unrelaxed, API execution
under the standing equivalence authorization with byte-integrity audit.

## v17 result (recorded 2026-07-16)

Deployed at 0.8661 — outcome identical to v14 (tasks 1,3,4,6,7,8 exact;
task 5 at 0.0; task 2 at 0.929), retention 12/12, peak 11.9 GB. Rank 96
changed nothing relative to rank 64 on the same corpus. The 9B frontier is
established: with one-tail-layer adaptation, the stage-0 "survey" verb
prior and the "obtains open" grammar absorption survive five corpus
variants (v8/v13/v14/v15/v16 corpora) and two ranks. Retired per the
ladder; the consolidated cross-backbone decision goes to the owner.
