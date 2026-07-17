# Qwen 3.5 real-terminal job 6 audit

Completed: 2026-07-14 (America/Sao_Paulo).

## Verdict

**Stopped safely before training; no candidate exists.** The visible UI launched
job 6 once and preserved champion adapter 4. The run exposed two generic
large-answer workflow defects before either could be mistaken for learning:

1. the UI challenge importer froze a 980-token JSON target with a 512-token
   generation ceiling, making an exact pass impossible;
2. one new lesson plus pending/replay rows and structural balancing expanded to
   36 training rows, but the frozen 32-update ceiling correctly refused to stop
   before one complete dataset pass.

No optimizer update ran, no `pack1-adapter5` directory was created, and no
adapter registry row was added. The retired PE07 source, the second sealed
edital, MEDIUM, DEEP, and the exact GovMachine harness were not accessed.

## UI behavior

The UI correctly remained responsive and reported:

> Practice stopped because of an internal error. Nothing was changed.

“Nothing was changed” is accurate, but “internal error” is too vague for a
nontechnical owner. The error mapper now explains a safe-batch-limit stop in
plain language. More importantly, the controller now deterministically shrinks
optional replay—not verified new lessons—when structural balancing alone would
push a batch above the frozen MLX update ceiling.

## Frozen job evidence

- job: 6;
- created: `2026-07-14 14:06:27` UTC;
- failed: `2026-07-14 14:15:36` UTC;
- final progress: 0.34, immediately before trainer execution;
- failure: 32 single-row updates were insufficient for 36 selected rows;
- champion before/after: adapter 4;
- training subprocesses: none;
- candidate adapters: none.

The run spent most of its time measuring the previous champion on locked tasks,
including the real 64k-token state. Its failure was therefore a preflight
safety refusal, not a memory crash or partially written model.

## Invalid challenge handling

Challenge 45 remains locked and auditable. Before administrative invalidation:

- prompt SHA-256:
  `5cab148ef2acee394369fc63d7115a39b29e455831d91da3af728c295d4858ac`;
- reference-deliverable SHA-256:
  `1908295d7a051c1181b5f611470a2bec18a47165596ba606f9084c6cdee0e63b`;
- original rubric SHA-256:
  `365ac8c937181ddef2425188e6d3edde74345d1ac58a3824d84973ca0e79d5eb`;
- target characters: 3,191;
- Qwen target tokens: 980;
- frozen maximum generation tokens: 512.

Because this is mathematical impossibility rather than model failure, the row
was not deleted and its prompt/reference were not edited. Its rubric was marked
`invalidated=true` with the reason recorded in the database. The generic grader
now preserves but excludes explicitly invalidated locked tasks from the fitness
denominator.

Challenge 46 was then saved anew through the visible UI from the byte-identical
payload. Its prompt and reference hashes match challenge 45 exactly, while the
repaired importer assigned a tokenizer-derived 1,044-token ceiling. It is
locked, active, and was created at `2026-07-14 14:18:26` UTC.

## Repairs

- challenge generation budgets are derived from the checked target using the
  active tokenizer plus a 64-token protocol margin;
- targets exceeding the configured model maximum are rejected before lock;
- the UI receipt displays the resulting output budget;
- explicitly invalidated locked records remain in the database but are skipped;
- optional replay is reduced deterministically when action balancing would
  exceed the update ceiling;
- this campaign now admits one new row and eight replay rows per attempt;
- 108 focused tests pass.

The next attempt must restart the service with these repairs, re-evaluate active
challenge 46, train only example 177 plus the bounded replay cohort, and still
pass every existing promotion and retention guard. Even a successful result is
development evidence only until a source-audited capture passes and the sealed
edital remains untouched for final generalization.
