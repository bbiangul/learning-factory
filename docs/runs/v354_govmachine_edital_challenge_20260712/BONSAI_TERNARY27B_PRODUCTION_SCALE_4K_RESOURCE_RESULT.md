# Bonsai Ternary-27B production-scale 4k resource result

Completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

The separately frozen 4,096-token successor also failed closed at the unchanged
18 GiB memory boundary. The Learning Factory guard reported a 19.1 GiB macOS
physical footprint and terminated the worker with status 70 before its first
reportable optimizer step. The visible Practice receipt said:

```text
Practice reached this computer’s safety memory limit and stopped. Nothing was changed.
```

Job 1 is `failed` at progress 0.34. No adapter tensor, optimizer checkpoint,
adapter registry row, or champion exists. This run is resource evidence only;
it provides no candidate-quality evidence.

## Preserved evidence

- checkpointed database: one pack, 24 active training rows, eight locked GDPval
  tasks, zero adapters, and one failed job;
- database integrity: `ok`;
- database SHA-256:
  `29046fcff15ef49be25600ae4e0bee3a3dfd8dcad647545bc808d7de2666f68f`;
- material trainer JSONL SHA-256:
  `95462c1c93c59737d1221c80a3cc14ff84eb32af5961c036570302d1c37c3933`;
- preprocessing audit SHA-256:
  `191a8579e8559e9e607a9dc163aa9605866e48ce42b1e9e8777a66b7b60fe0a0`.

The preprocessor retained all 24 frozen targets, every seven-to-nine-call
assistant/tool pair, and all 18 offered tools. Twelve next-action rows were
unchanged and twelve final-answer rows were completion-preservingly compacted;
the maximum prepared sequence was 2,903 tokens. The failure therefore cannot
be attributed to a missing completion or malformed materialized curriculum.

## Three-window interpretation and binding decision

The same 27B backbone, rank-8 one-layer LoRA, batch size one, gradient
checkpointing, frozen corpus, and 18 GiB guard failed at all three independently
frozen windows:

| configured window | maximum prepared row | guard observation | result |
|---:|---:|---:|---|
| 8,192 | below 8,192 | 18.3 GiB | failed closed |
| 6,144 | 6,002 | 18.9 GiB | failed closed |
| 4,096 | 2,903 | 19.1 GiB | failed closed |

The non-monotonic guard samples do not prove that sequence length is ignored.
They show that, at this operating point, model/optimizer state, Metal residency,
and allocator variability dominate enough that context compaction cannot make
the run safe. The earlier 73-118 GB retention bug did not recur: each worker
was stopped near the configured 18 GiB boundary, and the UI left no candidate
behind.

Per the 4k freeze, do not raise the limit, shrink the already compacted
curriculum again, or retry any of these databases. Production-scale
long-trajectory work must move to a smaller or different trainable backbone
while keeping the semantic corpus and gates byte-identical.
