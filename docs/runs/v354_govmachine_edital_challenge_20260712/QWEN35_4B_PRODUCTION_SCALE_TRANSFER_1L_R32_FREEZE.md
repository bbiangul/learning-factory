# Qwen 3.5 4B production-scale transfer (one tail layer, rank 32) freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before database creation, UI import,
baseline evaluation, or training.

## Question

Does doubling adapter rank close the remaining exact-fidelity gap that left
the rank-16 one-layer champion at 4/8 promotion
(`QWEN35_4B_PRODUCTION_SCALE_TRANSFER_1L_RESULT.md`)? The rank-16 adapter
fully transferred the action policy (4/4 next-action tasks exact) and moved
three of four unseen-schema final packets from 0.0 to ~0.45 partial credit;
the residual failures are exact nested-schema rendering and one leftover
premature tool call. Rank is the only capacity axis under the 18 GiB guard:
two or more trainable layers exceed 23 GiB, while rank 32 at one layer
measured a 10.8 GiB probe footprint.

## Frozen intervention

Identical to `QWEN35_4B_PRODUCTION_SCALE_TRANSFER_1L_FREEZE.md` except
`lora_r: 32` and a new lineage:

- clean base: `mlx-community/Qwen3.5-4B-MLX-4bit`, revision
  `32f3e8ecf65426fc3306969496342d504bfa13f3`, model config SHA-256
  `f3efc81b…ddbc6eaaa`;
- new empty database and registry ending in
  `backbone_campaign_qwen35_4b_production_scale_transfer_1l_r32`;
- one tail layer, rank 32, two epochs, 48 updates, lr `1e-5`,
  completion-only loss, 4,096-token ceiling, 18 GiB fail-closed guard;
- service context 32,768 tokens, 4-bit KV cache after 16,384.

Config:
`configs/govmachine_challenge_qwen35_4b_production_scale_transfer_1l_r32.yaml`

Config SHA-256:
`3e4a5d402ab38ada301281c9865b503db9b1a1c74349636cc155a0d35b1fe3c0`

The database did not exist at freeze time. No tensor, output, or failure
trace from the rank-16 champion or any earlier campaign enters this lineage.

## Byte-locked semantic artifacts, UI boundary, decision rule

All identical to `QWEN35_4B_PRODUCTION_SCALE_TRANSFER_1L_FREEZE.md`: same
three descriptor files and hashes, UI-only imports in the frozen order, one
visible Practice start, H1R2 and long gate only after promotion, development
PDF and sealed sources closed, nine-item qualification rule unrelaxed.

## Pre-registered interpretation

- 8/8 both lanes: proceed down the frozen gate ladder (H1R2, long finals,
  fresh reload, retention, lineage audit) toward the single GovMachine
  SIMPLE diagnostic.
- Improvement short of 8/8 with the same partial-fidelity signature: rank is
  exhausted; the next freeze must change curriculum design (for example
  explicit output-specification-copy pairs and answer-now-after-sufficiency
  pairs), not capacity.
- Zero or negative delta versus the rank-16 result: rank 32 overfits this
  corpus at 48 updates; same conclusion, curriculum next.
