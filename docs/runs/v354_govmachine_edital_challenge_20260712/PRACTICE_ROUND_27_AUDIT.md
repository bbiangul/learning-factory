# Practice round 27 audit — first action protected, repeated finals destabilize sufficiency

## Verified intervention

- The server was restarted with the new structural tool-stage balancer active.
- Immutable-ID sampling selected exactly IDs 137, 139, 141, 143, 146, 148,
  150, and 152 as frozen.
- The cohort contained four initial calls, one continuation call, two finals,
  and one plain correction. Stage balance repeated continuation row 146 three
  times; local action balance repeated final rows six times; global action
  balance added 13 more final repetitions.
- Artifact: 90 rows, 180 updates, two epochs, `2e-6`, completion-only loss,
  16,384-token cap, continued from adapter 10.
- Train JSONL SHA-256:
  `b8bdfcb69cd2eb13673ff7fcaf289cdf3db821ee76e67e6396f0846d80083685`.
- Candidate adapter SHA-256:
  `5dc1004dd5a2404e5c9113d9f913befae4f6c50f5b431c9647731933becade22`.

## Evaluation result

| Lane | Baseline | Candidate | Delta | Wins / losses | Matched-task gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.436622 | 0.391907 | -0.044715 | 1 / 7 | fail |
| Weights only | 0.349224 | 0.326866 | -0.022358 | 4 / 8 | fail |
| Inner checks | 42 | 38 | -4 | — | fail |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The catastrophic guard vetoed whole-system tasks 31 and 35 and weights-only
tasks 25, 31, and 35. Adapter 27 was rolled back; adapter 10 remains champion.

## What the balancer fixed

Task 23 stayed exactly correct at 1.0 in both lanes and emitted
`get_bundle_index({})`. This removes the catastrophic first-action regression
seen in rounds 24 and 26. Task 32 also preserved its 0.8182 JSON behavior in both
lanes. These results validate the structural distinction itself.

## Why the candidate remained unsafe

The sequential local passes expanded eight unique new rows into 17 local rows
before global replay balance. Six local copies were JSON finals. The resulting
candidate answered prematurely after insufficient evidence on tasks 31 and 35,
turning valid search actions into incomplete final JSON. Task 25 produced an
unoffered continuation tool and fell 0.5→0 weights-only. Task 36 retained JSON
but lost one schema field, 0.9167→0.8333.

The problem has shifted from missing state supervision to update magnitude and
class repetition. Another large state-balanced update at `2e-6` is not justified.
The deterministic selector's next cohort is the complementary half of IDs
137–152 and is naturally close to balanced, requiring only one local initial
copy. One final stabilization attempt will halve the learning rate while keeping
all gates fixed. Failure ends this Gemma-4 adapter branch on the development
surface rather than tuning indefinitely toward locked tasks.

## Sealed-test and UX state

No exact GovMachine harness was run and the second sealed edital remains unread.
The UI kept adapter 10 and its deployed 44%/37% headline throughout.
