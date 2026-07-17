# Bonsai Ternary-27B production-scale 6k resource result

Completed: 2026-07-15 (America/Sao_Paulo).

The separately frozen 6,144-token successor also failed closed at the unchanged
18 GiB memory boundary. The runner reported a peak physical footprint of 18.9
GiB before its first reportable optimizer step and exited with status 70. The
visible UI again said that Practice reached the computer's safety limit and
nothing changed.

No adapter tensor, registry row, or champion exists. The checkpointed database
contains 24 training rows, eight locked tasks, zero adapters, and one failed
job; integrity and foreign keys are valid.

- database SHA-256:
  `c9156cc4ad5791347b569438c4e6b6cab06cc009a3007e55c9fde3da3035ac77`;
- material JSONL SHA-256:
  `5e057e9c8c6b9e64190b81a297b230ed8741faf75d7e4a6a7ad7984e82509daf`;
- preprocessing audit SHA-256:
  `58b11be416dc6c4c6100f9112acb4c3df762025ea1cddc1c462950844e972e3e`.

The 6k preprocessor shortened 12 long rows to at most 6,002 tokens, retained
all assistant/tool pairs, and preserved every supervised completion. Because
the activation footprint still exceeded the safety boundary, this
configuration is retired and its database will not be retried.
