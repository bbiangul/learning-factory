# Practice round 16 audit — third exact transfer, rejected for interference

## Intervention

- Round 16 resumed accepted champion adapter 10.
- The unchanged least-attempted scheduler selected the only four pending
  examples with one attempt: 123, 126, 127, and 130.
- Sixty evenly spaced champion-lineage examples were replayed, for 64 rows, 128
  updates, and 12 deferred pending examples.
- Learning rate: `2e-6`; maximum length: 16,384; two epochs;
  completion-only masking enabled.
- Loss: 0.186 at update 64 and 0.097 at update 128.
- Throughput at update 128: 0.318 updates/s and 15.467 tokens/s.
- Trained tokens: 6,234; peak memory: 42.884 GB.
- Train JSONL SHA-256:
  `b04284e9d6148fcf787f99fc59e794de7a7cac517932ceb7a441ef9ac44be6fc`.
- Candidate adapter SHA-256:
  `780a55f41defba10d7649d66f2e57c987312ee304c870fa402a125660ed2eb5e`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.422395 | 0.426829 | +0.004435 | 3 / 5 | fail |
| Weights only | 0.349224 | 0.363821 | +0.014597 | 5 / 5 | fail |
| Inner checks | 40 | 39 | -1 | — | fail |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

Both aggregates rose, but neither matched per-task gate had more wins than
losses, and one inner check regressed. The candidate was rolled back and
adapter 10 remains deployed.

## Locked long-context results

- Task 40 again improved from repeated `search` (0.0) to valid `read_lines` on
  unseen `eval-long-nu` (0.5), but selected lines 13–15 rather than 699–710.
- Task 41 again produced the exact call on unseen `eval-long-psi`, lines
  1320–1334 (1.0).

All three disjoint two-long/two-final cohorts in rounds 14–16 independently
learned the exact fresh task-41 transition. This is repeatable transfer across
every partition, not a single cohort accident.

## Regression diagnosis and next control

Task 32 again changed from a strong final contract JSON (0.8182) to an
unnecessary search (0.0). Whole-system tasks 5, 8, 16, and 20 also regressed.
The recurring stop-vs-continue interference survived all three balanced
four-example partitions, so merely rotating the bounded cohort is exhausted as
an explanation or repair.

The accepted champion lineage contains 111 represented examples, but rounds
14–16 replay only 60 evenly spaced rows. The next generic stability control is
full accepted-lineage rehearsal while keeping the new cohort bounded at four.
This changes no lesson, task, prompt, expected answer, inference route, domain
logic, or gate. A negative replay count is introduced as a generic
configuration sentinel for "all accepted history"; the selector still caps it
mechanically to the available lineage.

## Conclusion

The learning claim is now stronger than the deployment result: the tiny core
reliably acquires the locked unseen long-context action, while its current
rehearsal budget cannot preserve all prior behavior. The rollback gate prevents
that partial learning from becoming a product regression. Full-lineage replay
is the next controlled, domain-agnostic intervention. No exact GovMachine run or
sealed-edital access is justified on rejected adapter 16.
