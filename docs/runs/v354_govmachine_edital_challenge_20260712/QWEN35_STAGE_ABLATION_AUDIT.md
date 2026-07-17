# Qwen 3.5 plain-vs-tool stage ablation audit

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

Neither isolated subset is safe. Plain corrections alone and native-tool
trajectories alone both fail the unchanged weights-only non-regression gate.
The mixed adapter's failures therefore cannot be attributed only to combining
the two objectives in one update.

The tool-only run improves inner checks from 29 to 33, but does not improve any
of the ten held-out native-tool tasks. The useful unseen engineering tool action
previously observed for the full mixed adapter is absent. No ablation adapter is
eligible for a fresh promotion split or the exact GovMachine harness.

## Results

| Run | Peak memory | Whole system | Whole gate | Weights only | Weights gate | Inner | Retention |
|---|---:|---:|---|---:|---|---:|---:|
| Baseline | — | 0.641667 | — | 0.675000 | — | 29 | 12/12 |
| Plain only | 3.525 GiB | 0.641667 | 1 win / 1 loss, fail | 0.625000 | 0 / 3, fail | 32 | 12/12 |
| Tool only | 15.678 GiB | 0.658333 | 1 / 0, pass | 0.641667 | 1 / 3, fail | 33 | 12/12 |

The plain-only whole-system changes are task 5 at -0.333333 and task 8 at
+0.333333. Its weights-only losses are tasks 5, 6, and 9 at -0.333333 each.

The tool-only whole-system change is task 1 at +0.333333. Its weights-only
changes are task 2 at +0.333333 and tasks 6, 7, and 9 at -0.333333 each. Tasks
11 through 20, the native-tool half of the locked surface, are unchanged.

Both visible UI runs ended with **Done — new version weakened some checks;
previous version kept**. Both diagnostic databases record `rolled_back`, and
all 12 general-retention checks remain passed.

## Answer-level audit

The score losses are real under the frozen gates, but they are not all factual
failures. Several changed answers retain the correct conclusion and lose a
keyword group through paraphrase:

- tool-only task 6 still says that the planning illustration creates no minimum
  headcount and that binding terms govern;
- tool-only task 7 still requires a single schema-conforming JSON object, but
  omits the explicit phrases about Markdown and surrounding prose;
- tool-only task 9 still identifies a duplicate identifier assigned to two
  titles, but does not explicitly call it an internal source conflict.

This exposes two independent weaknesses. The update geometry changes unrelated
wording after only eight examples, while the exact keyword-group evaluator can
turn a semantically acceptable paraphrase into a one-third score loss. The
promotion guard correctly refuses such uncertainty, but these scores alone must
not be presented as proof of factual forgetting.

## Memory finding

The previous 73/118 GiB runaway does not recur. Both runs stay below the frozen
17 GiB watchdog. The large difference between plain-only (3.525 GiB) and
tool-only (15.678 GiB) tracks sequence structure: native-tool rows contain long
multi-message contexts, while the plain rows are short. This is bounded input
length cost, not the earlier allocation-retention bug.

## Reproducibility artifacts

- plain adapter SHA-256:
  `1e35921bfa51a1d48f98451ac9c4e40f25c682afed8b7d030705843ae552e42b`;
- plain preprocessing SHA-256:
  `2229c40f172dafd546f8c2101d9ab7d17fbaab24f0207ab9c3c88288f38b5e65`;
- tool adapter SHA-256:
  `b1eee227a350c5de4133ee4e337d084f8384fd36283a98db32049f1e3fc60f9a`;
- tool preprocessing SHA-256:
  `33bec8fcd3de1229a8425dcc5ab83ab81832bdfdba4f4bf2e6c996f3ccf3bc17`.

The frozen subset IDs, starting databases, configurations, and protocol are in
`QWEN35_STAGE_ABLATION_FREEZE.md`.

## Consequence for the next experiment

Do not continue by adding more mixed examples or by tuning a global LoRA
strength. The next development step should improve the measurement and
preservation mechanism before more expensive training:

1. add semantic, structured assertions for source-discipline tasks so harmless
   paraphrases are distinguished from factual regressions;
2. add a behavior-preservation objective or replay set covering the locked
   source-discipline principles during optimization;
3. rerun a preregistered development split and require actual held-out tool
   action transfer before exposing a fresh promotion split.

No edital was read, no GLM call was made, and no exact GovMachine
SIMPLE/MEDIUM/DEEP analysis was authorized or run.
