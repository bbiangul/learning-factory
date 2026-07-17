# Practice round 5 audit — first complete six-state trajectory set

## Decision

**Rolled back.** Adapter 5 improved average challenge coverage, but did not pass
the complete promotion gate. Champion 3 remains deployed. The second sealed
edital was not opened, extracted, or evaluated.

## Training integrity

- 70 emitted rows: 64 checked correction pairs and six native trajectories.
- Native trajectory lengths: 2, 4, 6, 8, 10 and 12 messages.
- Two epochs, 140 optimizer steps, learning rate 1e-5.
- Loss: 2.888 at step 70 to 1.113 at step 140.
- Peak memory: 8.017 GB.
- Dataset SHA-256: `ef6d0829846fff9ad1ecf6c36b814cdced7c5d7d51278a7935660651f110f8c1`.
- Adapter SHA-256: `bdaabe345e97c3befae12bf1ebca066bf0f4a6cce9c7205a250fbbb5ddccdf7c`.

This is the first valid execution of the originally frozen six-state
intervention. The round-4 input-only dedup defect did not recur.

## Gate result

| Measure | Champion 3 baseline | Adapter 5 candidate |
|---|---:|---:|
| Whole-system mean | 0.264881 | 0.309524 |
| Weights-only mean | 0.181548 | 0.202381 |
| Inner checks passed | 36 | 32 |
| General retention | 11/12 | 11/12 |

Whole-system had 8 wins and 2 losses across 28 tasks (mean delta +0.044643,
median 0). Weights-only had 6 wins and 5 losses (mean delta +0.020833, median
0). The positive averages are real, but neither lane passed the pre-existing
positive-median rule and the inner suite regressed by four checks. Rollback was
therefore mandatory.

## Measurement defect revealed

Tasks 25–28 were authored in the UI as ordinary separate challenge questions.
That surface stores only one flattened text prompt. It does not replay the
OpenAI-compatible `messages` and offered `tools` that define a native next-tool
decision. Consequently, it graded legacy text envelopes such as
`<tool_call>{...}</tool_call>` and could not measure whether the adapter emitted
an executable offered `search` or `read_lines` call.

This mismatch invalidates tasks 25–28 as evidence about native trajectory
learning (they remain valid text-format checks). It does not invalidate the
rollback, because the inner suite also regressed.

The product now has a separate, evaluation-only native trajectory challenge
path. It stores context messages, offered tool schemas, and the expected final
assistant action in the locked rubric; the gate invokes `generate_chat` with
those exact inputs. Tool name and JSON arguments are graded structurally, while
JSON final answers are graded by expected leaf values. The UI presents two
explicit choices from the same checked JSON: **Save for practice** or **Save as
separate challenge**. Tests verify that challenge traces never enter adapter
training data.
