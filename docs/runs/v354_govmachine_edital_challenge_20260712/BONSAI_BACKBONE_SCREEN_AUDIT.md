# Prism Bonsai backbone compatibility and screen audit

Completed on 2026-07-14 under `BONSAI_BACKBONE_SCREEN_FREEZE.md`.

## Verdict

Prism's ternary 27B model is a **better raw starting backbone** than the current
Qwen3.5-4B base on the frozen Learning Factory surface and it supports genuine
local LoRA train/save/reload. It therefore qualifies for one isolated,
UI-started learning campaign.

It does not replace the accepted learned Qwen champion. The raw ternary 27B
scores 0.388333 weights-only, while the Learning Factory's accepted Qwen4B
adapter scores 0.705 on the same current lane. The stronger raw model remains
at zero on all 16 newer long-stop tasks and all six H1 edital tasks.

The 1-bit binary model remains a secondary experiment. It is not a drop-in
Learning Factory backbone today because stock MLX rejects one-bit affine
quantization and Prism's fork could not be built without installing the Mac's
missing system-wide Metal Toolchain component. No system component was
silently installed, and binary LoRA trainability is not claimed.

No exact GovMachine SIMPLE/MEDIUM/DEEP run occurred. H2 and the sealed final
edital remain untouched.

## Runtime compatibility

Official release artifacts:

- binary 27B: `prism-ml/Bonsai-27B-mlx-1bit`, 5,129,115,752-byte MLX weight
  file, revision `ef22f239c670078e1507f9769bcaa66657332b96`;
- ternary 27B: `prism-ml/Ternary-Bonsai-27B-mlx-2bit`,
  8,490,785,104-byte MLX weight file, revision
  `70f75f3ad081ab840a42f3304c02c27e7f89bfb7`.

Prism describes the ternary operating point as its higher-quality laptop
default. Its demo documentation says MLX 2-bit runs on stock MLX, while MLX
1-bit requires the `PrismML-Eng/mlx` fork until upstream PR 3161 merges:

- <https://github.com/PrismML-Eng/Bonsai-demo>;
- <https://github.com/ml-explore/mlx/pull/3161>;
- <https://huggingface.co/prism-ml/Bonsai-27B-mlx-1bit>;
- <https://huggingface.co/prism-ml/Ternary-Bonsai-27B-mlx-2bit>.

The project runtime is MLX 0.32.0 and mlx-lm 0.31.3. A direct quantization
primitive probe accepted bits 2, 3, 4, 5, 6, and 8 and rejected bits 1 with
`The requested number of bits 1 is not supported`.

An isolated clone of Prism MLX at commit
`10b5fe43b94a4ed4eb941fb3b74723af7dfbe8b4` was attempted outside the project
virtual environment. Configuration succeeded, but Metal kernel compilation
stopped with Xcode's instruction to download the missing `MetalToolchain`
component. Prism publishes no prebuilt MLX wheel for this commit. This is an
environment/runtime blocker, not evidence that binary inference or LoRA is
mathematically impossible.

## Ternary train/save/reload probes

Both probes used one private arbitrary JSON lesson, completion-only loss, rank
4, one tail layer, eight updates, a 512-token cap, compilation disabled, and a
fail-closed memory watchdog. The lesson is only a mechanism check; it is not a
generalization benchmark.

| model | loss first → final | MLX peak | tensors / values | finite | fresh reload |
|---|---:|---:|---:|---|---|
| ternary 4B | 2.956 → 0.786 | 1.482 GB | 14 / 229,376 | yes | yes |
| ternary 27B | 2.390 → 0.272 | 8.256 GB | 14 / 434,176 | yes | yes |

Every 27B adapter value was nonzero and finite. A fresh-process reload changed
the previously unknown calibration answer to
`{"code":"mauve","decision":"hold"}`: it learned the decision and part of
the arbitrary code but not the full target `mauve-4821`. The 4B reload also
changed toward the lesson but became repetitive. These are honest partial-fit
results, not competence claims.

Adapter SHA-256 values:

- ternary 4B:
  `850205c6266920605a38227def8e58856b11d2b493175149a602809c76bc329b`;
- ternary 27B:
  `1f7744052314a4e84aeb115ffced628f7a531e6a60ccb42a058b321b017a90e3`.

## Ternary 27B inference smoke

On the M3 Max 48 GB host, a 129-token grounded edital-style prompt produced at
37.696 tokens/s with 8.374 GB MLX peak and 9.242 GB peak physical footprint.
The answer used the requested fields and source locators, but incorrectly
reported `R$ 0,00` as the estimated value even though the evidence said it was
a blank contract-template placeholder and no budget was found. The model is
structurally capable and materially fallible.

## Current locked-task comparison

Both base models ran without an adapter on the same read-only database snapshot,
50 active locked tasks, and 12 ordinary retention probes. Generation was
deterministic and both runs used the same 18 GiB resource guard.

| base backbone | weights-only | retention | elapsed |
|---|---:|---:|---:|
| Qwen3.5-4B MLX 4-bit | 0.320333 | 12/12 | 100.975 s |
| Ternary Bonsai 27B MLX 2-bit | **0.388333** | 12/12 | 461.576 s |

Ternary gains 0.068 absolute, or about 21% relative to the Qwen base. Across
individual tasks it has six wins, four losses, and 40 ties.

| frozen subgroup | Qwen base | ternary 27B |
|---|---:|---:|
| prose rules, tasks 1-8 | **0.427083** | 0.364583 |
| independent native-tool split, tasks 9-20 | 0.375000 | **0.708333** |
| owner native-tool split, tasks 21-28 | 1.000000 | 1.000000 |
| unseen long-stop split, tasks 29-44 | 0.000000 | 0.000000 |
| adaptive H1 edital split, tasks 47-52 | **0.016667** | 0.000000 |

The strongest evidence is native-tool behavior. Ternary exactly fixes tasks
13, 14, 17, and 19 with valid calls and arguments in the museum-provenance and
microgrid domains. It also improves prose tasks 4 and 7. It regresses prose
tasks 3, 6, and 8 and H1 item task 49. On every long-stop task 29-44 it emits a
well-formed offered search call instead of the required list or final action;
the zero is a policy error, not a parser/runtime failure.

Screen artifacts:

- `qwen35_4b_current_locked.json`, SHA-256
  `991caf24ac8a12a6f011992da6b514b56c6a537751d38827b82f92d953faf138`;
- `ternary_27b_current_locked.json`, SHA-256
  `9cfdd634de315a3dc32b4b0dfb6fa342e28b2aa91b917811caed13e72912c893`.

## Interpretation for the cognitive-core thesis

The ternary 27B is a credible learning-factory backbone because it is stronger
before training, handles native tools substantially better, fits comfortably
on this Mac, and accepts finite LoRA updates in the unchanged stock runtime.
Its disadvantages are also concrete: the current locked screen is 4.57 times
slower, raw prose/H1 behavior is not better, and its untrained stop policy is
still zero across 16 tasks.

Most importantly, model size alone has not beaten the learned specialist. The
accepted 4B adapter's 0.705 weights-only score remains 0.316667 above the raw
27B. That is positive evidence for the project's central idea: accumulated,
gated user-specific learning can outweigh a much larger raw backbone on the
user's actual work distribution.

The next admissible step is one isolated ternary-27B UI campaign using only the
already approved, domain-neutral tool-policy lineage and the unchanged locked
surface. Promotion may establish learned policy transfer; it will not authorize
the GovMachine harness unless the separate H1 edital gate later passes.
