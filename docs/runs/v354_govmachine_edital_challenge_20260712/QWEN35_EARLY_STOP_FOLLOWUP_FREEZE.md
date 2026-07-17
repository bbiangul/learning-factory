# Qwen 3.5 early-stop follow-up freeze

Frozen: 2026-07-13 (America/Sao_Paulo), before the follow-up model run.

## Status and hypothesis

This is a separately labeled exploratory follow-up, not a rescue or
reinterpretation of the failed job-5 campaign. Job 5 remains rolled back under
its original 41 tasks and original scorers.

The follow-up hypothesis comes from the completed non-promotable checkpoint
curve: update 16 improved whole system 0.408537→0.432927, weights only
0.223577→0.266260, inner checks 29→35, and preserved ordinary retention 12/12.
Its one automated failure was a literal-keyword false negative on a manually
correct answer. Later updates introduced real regressions. Therefore the new
hypothesis is that a generic, preregistered 16-update ceiling can preserve the
early capability gain on a fresh independent promotion split.

## Frozen artifacts

- model: `mlx-community/Qwen3.5-4B-MLX-4bit` at the already recorded revision;
- config: `configs/govmachine_challenge_qwen35_early_stop.yaml`, SHA-256
  `65f85346abc50dc30da66702634329d165d977c7d0639162f93167251248905a`;
- initial isolated database:
  `backbone_campaign_qwen35_early_stop/learning_factory.db`, SHA-256
  `66c7b5c3322dcfde30ae442cb5c59b1731cef1bb72e80c9deea164caf965a2c4`;
- fresh promotion tasks: `qwen35_early_stop_followup_tasks.json`, SHA-256
  `530f28369bfa74ad48a440ae058f7046b2710303d24838b51d966127a8c755ae`.

The database has one pack, 147 approved examples, 70 existing inner checks,
21 new locked promotion tasks, zero adapters, zero jobs, and empty score
history. `PRAGMA integrity_check` is `ok`.

## Independent split

The old 41 development tasks were removed only from this isolated derivative
and remain immutable in the closed job-5 database and audit. They are not
edited or reused to grant promotion authority.

The 21 new questions were written and hashed before the follow-up run. Twelve
are paraphrased procurement-analysis principles. Nine are structurally graded
native next-action trajectories over previously unseen identifiers and values:
procurement document tools, litigation files, clinical dataset records, and
engineering drawing sheets. No question, expected argument, file name, or
line range comes from either sealed edital. The cross-domain tasks specifically
test that the learned workflow is not an edital-only hardcoded policy.

## Frozen training and safety policy

- start exactly once through the visible Learning Factory **Start practice**
  control;
- deterministic fresh-bounded selection of 64 approved rows;
- rank 8, four LoRA layers, completion-only loss, learning rate `1e-5`;
- 1,152-token completion-preserving preprocessing;
- at most **16 optimizer updates**, regardless of the two-epoch upper bound;
- compilation disabled, 17 GiB macOS physical-footprint watchdog;
- finite-weight validation before registration/evaluation;
- aggregate score gates, whole/weights non-regression, catastrophic per-task
  guard, inner checks, and 12 ordinary-retention probes unchanged.

The update ceiling is generic configuration with default zero (unlimited). It
contains no model, domain, prompt, tool, or answer logic. Focused trainer/API/
evaluator tests pass (54 tests).

## Decision rule

The follow-up passes only if the normal controller marks its candidate
`deployed`. No task rubric may be changed after the run begins and no manual
override may convert a rollback into a promotion.

If deployed, the raw 21-task outputs and the old 41-task diagnostic surface
must be manually audited before the exact GovMachine development-PDF harness
is authorized. A rejected candidate must not run that harness. The second
sealed edital remains unread in all cases.
