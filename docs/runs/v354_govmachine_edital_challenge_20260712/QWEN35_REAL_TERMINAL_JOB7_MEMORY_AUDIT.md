# Qwen3.5 real-terminal Job 7 memory audit

Date: 2026-07-14  
Scope: development-only GovMachine SIMPLE trajectory; no sealed edital access and no exact GovMachine harness run.

## Outcome

Job 7 was started once through the visible Learning Factory Practice UI. The
frozen baseline completed, but the first training update crossed the configured
17 GiB physical-footprint ceiling. The watchdog terminated the worker with exit
70 at 17.2 GiB. No candidate adapter was registered or promoted; adapter 4
remained the champion.

This was a bounded failure, but it disproved the assumption that raising the
training context from 1,152 to 2,048 tokens was an acceptable fix for the long
terminal answer.

## Root cause

The completion-preserving row contained:

- 61,892 tokens before compaction;
- 2,045 tokens after compaction;
- 1,061 prompt tokens;
- 984 supervised completion tokens, preserved byte-for-byte.

The long row was selected first by the deterministic upstream batch permutation.
The upstream `CacheDataset.itemlen()` sees the unprocessed JSON record before it
sees token lengths, so the expected token-length sort did not protect this run.

Bounded one-update probes isolated the memory curve:

| Active trainable LoRA layers | Sequence limit | Result |
|---:|---:|---|
| 4 | 1,024 | 13.793 GB MLX peak, but zero supervised tokens because the answer was truncated |
| 4 | 1,344 | watchdog stop at 17.3 GiB physical footprint |
| 2 | 1,344 | 14.146 GB MLX peak |
| 1 | 1,344 | 5.291 GB MLX peak |

The 1,024-token result is not a valid solution: the trainer reported `loss=nan`,
`Trained Tokens 0`. The complete answer itself needs 984 tokens.

## Generic repair

Two domain-independent changes were made:

1. If a checked completion still cannot fit after schema and text compaction,
   the MLX preprocessor drops only tool choices that do not occur in the
   surviving checked trajectory. Called tools, tool results, and the final
   completion remain unchanged.
2. Incremental MLX training can keep every resumed LoRA layer active while
   updating only a configured number of tail layers. After training, unchanged
   parent tensors are copied into the child artifact so the child remains a
   complete standalone adapter.

For this row, the repaired representation is exactly 1,344 tokens:

- prompt: 360 tokens;
- completion: 984 tokens;
- unused tool choices dropped: 15;
- messages dropped: 0.

The exact one-update preflight with four active parent layers and one trainable
tail layer produced:

- finite loss: 2.218;
- trained completion tokens: 984;
- MLX peak: 5.295 GB;
- updated tensors: 14;
- preserved parent tensors: 62;
- complete child tensors: 62.

The output retained the full parent tensor set because the 14 updated tensor
names replace their parent values.

## Verification

Focused suite after the repair: 110 passed.

Artifact hashes at Job 8 start:

- learned-stop config: `bd8417c9ae165a71f1892f9e5e29f29dc6f7cb4738b2e08e342463e96eca8aa8`
- bounded-serving config: `f8cd6521e56339a73677277c5bcaf936e9e213347aaad5d216f595912d193973`
- trainer: `54b0669a29c88f12f3ceb398a271f6a9042365ad2ebfb6c9707f5ba69322e9fa`
- MLX runner: `eb6c06fcf75038e66304c759c6891e48aef31b81ebb1cdba8912af1dbd192159`
- one-update child weights: `ae4a108aae5af1c5be6873cc1e34002059d1512bf002eb364f8d0f18680596e8`
- one-update preprocessed row: `a44739b36f1c1636126f06b940cc0336b3276b70a53f0d1596398353babef3d1`
- one-update preprocess audit: `a89190a41ab6ba59593e1e779a45490c2e1142b3cfa449e256d49446a7bd674e`

Job 8 was then started once through the visible Practice UI at
2026-07-14 14:44:44 UTC. Its gate outcome is intentionally not recorded here;
this document freezes the Job 7 diagnosis and the preflight evidence only.
