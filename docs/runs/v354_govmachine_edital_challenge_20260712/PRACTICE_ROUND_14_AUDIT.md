# Practice round 14 audit — long-context breakthrough, rejected for regressions

## Intervention

- Round 14 resumed accepted champion adapter 10.
- The generic least-attempted scheduler selected examples 121, 125, 128, and
  132. It used only immutable example IDs and rejected-lineage attempt counts.
- The resulting composition happened to be two long-context exact-range
  trajectories and two compact evidence-to-contract-JSON anchors. Sixty
  evenly spaced champion-lineage examples were replayed, for 64 rows, 128
  updates, and 12 deferred examples.
- Learning rate: `2e-6`; maximum length: 16,384; two epochs;
  completion-only masking enabled.
- Loss: 0.186 at update 64 and 0.095 at update 128.
- Throughput at update 128: 0.343 updates/s and 16.654 tokens/s.
- Peak memory: 42.491 GB.
- Train JSONL SHA-256:
  `debc177fbf838882d703a16b14e230e701f3263af0e90e6805d5fbdb21a0a9e6`.
- Candidate adapter SHA-256:
  `8ce621025435f411855c71093692db8bf2057393d9940b1482d43f788854eb55`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.422395 | 0.424797 | +0.002402 | 5 / 4 | aggregate pass |
| Weights only | 0.349224 | 0.359756 | +0.010532 | 6 / 5 | pass |
| Inner checks | 40 | 39 | -1 | — | fail |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

Both aggregate lanes improved and both per-task score gates passed. Promotion
still failed correctly because one inner check regressed. The candidate was
rolled back and adapter 10 remains deployed.

## Locked long-context results

- Task 40 improved from repeated `search` (0.0) to a valid `read_lines` call
  preserving unseen document `eval-long-nu` (0.5). It still copied line 13
  instead of the required range 699–710.
- Task 41 improved from repeated `search` (0.0) to the exact required call:
  `read_lines(doc_id="eval-long-psi", start_line=1320, end_line=1334)` (1.0).

This is the first candidate to solve a fresh locked production-shaped
long-context transition exactly. Task 41 was created before its training
examples, uses an unseen document identity and content, and remains absent from
adapter data. The result is evidence of learned range-copy behavior, not
memorization of that challenge. It is not deployment evidence because the
candidate failed the broader safety gate.

## Regression diagnosis

Tasks 32 and 36 were the material failures. Their strong final contract JSON
answers (0.8182 and 0.9167) became unnecessary `search` calls (both 0.0) in
whole-system and weights-only evaluation. Whole-system tasks 5 and 8 also lost
0.5 and 0.25. Gains on tasks 10, 13, 20, 40, and 41 narrowly outweighed those
losses at the aggregate level, but do not make the candidate safe.

The two compact final-JSON anchors in this cohort were insufficient to protect
the broader stop-and-answer behavior. The failure is behavioral interference:
the adapter learned when to continue with a tool but over-applied that action
to states where evidence was already sufficient.

## Conclusion

Round 14 materially validates the curriculum direction while also validating
the rollback mechanism. A tiny incremental cohort generalized an exact
long-context state transition to a locked unseen document, but the same update
caused cross-task interference and lost an inner check. The system therefore
learned a real ability and correctly refused to deploy the unsafe weights.

The next round should continue the already frozen generic least-attempted
rotation over the remaining one-attempt examples. No content-based selection,
challenge leakage, second-sealed-edital access, or GovMachine production rerun
is justified until a candidate clears every promotion guard.
