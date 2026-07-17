# Qwen 3.5 4B production-scale transfer (4 layers, rank 16) resource result

Completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

The four-layer rank-16 Qwen 3.5 4B campaign failed closed at the unchanged
18 GiB memory boundary. The MLX guard reported an 18.1 GiB physical footprint
before the first reportable optimizer step and terminated the worker with
status 70. Job 1 is `failed` at progress 0.34. No adapter tensor, adapter
registry row, or champion exists. This run is resource evidence only. Per the
frozen decision rule, the four-layer configuration is retired.

Everything before training was clean: workspace creation, eight locked
separate challenges, and 24 practice sequences all imported through the
visible UI and re-verified byte-exact against the frozen descriptor files;
Practice was started exactly once from the visible UI; production on 8742
stayed healthy.

## Preserved evidence

- checkpointed database (one pack, 24 active training rows, eight locked
  GDPval tasks, zero adapters, one failed job), SHA-256
  `e9ae94869821c1e020e7bd728be84a60ef786e2c3faf49debd5251d544e53e06`;
- database integrity: `ok`;
- job failure record: `job1_train_failure.json`, SHA-256
  `74861133f3185b1851728b8d48df40a7a0b7bd48f12829f4af7d74a6a597581c`;
- material trainer JSONL SHA-256:
  `95462c1c93c59737d1221c80a3cc14ff84eb32af5961c036570302d1c37c3933` —
  byte-identical to the 27B production-scale materialization, confirming the
  deterministic tokenizer-independent preprocessor;
- preprocessing audit SHA-256:
  `191a8579e8559e9e607a9dc163aa9605866e48ce42b1e9e8777a66b7b60fe0a0`:
  24 rows retained, 12 compacted, zero dropped messages or tools, maximum
  prepared sequence 2,903 tokens under the 4,096 ceiling;
- prohibited-content scan of the trainer JSONL: zero hits.

## Mechanism-only footprint bisection

A scratchpad probe (two iterations per point, no campaign database or
registry touched, no gate content produced) isolated the resource cliff on
this backbone at these sequence lengths:

| trainable layers | rank | outcome |
|---:|---:|---|
| 4 | 16 | 23.1 GiB footprint, guard stop |
| 2 | 16 | 23.5 GiB footprint, guard stop |
| 1 | 16 | trains; MLX peak 8.66 GB, 10.9 GiB footprint |

The cliff sits between one and two trainable layers, not at rank or data
size; gradient checkpointing was enabled throughout, and the materialized
data is identical in all rows. With one tail layer the first probe iterations
already show train loss 0.63 on the frozen corpus, versus 0.88 at the same
point for Ternary-Bonsai-4B, so the clean Qwen backbone starts far closer to
the target behavior.

## Binding next step

The next admissible configuration is a separately frozen one-tail-layer
rank-16 campaign on the same byte-locked artifacts
(`QWEN35_4B_PRODUCTION_SCALE_TRANSFER_1L_FREEZE.md`): a new empty database,
UI-only imports, one visible Practice start, and the unrelaxed nine-item
qualification rule. Do not raise the 18 GiB limit and do not shrink the
frozen corpus.
