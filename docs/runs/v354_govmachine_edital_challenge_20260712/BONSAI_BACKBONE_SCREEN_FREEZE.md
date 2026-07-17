# Prism Bonsai backbone compatibility and screen freeze

Frozen on 2026-07-14 after Qwen Round 15 was refused and before downloading or
running a Bonsai weight file.

## Question

Can Prism ML's very-low-bit Qwen-derived models provide a stronger cognitive
core than the accepted Qwen3.5-4B/Gemma backbones while still supporting the
actual Learning Factory requirement: finite local LoRA updates that survive a
fresh-process reload and improve unseen checks?

Raw benchmark strength or internet replay alone is not a learning result.

## Frozen candidates

| role | model | revision | format |
|---|---|---|---|
| binary quality candidate | `prism-ml/Bonsai-27B-mlx-1bit` | `ef22f239c670078e1507f9769bcaa66657332b96` | MLX affine binary g128 |
| preferred laptop candidate | `prism-ml/Ternary-Bonsai-27B-mlx-2bit` | `70f75f3ad081ab840a42f3304c02c27e7f89bfb7` | stock MLX ternary packed as 2-bit g128 |
| binary trainability proxy | `prism-ml/Bonsai-4B-mlx-1bit` | `3d25c52f7fa171affb188e27796be61be3df52db` | same 1-bit MLX mechanism |
| ternary trainability proxy | `prism-ml/Ternary-Bonsai-4B-mlx-2bit` | `e1374ad6bf9b1b56afd743936b8faa33c409a75f` | same stock 2-bit MLX mechanism |

Config SHA-256 values in table order:

1. `cbda96bcc09d6c3333810093d20b394cd15393eee3cd5be22da1f87d1720eee7`;
2. `4204f24e0c84754a59c5fbbc9af2458916916bf9301dbf14be31ef6db41f0f82`;
3. `ad6f27e1b36ce0ebe010f223363f545292452f253e81e599d028dc2020d7d5cd`;
4. `31c96581fb61c36d15de81e6ae07aca41a0822c5dc43f1b832006985f7ea2aac`.

The 4B models are mechanism probes, not substitutes for measuring 27B answer
quality. No result may combine a 4B trainability claim with a 27B quality score
and call the 27B model trainable.

## Known compatibility boundary

The project's stock MLX 0.32.0 rejects `bits=1`; its supported affine widths
are 2, 3, 4, 5, 6, and 8. Prism documents that binary MLX support is pending
upstream and currently requires its `PrismML-Eng/mlx` `prism` branch. That fork
must be built in a separate environment and may not replace or mutate the
project `.venv`.

The ternary 2-bit pack is supported by stock MLX. Static load compatibility is
not enough: each family must pass its own train/save/reload probe before it can
enter a Learning Factory campaign.

## Frozen ladder

1. **Metadata and runtime preflight.** Record model revision, quantization,
   weight size, runtime version, and whether the unmodified project runtime can
   load it.
2. **4B mechanism probe.** On one generic synthetic JSON lesson, run a bounded
   completion-only LoRA update with compilation disabled, rank 4, one tail
   layer, maximum 512 tokens, and at most 8 optimizer updates. Require finite
   loss, finite nonzero adapter tensors, peak physical footprint below 12 GiB,
   and successful fresh-process reload. The binary and ternary probes are
   independent.
3. **27B inference smoke.** Only a family whose runtime loads reliably may run
   a fixed generic instruction/tool/schema smoke. Record exact raw output,
   latency, and peak footprint.
4. **Read-only locked screen.** A viable 27B candidate is evaluated without an
   adapter on the current 50 locked development tasks and 12 ordinary
   retention probes. For a fair current comparison, the Qwen3.5-4B base is
   rerun on the same snapshot. The database is read only.
5. **Isolated learning campaign.** Only a 27B model that passes its own
   train/save/reload probe and materially improves the base screen may receive
   a fresh database copy and a separately frozen UI-started curriculum run.

The 27B model must itself pass step 2 before step 5. The 4B proxy exists to
avoid an expensive incompatible 27B training attempt.

## Frozen evidence surface

- Read-only database:
  `backbone_campaign_qwen35_tool_policy_independent/learning_factory.db`.
- Database SHA-256 at freeze:
  `16e85830da33bedc633cb8fbbed035c297d245e3292b7e384e6ddbe3c1c62257`.
- Current screen implementation SHA-256:
  `2ce68182d6b5ac2ab4efb3a967c96b9c274a8007725da9d20269465bd94647e8`.
- Current guarded trainer implementation SHA-256:
  `eb6c06fcf75038e66304c759c6891e48aef31b81ebb1cdba8912af1dbd192159`.

Before any 27B weight was downloaded or run, the screen received one generic
resource-only amendment: optional `--memory-limit-gib` configuration now uses
the same compile-disable, MLX allocator limit, cache limit, and independent
physical-footprint watchdog as training. It does not inspect a task, answer,
model identity, or score. Amended screen SHA-256:
`a8fbd75d71bb60ad04e7724e16e33309677baf5fc5418b5716ffe18bb40546cb`.

H1 tasks 47-52 are already adaptive development evidence. They may diagnose a
candidate but cannot become training data or be represented as a clean final
generalization estimate. Candidate selection above was made from runtime
compatibility and the externally published release, not from H1 answers.

## Fail-closed rules

- A load-only or benchmark-only model does not qualify as a cognitive core.
- Non-finite loss or weights, reload mismatch, missing gradient support,
  memory-guard exit, or required mutation of the production environment closes
  that route until a new intervention is frozen.
- A stronger base does not replace the accepted Qwen adapter.
- No exact GovMachine SIMPLE run occurs during this screen.
- MEDIUM and DEEP remain downstream of SIMPLE.
- H2 and the sealed final edital remain unopened.
- The retired PE07 and withdrawn PE17/challenge-46 material remain excluded
  from new training.
