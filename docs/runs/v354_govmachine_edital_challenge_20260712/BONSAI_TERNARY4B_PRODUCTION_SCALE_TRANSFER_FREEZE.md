# Bonsai Ternary-4B production-scale transfer campaign freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before database creation, UI import,
baseline evaluation, or training.

## Question

Can the same domain-independent production-scale curriculum that exceeded the
resource envelope of Ternary Bonsai 27B teach bounded retrieval and structured
synthesis to a much smaller low-bit cognitive core, while retaining enough
generalization to qualify for the unchanged GovMachine SIMPLE harness?

This is a backbone/resource intervention, not a content intervention. The
semantic training, promotion, and long-gate descriptor bytes are unchanged.
No 27B adapter, output, failure trace, or development-document fact enters the
new lineage.

## Frozen intervention

- clean base: `prism-ml/Ternary-Bonsai-4B-mlx-2bit`;
- cached revision: `e1374ad6bf9b1b56afd743936b8faa33c409a75f`;
- model config SHA-256:
  `31c96581fb61c36d15de81e6ae07aca41a0822c5dc43f1b832006985f7ea2aac`;
- new empty database and adapter registry ending in
  `backbone_campaign_bonsai_ternary4b_production_scale_transfer_4k`;
- model-native service context: 32,768 tokens, with 4-bit KV cache after
  16,384 tokens;
- training: one tail layer, rank 8, one epoch, 24 updates, learning rate
  `1e-5`, completion-only loss, batch size one, gradient checkpointing, and a
  4,096-token ceiling;
- unchanged fail-closed 18 GiB macOS physical-footprint guard.

Config:
`configs/govmachine_challenge_bonsai_ternary4b_production_scale_transfer_4k.yaml`

Config SHA-256:
`1258d79abb02e66670a0ecfc263690da525c085666b6be9f361995c44ef16cd1`

The database did not exist at freeze time.

## Why this low-bit branch is admissible

The true 1-bit Prism format is not supported by the project's stock MLX
runtime; loading it still requires Prism's fork and a system Metal Toolchain
component that is not installed. It therefore cannot yet satisfy the project's
train/save/fresh-reload requirement. This 2-bit 4B revision uses stock MLX and
already passed an isolated finite LoRA/save/reload probe: loss 2.956 to 0.786,
1.482 GB MLX peak, 14 finite adapter tensors, and a successful fresh reload.
That probe established mechanism only and supplies no task answer or weight to
this campaign.

## Byte-locked semantic artifacts

- training, 24 UI practice sequences:
  `bonsai_production_scale_training.json`, SHA-256
  `1274c0e755552aa421d9c4ad5095747661beb694a1d84f01cfe916f327a37dd3`;
- promotion, eight UI separate challenges:
  `bonsai_production_scale_promotion_gate.json`, SHA-256
  `df696dd9fadc07cd8d139be30b60531813f2bf8a70074b39e4735ea764468113`;
- long scale, two evaluation-only sequences:
  `bonsai_production_scale_long_gate.json`, SHA-256
  `9cb0010033fe1dd934fa277e5d0238f887916f0cdef837ad0b319145bf0aa6fc`.

Their canonical JSON SHA-256 values remain respectively
`dd1cac7a9c50b7f13eefa4fad29cc895a5c23d35fc4027a92b0cdbbc8dc0ddfc`,
`a1d48c797d472d394593ecc74ee2f3795e09e0db7b12e0976def52661fc15b23`,
and `e307e07603b8061f416930907e3624f984428d2e0e818711b18e1a56820b76cc`.
The three files have disjoint namespaces and zero prohibited-content matches.

At 4,096 training tokens, the previously audited materialization retains all
24 supervised targets, every seven-to-nine-call assistant/tool pair, and every
offered tool. Its maximum prepared sequence is 2,903 tokens. Tokenizer-specific
materialization must be re-audited after UI import and must fail closed if any
completion or ordered action pair is lost.

## UI and lineage boundary

1. Create the workspace and import all eight promotion descriptors through the
   visible **Save as separate challenge** action.
2. Import all 24 training descriptors through visible **Save for practice**.
3. Start Practice exactly once from the visible UI.
4. Do not resume, merge, replay, or initialize from any earlier adapter.
5. Do not import the two long tasks or H1R2 until product promotion succeeds.

The development PE17 PDF remains diagnostic-only and may not be used for new
training. Sealed S1/H2, retired PE07, and withdrawn challenge 46 remain closed.
No exact SIMPLE, MEDIUM, or DEEP run is authorized during curriculum iteration.

## Decision rule

The nine-item qualification rule in
`BONSAI_TERNARY27B_PRODUCTION_SCALE_TRANSFER_FREEZE.md` is inherited without
relaxation: UI promotion; 8/8 promotion in whole-system and weights-only lanes;
8/8 H1R2; 2/2 no-extra-call long finals with the frozen time limits; fresh
process reproduction; 12/12 ordinary retention; clean content/lineage and
database integrity; and training below the 18 GiB guard with production 8742
healthy.

Any resource stop, refused promotion, non-finite tensor, missing target,
promotion error, H1R2 error, long-gate error, retention regression, or fresh
reload mismatch retires this candidate and blocks the exact GovMachine rerun.
If the 4B ternary branch fails, its outputs remain evaluation-only; the next
admissible architecture comparison is a separately frozen clean Qwen3.5-4B run
on the same byte-locked semantic artifacts.
