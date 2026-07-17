# Practice round 15 audit — repeatable locked transfer, rejected for interference

## Intervention

- Round 15 resumed accepted champion adapter 10.
- The unchanged generic least-attempted scheduler selected examples 122, 124,
  129, and 131, plus 60 evenly spaced examples from champion 10's lineage.
- The 64-row cohort contained four new and 60 replay rows, ran for 128 updates,
  and deferred 12 still-pending examples.
- Learning rate: `2e-6`; maximum length: 16,384; two epochs;
  completion-only masking enabled.
- Loss: 0.187 at update 64 and 0.096 at update 128.
- Throughput at update 128: 0.368 updates/s and 18.043 tokens/s.
- Trained tokens: 6,270; peak memory: 42.491 GB.
- Train JSONL SHA-256:
  `ca98b6eed95dd0c9a882ff4b7fb414628e12d99e2c29737aff9d0c996a37848a`.
- Candidate adapter SHA-256:
  `c2bc8b8cfc2e7b19ccc6a1f01b287944386bb8d7c572be454cc6a0f3f03ffa29`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.422395 | 0.432927 | +0.010532 | 3 / 3 | fail |
| Weights only | 0.349224 | 0.388211 | +0.038987 | 8 / 5 | pass |
| Inner checks | 40 | 38 | -2 | — | fail |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The whole-system aggregate improved, but its per-task guard requires more wins
than losses. Three wins and three losses therefore failed correctly. Inner
checks also lost two. The candidate was rolled back and adapter 10 remains
deployed.

## Locked long-context results

- Task 40 again improved from repeated `search` (0.0) to a valid `read_lines`
  call on unseen `eval-long-nu` (0.5). It selected lines 13–15 instead of the
  required 699–710.
- Task 41 again became the exact required `read_lines` call on unseen
  `eval-long-psi`, lines 1320–1334 (1.0).

Round 15 used a different pair of long-context teaching trajectories from
round 14 yet reproduced the same exact success on locked task 41. This makes
the transfer result less likely to be a seed-specific accident. It remains a
candidate-only result because the broad gates rejected the weights.

## Regression diagnosis

Whole-system task 32 again changed from a nearly complete final contract JSON
(0.8182) to an unnecessary `search` (0.0). Tasks 5 and 8 each lost 0.25, while
tasks 13, 40, and 41 gained 0.25, 0.5, and 1.0. The gains outweighed the losses
in magnitude but not in count. This is precisely the failure mode the matched
per-task gate is intended to catch.

Weights-only improved more strongly, but still lost tasks 2, 14, 23, 25, and
32 while gaining eight others. Two inner checks also regressed. The recurring
task-32 failure confirms that the unresolved problem is stop-vs-continue
control: long-context practice teaches the model to continue gathering
evidence and can overwrite the decision to emit a final schema when evidence
is already sufficient.

## Conclusion

Rounds 14 and 15 independently produce the exact fresh locked range-copy
action, establishing repeatable learned transfer rather than a single lucky
decode. Neither candidate is safe to publish as the deployed specialist.
Aggregate improvements are insufficient when existing abilities regress, so
the factory's rollback behavior is doing essential work.

The next intervention must address this generic behavioral interference without
using challenge text, expected outputs, domain/file routes, or the sealed
editals. The exact GovMachine harness remains reserved for a fully promoted
candidate.
