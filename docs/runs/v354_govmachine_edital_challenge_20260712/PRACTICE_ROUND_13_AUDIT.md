# Practice round 13 audit — bounded cohort, rejected narrowly

## Intervention

- Round 13 resumed accepted champion adapter 10.
- The new bounded selector chose unseen examples 117–120 and 60 evenly spaced
  examples from the champion lineage: 64 rows, 128 updates, and 12 deferred
  unseen examples.
- Learning rate: `2e-6`; maximum length: 16,384; two epochs;
  completion-only masking enabled.
- All 64 rendered rows fit the cap. Token counts ranged from 50 to 16,075; only
  four rows were long production-shaped trajectories.
- Loss: 0.221 at update 64 and 0.120 at update 128.
- Throughput at update 128: 0.187 updates/s and 8.611 tokens/s.
- Peak memory: 49.535 GB.
- Train JSONL SHA-256:
  `4a1d81be503d6f26c6714140c9eaafad2c108cca8fa68a2d799afa58e456c558`.
- Candidate adapter SHA-256:
  `1fcd46ed43363bdb904d40593ccedddb74f6ed4616ea8908c07c479af28dd642`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.422395 | 0.414634 | -0.007761 | 4 / 4 | fail |
| Weights only | 0.349224 | 0.380081 | +0.030857 | 7 / 3 | pass |
| Inner checks | 40 | 41 | +1 | — | pass |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

Both loss fractions were below 10%, and the weights-only lane made a genuine
closed-book gain. Promotion still failed correctly because the whole assistant
regressed. A stronger adapter hidden behind a weaker end-to-end result is not a
valid product improvement.

## Locked long-context results

- Task 40 improved from repeated `search` (0.0) to a valid `read_lines` call
  preserving unseen document `eval-long-nu`, but copied lines 13–15 instead of
  699–710 (0.5).
- Task 41 stayed on a repeated `search` against `eval-long-psi/odl` (0.0). Its
  range-copy examples 121–126 were deliberately deferred by the four-example
  cohort bound.

Round 13 therefore reproduced round 11's broad long-context transition without
earning exact range selection.

## Regression diagnosis

The largest whole-system loss was task 32, which changed from a nearly complete
contract JSON (0.8182) to another `search` (0.0). Tasks 5, 8, and 15 also lost
0.5, 0.25, and 0.3333 respectively. Improvements on tasks 12, 13, 20, and 40
almost compensated for them.

The bounded cohort fixed round 12's catastrophic tool-format failure: tasks
30, 34, 38, and 39 remained exact, task 36 remained 0.9167, and no empty-name
tool-call collapse occurred. The remaining problem is curriculum balance, not
serialization or global instability.

## Conclusion

Bounding unseen examples and increasing replay is a material stability gain:
round 12 fell by 0.2537 whole-system points, whereas round 13 fell by only
0.0078 while improving weights-only by 0.0309. It is still not deployable.

A FIFO bound would retry examples 117–120 forever after every rollback. The
next generic refinement should prefer least-attempted examples absent from the
champion and sample evenly within an equal-attempt bucket. This rotates pending
owner-approved lessons without inspecting their content, expected output,
domain, filename, or locked challenge. No second sealed edital is read or used.
