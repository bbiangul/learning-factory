# Bonsai Ternary-4B production-scale transfer result

Completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

The 2-bit Ternary-Bonsai-4B candidate cleared the resource boundary that
retired all three 27B windows, trained to completion through the visible UI,
and was then **refused by the product's own merit gate**: locked promotion
score 3/8 from clean base and 3/8 from the trained candidate, in both the
whole-system and weights-only lanes, with all eight per-task deltas exactly
0.0. The adapter was rolled back automatically and no champion exists. Per the
frozen decision rule this **retires the Ternary-4B ternary branch and blocks
the exact GovMachine SIMPLE rerun** for it.

## What happened, in order

1. Import integrity was re-verified first; the previously reported checksum
   discrepancy was resolved as a benign storage split
   (`BONSAI_TERNARY4B_IMPORT_INTEGRITY_AUDIT.md`). All 32 descriptors are
   byte-exact.
2. Production stayed healthy on port 8742 (Gemma champion) throughout; the
   campaign served the visible UI on 127.0.0.1:8743.
3. **Start practice** was clicked exactly once in the visible Practice page of
   workspace "Production Scale Transfer Ternary 4B Lab". No resume, merge,
   replay, or prior adapter was used.
4. The completion-preserving preprocessor materialized all 24 rows: 12
   unchanged, 12 compacted (tool-schema compaction and catalog-noise trimming
   only), zero dropped messages, zero dropped tools, all 24 supervised
   assistant targets present, maximum prepared sequence 3,057 tokens — within
   the 4,096 ceiling. The fail-closed condition never fired.
5. Training ran one epoch, 24 updates, rank 8, one tail layer: train loss
   0.876 (iter 8) → 0.846 (iter 16) → 0.687 (iter 24), peak MLX memory
   5.823 GB — far below the 18 GiB guard, zero swaps observed.
6. The gate evaluated the eight locked challenges for clean base and
   candidate in both lanes and refused deployment
   (`north_star_up: false`; `status: rolled_back`). The retention guard was
   11/12 for both base and candidate with zero regressions (the clean 4B
   backbone itself fails the verbatim `GENERAL_ALPHA` echo).

## Why the refusal is informative, not procedural

Baseline and candidate failed the same five tasks (1-4, 8) and passed the
same three (5-7). Every failure is a decision-policy error: with complete
evidence already in context, the model chose a plausible non-retrieval
distractor (`export_*`, `publish_*`, `merge_*`, `check_bounds`) instead of
the required final packet or required next evidence read. The 24-update
rank-8 tail-layer LoRA moved surface details of the calls (an argument
string, token counts) but not the action choice. The capability the
production-scale curriculum targets did not transfer into this backbone at
this adapter capacity; the product's gate correctly detected that and kept
the clean base.

## Preserved evidence

- job result (full gate JSON):
  `backbone_campaign_bonsai_ternary4b_production_scale_transfer_4k/job1_train_result.json`,
  SHA-256 `e5021e2bdc372819ffa56078a260e23aaad8a08382e3562707c56bdda61aa5d8`;
- material trainer JSONL (24 rows, 24 targets):
  `adapters/pack1-adapter1/data/train.jsonl`, SHA-256
  `1d460e53777ebe3ca946a5173ab7e00383179fd4eacc0e77c151e20799864004`;
- preprocessing audit: `adapters/pack1-adapter1/training_preprocess.json`,
  SHA-256
  `783f188bdce63a4477476b83e36184e16cf34a22ff16d68db8a08067618614fa`;
- checkpointed database (one pack, 24 active training rows, eight locked
  GDPval tasks, one `rolled_back` adapter row, one `done` train job), SHA-256
  `8b9a2441ff80ff9a295853872547eb5d83c6ee23b0d8a3ff849cbfd0006ad7eb`;
- database integrity `ok`; prohibited-content scan of the trainer JSONL
  (procurement vocabulary and development-document identifiers): zero hits.

The rolled-back adapter tensors remain on disk for post-mortem only; they are
evaluation-only and may not seed any future campaign.

## Binding next step

Per the 4B freeze: "If the 4B ternary branch fails, its outputs remain
evaluation-only; the next admissible architecture comparison is a separately
frozen clean Qwen3.5-4B run on the same byte-locked semantic artifacts."
That successor requires its own freeze document, a new empty database, UI-only
imports, and the same unrelaxed nine-item qualification rule. The long-gate
and H1R2 descriptors remain unopened by this campaign; H1R2 and the two long
finals were never imported, so they stay clean for the successor.
