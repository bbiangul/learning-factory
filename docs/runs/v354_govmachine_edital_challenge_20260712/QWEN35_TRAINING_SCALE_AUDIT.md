# Qwen 3.5 training-time LoRA scale audit

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

Training-time LoRA scale 8 is rejected. It improves the frozen whole-system
surface but substantially weakens weights-only behavior and learns no held-out
native-tool action. The exact GovMachine harness remains unauthorized.

## Frozen result

| Measurement | Baseline | Scale 8 candidate | Gate |
|---|---:|---:|---|
| Whole system | 0.641667 | 0.691667 | 3 wins / 1 loss, pass |
| Weights only | 0.675000 | 0.608333 | 0 / 3, fail |
| Inner checks | 29 | 33 | improved |
| General retention | 12/12 | 12/12 | preserved |

Whole-system changes are task 5 at -0.333333, task 7 at +0.666667, and tasks 8
and 9 at +0.333333 each. Weights-only losses are tasks 6 and 7 at -0.333333
and task 9 at -0.666667. Task 9 triggers the catastrophic guard. None of tasks
11 through 20, the native-tool locked surface, changes.

The controller records `rolled_back`. The visible UI reports **Done — new
version weakened some checks; previous version kept**.

## Comparison with scale 16

The rejected scale-16 complete-pass adapter scored 0.658333 whole system and
0.658333 weights only with inner checks at 35. Scale 8 raises the whole-system
score to 0.691667, but lowers weights only to 0.608333 and inner checks to 33.
It also loses the scale-16 engineering tool-action improvement.

Lower training scale therefore does not act as a preservation constraint. It
widens the difference between retrieval/scaffolding-assisted behavior and what
the adapter weights can do alone.

## Answer-level and evaluator audit

Some frozen keyword losses remain surface-sensitive. For example, the
weights-only task 6 answer still gives the correct no-minimum-headcount result,
and task 9 still identifies the duplicate identifier assigned to two titles.
Task 7, however, genuinely omits the explicit no-Markdown and no-surrounding-
prose constraints required by the reference.

A read-only diagnostic using the new opt-in concept matcher changes the
whole-system comparison to 0.691667→0.725000 with one win and no losses. It
changes weights only to 0.708333→0.675000 with losses on tasks 7 and 9. The
weights gate still fails. This diagnostic has no promotion authority and does
not rewrite the frozen result.

## Resource and artifacts

All 16 selected rows received one presentation. Training loss ended at 2.067.
Peak MLX memory was 15.710 GiB, below the 17 GiB watchdog. LoRA scale does not
materially reduce long-sequence activation memory.

- adapter SHA-256:
  `c837583915a24d3a88effc28689d00665f56232c99e9dd34dc305787192cd573`;
- preprocessing SHA-256:
  `173bec67a7e696733e99fce2cc5317dce207df229286f095961a91a5d2673578`;
- rendered training data SHA-256:
  `f2510a50275298a6cef67923afe91a96a543c516e030d240db6fa588e75d07bf`;
- MLX training config SHA-256:
  `4a157614a93708a945f49b4e312ea6c9cc780cf5f14817c27226b01ece9808b8`.

No GLM call, edital analysis, sealed-data access, or exact GovMachine
SIMPLE/MEDIUM/DEEP run occurred.
