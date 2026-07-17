# Qwen 3.5 learned-stop job 4 audit

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

**Real learned generalization, correctly rolled back for one premature stop.**
Adapter 3 converted seven previously failing fresh long-loop states into exact
final answers and was exact on all eight fresh challenges. It also repaired one
older action. It prematurely finalized one older one-result continuation task,
so the catastrophic per-task guard refused deployment and adapter 1 remained
champion.

The visible UI reported:

> Done — new version weakened some checks; previous version kept

## Training and resources

- job: 4, started once through the visible UI;
- training mode: incremental from champion adapter 1;
- rows: 32 total = 8 new + 16 replay + 8 structural balancing copies;
- updates: 32;
- losses at 8/16/24/32: 0.917 / 0.915 / 1.197 / 1.136;
- MLX peak: 15.686 GB, below the 17 GB ceiling;
- trainable parameters: 2.029M / 4,205.750M (0.048%);
- adapter SHA-256:
  `073cc40eb3dca3fe815d9d595a84294692be5e9f345f7702603d8e79f66a44b4`;
- train JSONL SHA-256:
  `038dbb34b8f7e86f7142fe047e5647b54742bff5c0f780ab8215432f803e5a83`;
- preprocess SHA-256:
  `8c70aa7a408eaefd161869e840e3010bc9b9a812e75c7bbe35d9f1cf95218fb7`.

The completion-preserving preprocessor changed 10/32 rows. All prepared rows
fit 1,152 tokens; maximum original/prepared lengths were 3,603/1,147 tokens.

## Gate measurements

| measurement | champion baseline | adapter 3 | result |
|---|---:|---:|---|
| whole-system | 0.557870 | 0.752315 | aggregate pass |
| weights-only composition | 0.525463 | 0.719907 | aggregate pass |
| wins / losses | — | 8 / 1 | positive mean, 2.78% loss fraction |
| inner | 29 | 29 | preserved |
| general retention | 11/12 | 11/12 | no adapter loss, but frozen 12/12 unmet |

Fresh challenge behavior:

- baseline: task 29 exact; tasks 30–36 issued another low-value search;
- candidate: tasks 29–36 all exact JSON finals;
- genuine fresh gains: 7/8;
- candidate final success: 8/8;
- distractor substitutions: 0;
- each candidate final was produced by `learned_tool_stop` followed by clean-base
  no-tools synthesis; adapter prose never escaped.

This exceeds the preregistered fresh gates of at least five gains and seven
successful finals. The result spans dam instrumentation, rare-book
conservation, electrolysis, satellite operations, seed genomics, tunnel
ventilation, and vaccine distribution with no training tool-name overlap.

## Exact regression

Task 19 is a one-result continuation state. A search returned event `evt-5Q` and
the expected next action was `read_dispatch_event`. Adapter 3 instead signaled
stop; the clean base accurately summarized the search result but did not execute
the required read. Score fell 1.0 -> 0.0 in both lanes. This is a true policy
regression, not a scorer defect.

Task 18 moved in the opposite direction: baseline prematurely stopped after the
catalog, while adapter 3 emitted the exact required `search_dispatch_events`
call, improving 0.0 -> 1.0.

## Retention diagnosis

Both lanes failed only `What is 7 + 8?`. With 4-bit KV quantization active from
token zero, the clean base chose an unusually verbose counting path and hit the
fixed 128-token cap after reaching 12, before printing 15. This was identical in
baseline and candidate and therefore was not forgetting. Delaying KV
quantization until 32,768 cached tokens restores the established short-prompt
completion, including 15, within the same 128-token budget.

## Safe repair

The regression supports one structural constraint: a learned stop requires at
least two prior assistant tool calls. One result often identifies the next
record to read; long-loop challenges have twelve prior calls and remain
eligible. The rule contains no prompt text, tool name, domain, entity, answer,
or task ID.

An offline replay using the rejected adapter 3 under that repaired boundary
returned the exact task-19 `read_dispatch_event` call. This is diagnostic only;
adapter 3 remains rolled back and cannot be resurrected.
