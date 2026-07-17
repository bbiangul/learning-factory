# Qwen 3.5 bounded-synthesis UI campaign freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before importing any campaign row into
the Learning Factory.

## Motivation

The first exact GovMachine SIMPLE run made 24 consecutive tool calls and timed
out while starting round 25, with no structured output. The corrective target
is generic: after requested facts have been retrieved from authoritative tool
results, stop retrieving and emit the requested structured answer.

This campaign does not contain edital facts, GovMachine prompts, or GovMachine
tool names. It is not permitted to encode the development edital's answer.

## Frozen authoring artifact

- file: `qwen35_bounded_synthesis_ui_campaign.json`;
- SHA-256:
  `3c2cd892f70ecde9ad65c6e2875d432cb2b76c7f04f4cbe49bd95e996d8161f9`;
- approved training trajectories: 8;
- locked evaluation-only trajectories: 8;
- distinct training tool names: 24;
- distinct challenge tool names: 24;
- overlap between training and challenge tool names: 0;
- overlap between all 48 campaign tool names and existing database tool names:
  0;
- duplicate first-user prompts: 0;
- all 16 targets: parseable JSON objects in a final assistant content turn.

The training domains are cold storage, clinical scheduling, astronomy, rail
maintenance, oceanography, semiconductor fabrication, energy metering, and
food safety. The held-out challenge domains are aviation, hydrology, museum
conservation, battery testing, network operations, agronomy, geology, and
pharmaceutical shipping.

All traces offer three native tools and contain completed evidence retrieval.
The supervised or expected next action is a final JSON object, not another tool
call. Values and source references differ per trace and must be copied from the
preceding tool result.

## Pre-import state

- champion: adapter 1, `pack1-adapter1`;
- whole-system score: 0.579166666666667;
- weights-only score: 0.5625;
- training examples: 16;
- locked tasks: 20;
- adapters/jobs: 1/1;
- checkpointed DB SHA-256:
  `0d061d7e008d80104b1161f5eaddb1221bbb95f065fe92a21a3e8a99c358b634`;
- empty WAL SHA-256:
  `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

The existing champion was trained on a mixture that includes development
edital trajectories. Therefore, a later rerun on that same development PDF is
a development regression check, never evidence of unseen-edital transfer. The
fresh cross-domain challenges below are the precondition for spending another
exact harness run; a separate sealed edital remains necessary for the final
generalization claim.

## UI-only procedure

Using the visible **Practice → Import a checked tool sequence** form:

1. import all eight `challenges` with **Save as separate challenge**;
2. import all eight `training` rows with **Save for practice**;
3. inspect the UI receipts and database counts;
4. click **Start practice** exactly once;
5. wait for the normal controller gate; do not manually promote an adapter.

No hidden training endpoint, direct database insertion, command-line trainer,
or post-hoc task edit is allowed. The authored JSON file may only be used as the
text pasted into the visible UI form.

## Stronger readiness rule

Controller deployment is necessary but not sufficient. Both whole-system and
weights-only lanes must improve with no old-task regression, all inner checks
must be preserved, and ordinary retention must remain 12/12.

For the eight fresh final-synthesis challenges, both lanes must:

- return a final assistant content response rather than a tool call on at least
  7/8 tasks;
- score exactly 1.0 on at least 5/8 tasks;
- span at least five held-out domains among the exact successes;
- contain no malformed JSON or invented tool name on any task.

The previously demonstrated exact action gains on tasks 13, 17, and 19 must
remain. Improvement on prior final-answer tasks 12, 16, and 20 is supporting
evidence but is not substituted for the fresh challenges.

If this rule fails, do not rerun GovMachine. Diagnose the candidate and create a
new model-unexposed split before another UI practice. If it passes, freeze the
new champion and serving artifacts before one tagged SIMPLE development rerun.
MEDIUM, DEEP, the retired PE07 edital, and the second sealed edital remain
blocked.
