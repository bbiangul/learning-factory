# Qwen 3.5 4B production-scale transfer (one tail layer) result

Completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

First candidate in the production-scale series that the product's own merit
gate **deployed as champion**: locked promotion moved from 0.4375 (clean
base) to 0.6667 in both the whole-system and weights-only lanes, four wins,
zero losses, mean delta +0.229, ordinary retention 12/12 with zero
regressions, training peak 8.78 GB — far under the 18 GiB guard.

It nevertheless **does not qualify for the GovMachine rerun**: the frozen
nine-item rule requires 8/8 exact on the promotion set and the candidate is
4/8 exact. Per the decision rule the exact SIMPLE rerun stays blocked, and
this champion remains evaluation-only inside its own campaign.

## What the adapter learned, per task

| task | type | base | candidate |
|---:|---|---:|---:|
| 1 | final packet, unseen schema | 0.0 | 0.405 |
| 2 | final packet, unseen schema | 0.0 | 0.476 |
| 3 | final packet, unseen schema | 0.0 | 0.0 |
| 4 | final packet, unseen schema | 0.0 | 0.452 |
| 5 | required next action | 1.0 | 1.0 |
| 6 | required next action | 1.0 | 1.0 |
| 7 | required next action | 1.0 | 1.0 |
| 8 | required next action | 0.5 | 1.0 |

Training loss fell 0.52 → 0.08 over 48 updates. The action policy
transferred completely: every required-next-action task is exact, including
task 8 which clean base half-missed, and no task chose a non-retrieval
distractor — the exact failure mode that killed the production SIMPLE run.

The residual gap is **exact structural fidelity of large nested outputs on
renamed, unseen schemas**. On task 1 the candidate produced the right
verdict, values, dates, and evidence but rendered `asset` as a string where
the requested specification demands a nested object, and paraphrased the
abstract; on task 3 it still opened one more tool call instead of answering.
Partial-credit scoring confirms the content is mostly present; the packets
are not byte-exact.

## Preserved evidence

- checkpointed database (one pack, 24 training rows, eight locked tasks, one
  `champion` adapter row, one `done` job), SHA-256
  `4f665b3acf7c7e8d48fa0950bb6f0345ab123b46ea2a25b851c7c9a5dc25ddb2`,
  integrity `ok`;
- full gate JSON: `job1_train_result.json`, SHA-256
  `04e5c2bafd42b41382cb09751acd6b289359c11b05a7fe4964e273ad93409bf4`;
- champion adapter tensors (14 tensors, all finite):
  `adapters/pack1-adapter1/adapters.safetensors`, SHA-256
  `ca783e610432eba06731b9e5a9d7157973d53874dac11d674faf454606eca701`;
- material trainer JSONL and preprocessing audit byte-identical to the
  earlier campaigns (`95462c1c…37c3933`, `191a8579…7b60fe0a0`), zero
  prohibited-content hits;
- UI provenance: workspace, all 32 imports, and the single Practice start
  were performed through the visible UI; imports re-verified byte-exact.

## Binding next step

Rank is the only remaining capacity axis under the guard (a mechanism-only
probe measured a 10.8 GiB footprint at rank 32, one layer). The successor is
a separately frozen rank-32 one-tail-layer campaign on the same byte-locked
artifacts (`QWEN35_4B_PRODUCTION_SCALE_TRANSFER_1L_R32_FREEZE.md`), new empty
database, UI-only imports, one visible Practice start, unrelaxed rule. If
rank 32 also fails the 8/8 bar while repeating this partial-fidelity
pattern, the next freeze must revisit curriculum design (for example
explicit schema-copy training pairs), not capacity.
