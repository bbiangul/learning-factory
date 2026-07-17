# Qwen 3.5 4B production-scale transfer campaign freeze

Frozen: 2026-07-15 (America/Sao_Paulo), before database creation, UI import,
baseline evaluation, or training.

## Question

Does the domain-independent production-scale curriculum teach bounded
retrieval and structured synthesis to the strongest previously screened 4B
backbone, `mlx-community/Qwen3.5-4B-MLX-4bit`, where the 2-bit ternary
backbones could not be trained (27B: 18 GiB resource stops) or did not move
(Ternary-4B: promotion 3/8 → 3/8 with zero deltas)?

This is the architecture comparison pre-authorized by
`BONSAI_TERNARY4B_PRODUCTION_SCALE_TRANSFER_FREEZE.md`: "the next admissible
architecture comparison is a separately frozen clean Qwen3.5-4B run on the
same byte-locked semantic artifacts." The semantic training, promotion, and
long-gate descriptor bytes are unchanged. No ternary adapter, output, failure
trace, or development-document fact enters the new lineage.

Qwen 3.5 4B is also the backbone whose captured production failure this
curriculum addresses: the long-context termination diagnostic proved its
SIMPLE timeout was a decision-policy failure (an unbounded `search` loop with
complete evidence in context), not context loss.

## Frozen intervention

- clean base: `mlx-community/Qwen3.5-4B-MLX-4bit`;
- cached revision: `32f3e8ecf65426fc3306969496342d504bfa13f3`;
- model config SHA-256:
  `f3efc81b2ea8d96a45301037d3ccccbcccdef44a961845c87f286aaddbc6eaaa`;
- new empty database and adapter registry ending in
  `backbone_campaign_qwen35_4b_production_scale_transfer_4k`;
- service context: 32,768 tokens with 4-bit KV cache after 16,384 tokens —
  the same envelope as the ternary campaigns, so the long gate exercises the
  same beyond-window regime;
- training: four layers, rank 16, two epochs, 48 updates, learning rate
  `1e-5`, completion-only loss, batch size one, gradient checkpointing, and a
  4,096-token ceiling;
- unchanged fail-closed 18 GiB macOS physical-footprint guard.

Config:
`configs/govmachine_challenge_qwen35_4b_production_scale_transfer_4k.yaml`

Config SHA-256:
`14f82ab44a789eada2cd92a24b608713368fefa0375c4fe84e77718fb5f47603`

The database did not exist at freeze time.

## Why this adapter capacity is admissible

The rank/layer/epoch choice is backbone-specific resource policy, not a
semantic change. The only prior campaign that measurably moved this exact
backbone through the merit gate used rank 16, two epochs, and completion-only
loss (`QWEN35_BACKBONE_CAMPAIGN_FREEZE.md`); the ternary-4B refusal showed
that one tail layer at rank 8 for 24 updates is below the capacity needed to
move an action policy at all. Four layers, rank 16, 48 updates stays a small
fraction of prior successful budgets while remaining clearly inside the
18 GiB guard on a 2.3 GB 4-bit backbone.

## Byte-locked semantic artifacts (unchanged)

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

Tokenizer-specific materialization must be re-audited after UI import with
Qwen's tokenizer and must fail closed if any completion or ordered action
pair is lost at the 4,096-token ceiling.

## UI and lineage boundary

1. Create the workspace and import all eight promotion descriptors through the
   visible **Save as separate challenge** action.
2. Import all 24 training descriptors through visible **Save for practice**.
3. Start Practice exactly once from the visible UI.
4. Do not resume, merge, replay, or initialize from any earlier adapter,
   including every prior Qwen 3.5 campaign adapter and the rolled-back
   ternary-4B tensors.
5. Do not import the two long tasks or H1R2 until product promotion succeeds.

The development PE17 PDF remains diagnostic-only and may not be used for new
training. Sealed S1/H2, retired PE07, and withdrawn challenge 46 remain
closed. No exact SIMPLE, MEDIUM, or DEEP run is authorized during curriculum
iteration.

## Decision rule

The nine-item qualification rule in
`BONSAI_TERNARY27B_PRODUCTION_SCALE_TRANSFER_FREEZE.md` is inherited without
relaxation: UI promotion; 8/8 promotion in whole-system and weights-only
lanes; 8/8 H1R2; 2/2 no-extra-call long finals with the frozen time limits;
fresh process reproduction; 12/12 ordinary retention; clean content/lineage
and database integrity; and training below the 18 GiB guard with production
8742 healthy.

Any resource stop, refused promotion, non-finite tensor, missing target,
promotion error, H1R2 error, long-gate error, retention regression, or fresh
reload mismatch retires this candidate and blocks the exact GovMachine rerun.
If this backbone also fails, the production-scale corpus itself — not the
backbone class — becomes the primary suspect, and the next freeze must revisit
curriculum design rather than swap architectures again.
