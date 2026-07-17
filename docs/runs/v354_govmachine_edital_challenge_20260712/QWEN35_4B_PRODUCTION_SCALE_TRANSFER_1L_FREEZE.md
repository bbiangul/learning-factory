# Qwen 3.5 4B production-scale transfer (one tail layer) campaign freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before database creation, UI import,
baseline evaluation, or training.

## Question

Identical to `QWEN35_4B_PRODUCTION_SCALE_TRANSFER_FREEZE.md`, with the only
change being the trainable-layer count, forced by the measured resource
cliff: at these sequence lengths this backbone trains at a 10.9 GiB physical
footprint with one tail layer and exceeds 23 GiB with two or more
(`QWEN35_4B_PRODUCTION_SCALE_TRANSFER_RESOURCE_RESULT.md`). One tail layer is
the only guard-compatible member of this family; sequence lengths are fixed
by the byte-locked corpus and the 18 GiB guard may not be raised.

## Frozen intervention

- clean base: `mlx-community/Qwen3.5-4B-MLX-4bit`;
- cached revision: `32f3e8ecf65426fc3306969496342d504bfa13f3`;
- model config SHA-256:
  `f3efc81b2ea8d96a45301037d3ccccbcccdef44a961845c87f286aaddbc6eaaa`;
- new empty database and adapter registry ending in
  `backbone_campaign_qwen35_4b_production_scale_transfer_1l`;
- service context: 32,768 tokens with 4-bit KV cache after 16,384 tokens;
- training: one tail layer, rank 16, two epochs, 48 updates, learning rate
  `1e-5`, completion-only loss, batch size one, gradient checkpointing, and a
  4,096-token ceiling;
- unchanged fail-closed 18 GiB macOS physical-footprint guard.

Config:
`configs/govmachine_challenge_qwen35_4b_production_scale_transfer_1l.yaml`

Config SHA-256:
`8e6f07a618ee6c5d74a08334c09226595b97b7a75f2acb6ea5dd1af2797b6a07`

The database did not exist at freeze time.

## Capacity risk, stated up front

One tail layer at rank 8 with 24 updates did not move Ternary-Bonsai-4B at
all. This campaign accepts the risk knowingly because the clean Qwen backbone
starts far closer to the target behavior (probe iteration-one train loss 0.63
versus 0.88), carries double the adapter rank, and receives double the
updates. If the merit gate again shows zero promotion deltas, that is a real
finding about tail-layer adapter capacity on this corpus, and the next freeze
must change the curriculum-capacity trade (for example shorter split
trajectories), not re-roll the same dice.

## Byte-locked semantic artifacts (unchanged)

Identical to `QWEN35_4B_PRODUCTION_SCALE_TRANSFER_FREEZE.md`: training
`1274c0e7…a37dd3`, promotion `df696dd9…468113`, long `9cb00100…0aa6fc`, with
canonical JSON values `dd1cac7a…0ddfc`, `a1d48c79…c15b23`, `e307e076…20b76cc`.
Tokenizer-specific materialization must be re-audited after UI import and
must fail closed if any completion or ordered action pair is lost.

## UI and lineage boundary

Identical to the predecessor freeze: workspace and all imports through the
visible UI (eight promotion descriptors via **Save as separate challenge**
first, then 24 training descriptors via **Save for practice**), Practice
started exactly once, no resume or prior adapter from any campaign including
the failed four-layer attempt, long tasks and H1R2 imported only after
product promotion. Development PDF, sealed S1/H2, retired PE07, and
challenge 46 remain closed. No SIMPLE, MEDIUM, or DEEP run during curriculum
iteration.

## Decision rule

The nine-item qualification rule is inherited without relaxation. Any
resource stop, refused promotion, non-finite tensor, missing target,
promotion error, H1R2 error, long-gate error, retention regression, or fresh
reload mismatch retires this candidate and blocks the exact GovMachine rerun.
