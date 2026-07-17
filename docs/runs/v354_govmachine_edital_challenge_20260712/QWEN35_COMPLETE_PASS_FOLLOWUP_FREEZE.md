# Qwen 3.5 complete-pass follow-up freeze

Frozen: 2026-07-13 (America/Sao_Paulo), before any model evaluation or training
against this follow-up split.

## Status and hypothesis

This is a new exploratory campaign, not a reinterpretation or rescue of either
closed Qwen run. The 128-iteration job and the first 16-iteration follow-up both
remain rolled back.

The first early-stop follow-up selected 64 examples but configured only 16
single-row MLX iterations. Inspection of the installed `mlx-lm` loader confirms
that an iteration consumes one shuffled batch, so no more than 16 row
presentations occurred. The controller nevertheless recorded all 64 selected
IDs as trained lineage. That experiment therefore tested a deterministic
partial epoch, not one pass over a 64-example curriculum.

The preregistered hypothesis here is narrower: selecting 16 structurally
balanced examples and running exactly 16 single-row iterations gives every
selected row one presentation while preserving the same low-memory early-stop
budget. This may generalize better than allowing the loader's first 16 members
of a shuffled 64-row set to determine the effective curriculum.

## Frozen artifacts

- model: `mlx-community/Qwen3.5-4B-MLX-4bit` at the already recorded revision;
- config: `configs/govmachine_challenge_qwen35_complete_pass.yaml`, SHA-256
  `31226fa489c3fa8c233f2c8f8800aaabe3fd2ce96c82e40e1bcc17c260514b97`;
- initial isolated database:
  `backbone_campaign_qwen35_complete_pass/learning_factory.db`, SHA-256
  `48345416f4a289b1ab0d787f4fea4c3e4cc4b9d922beed1e40008509136464b6`;
- fresh promotion tasks: `qwen35_complete_pass_followup_tasks.json`, SHA-256
  `4d60eea598e4889047df2e3e0cd29d6b2eca653efa8b2ef91c6fc17f5304b47e`.

The database has one pack, 147 approved examples, 70 existing inner checks, 20
new locked promotion tasks, zero adapters, zero jobs, and empty score history.
`PRAGMA integrity_check` is `ok`.

## Frozen curriculum selection

The generic structural selector deterministically chooses IDs:

`[1, 11, 21, 31, 40, 50, 60, 70, 71, 72, 101, 130, 144, 148, 151, 152]`

Their structure is eight plain corrections, two initial tool calls, two
continuation tool calls, and four final answers after tools. The selector uses
only row IDs and message/tool structure. It does not inspect prompt content,
answers, domain labels, or evaluation results. The selected surface spans
grounded document analysis plus unseen research-dataset and engineering-drawing
tool workflows.

## Independent promotion split

The 20 questions were written and hashed before the run. Ten are plain
source-discipline and decision questions; ten are mechanically graded native
tool trajectories using previously unseen function names, identifiers, and
values across contracting, litigation, research-data, and engineering tasks.

Plain tasks use preregistered `keyword_groups`, where each semantic concept has
multiple acceptable surface forms. This new generic rubric form is covered by
tests and leaves all old frozen rubrics and scores unchanged. Tool calls and
JSON finals remain structurally graded.

No question, answer, tool identifier, file name, or source range comes from a
sealed edital. The prior 41-task and 21-task surfaces are not used for promotion
authority in this run.

## Frozen training and safety policy

- start exactly once through the visible Learning Factory **Start practice**
  control;
- 16 selected rows and exactly 16 single-row iterations: one complete pass;
- rank 8, four LoRA layers, completion-only loss, learning rate `1e-5`;
- 1,152-token completion-preserving preprocessing;
- compilation disabled and a 17 GiB macOS physical-footprint watchdog;
- finite-weight validation before registration and evaluation;
- unchanged whole/weights aggregate gates, catastrophic per-task guard, 70
  inner checks, and 12 ordinary-retention probes.

A new generic trainer invariant rejects any bounded MLX configuration whose
iteration ceiling is smaller than its training-row count, because partial-epoch
row provenance is not yet tracked. The focused trainer/API/evaluator suite
passes 57 tests.

## Decision rule

The candidate passes only if the normal controller marks it `deployed`. No
rubric may be changed after the run begins, and no manual or external judge may
override a rollback. A deployed candidate must then survive manual output audit
before the exact GovMachine development-PDF harness is authorized. A rejected
candidate must not run that harness. The second sealed edital remains unread.
