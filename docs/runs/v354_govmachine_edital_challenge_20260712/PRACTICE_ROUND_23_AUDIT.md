# Practice round 23 audit — learned composition exposes aggregate gate defect

## Verified intervention

- The service was cleanly restarted with `incremental_max_new_examples: 8`.
- Registered lineage verified new IDs 118, 123, 126, 131, and 133–136 before
  any score was interpreted.
- The old cohort contained three long `read_lines` targets and one final JSON
  target. The four short rows were the cross-domain source-fidelity corrections.
- Sixty accepted-lineage rows were replayed and structural balancing added 15
  final-action copies.
- Artifact: 83 rows and 166 updates, two epochs, `2e-6`, completion-only loss,
  and a 16,384-token cap.
- Train JSONL SHA-256:
  `f433d081403e90559579488216b7fb54fdd8fc98529056b800bf616179c3f903`.
- Candidate adapter SHA-256:
  `2ad6a0b32b1012c96a1dbd2110f2ab32aab2830aadcd88dc51cbece39b9d9ad0`.

## Original gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Matched-task gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.434590 | 0.439024 | +0.004435 | 4 / 5 | fail |
| Weights only | 0.349224 | 0.392276 | +0.043052 | 8 / 4 | pass |
| Inner checks | 41 | 42 | +1 | — | pass |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The pre-repair controller deployed adapter 23 because both aggregate lanes were
non-regressing and the weights-only matched-task gate passed. The whole-system
matched-task gate failed, but aggregate gains on tasks 13, 20, 40, and 41 were
allowed to compensate for five losses.

## Positive learned behavior

The combined curriculum achieved several independent transfers at once:

- locked task 41 became the exact unseen-document `read_lines` action (0→1);
- locked task 40 moved from repeated search to a valid read on the unseen
  document (0→0.5), though the range remained wrong;
- task 16 weights-only finally used the exact allowed enum `optional`
  (0.5→0.75);
- task 20 retained the adjustment-comparison method; and
- task 36 preserved its strong final JSON behavior (0.9167).

This is real learned composition across unrelated fidelity lessons, long tool
trajectories, and retained final-answer behavior. It is not safe deployment
evidence by itself.

## Catastrophic regressions hidden by the aggregate

- Whole-system task 32 fell 0.8182→0 by replacing a complete final extraction
  with another search.
- Weights-only task 32 fell 0.8182→0 in the same way.
- Weights-only task 23 fell 1.0→0.3333, replacing the correct first bundle call
  with an invalid `read_lines` action.
- Task 14 whole-system degraded to a one-word `No`, which is not auditable even
  though its score loss was smaller.

The UI initially reported “new version kept.” Manual completion review rejected
that interpretation before any GovMachine harness run.

## Generic gate repair and state correction

The factory now applies a content- and domain-blind catastrophic matched-task
regression guard to both whole-system and weights-only lanes. A candidate is
vetoed if any matched locked task drops by 0.5 or more. Small measured trade-offs
remain governed by the existing aggregate and win/loss gates; near-total loss of
one established capability can no longer be compensated by unrelated gains.

The guard flags exactly the three large drops above. Focused evaluator and
self-improvement tests pass 29/29, including an integration case where a strong
aggregate improvement destroys one task.

Because round 23 completed under the old in-memory controller, its raw job
result is preserved as evidence of the defect. Product state was corrected in a
transaction: adapter 23 is `rolled_back`, adapter 10 is restored as `champion`,
and the score-history decision records the safety re-audit. No exact GovMachine
harness was run and no sealed edital was accessed.
