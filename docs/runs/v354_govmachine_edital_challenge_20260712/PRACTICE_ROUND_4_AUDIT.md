# Practice round 4 audit — incomplete trajectory ablation

## Decision

**Rolled back.** Adapter 4 was not promoted and the sealed second edital was not
opened, extracted, or evaluated.

## Intended intervention

The round was intended to train the cumulative 64 checked prompt/completion
examples plus six checked, native OpenAI-compatible tool trajectories entered
through the Learning Factory UI. The trajectories cover successive GovMachine
states from bundle discovery through search, bounded reading, continued search,
and a schema-shaped final answer.

## Defect discovered

The pre-training duplicate cleanup grouped every example only by its legacy
`input` column. All six trajectories intentionally share the same initial user
request but have different preceding tool results and different correct next
actions in `messages_json`. Cleanup therefore deleted trajectory examples 65–69
and retained only example 70, the final-answer state.

The actual adapter-4 training set was consequently 65 examples: the 64 legacy
corrections and only the final trajectory. Its 130 optimizer steps are a valid
ablation of the final state, not a test of trajectory learning.

The cleanup key is now state-aware: native trajectories are grouped by their
complete `messages_json`; legacy pairs remain grouped by `input`. A regression
test covers preservation of distinct states and removal of exact duplicates.

## Gate result

| Measure | Champion 3 baseline | Adapter 4 candidate |
|---|---:|---:|
| Whole-system mean | 0.264881 | 0.244048 |
| Weights-only mean | 0.181548 | 0.151786 |
| Inner checks passed | 36 | 30 |
| General retention | 11/12 | 11/12 |

The whole-system gate had 1 win and 3 losses across 28 locked tasks; its mean
delta was -0.020833. Weights-only had 1 win and 4 losses, mean delta -0.029762.
There were no new general-retention regressions, but both domain lanes and the
inner suite declined, so rollback was mandatory.

## Fresh trajectory observations

The four pre-frozen trajectory challenges showed exactly what the incomplete
intervention should predict:

- payment-after-index called `get_bundle_index` again instead of `search`;
- bounded reading selected `read_lines` but used the wrong argument names;
- missing guarantee evidence read an old range instead of continuing with a
  guarantee search;
- the supplied-evidence final response contained guarantee and payment fields
  but omitted reajuste, subcontracting, and term fields.

This round is retained as negative evidence. It cannot support a learning claim,
and none of its inspected challenges may be relabelled as sealed evidence.
