# Practice round 17 audit — full replay falsified as sufficient repair

## Intervention

- Round 17 resumed accepted champion adapter 10.
- The generic negative replay-count sentinel rehearsed all 111 examples in the
  accepted champion lineage. The existing least-attempted scheduler added four
  pending examples, for 115 rows, 230 updates, and 12 deferred examples.
- Learning rate: `2e-6`; maximum length: 16,384; two epochs;
  completion-only masking enabled.
- Loss: 0.180 at update 115 and 0.101 at update 230.
- Throughput at update 230: 0.475 updates/s and 24.634 tokens/s.
- Trained tokens: 11,940; peak memory: 45.253 GB.
- Train JSONL SHA-256:
  `999073af09057c3aff4a66f113f7bb001945f029ee81b49dd026ce466f87236a`.
- Candidate adapter SHA-256:
  `29b8d681fabb02da2e32b63225ac64a36ea3c79f1df1f49e2ef04e66cb9c46ce`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.422395 | 0.400407 | -0.021988 | 3 / 5 | fail |
| Weights only | 0.349224 | 0.361789 | +0.012565 | 6 / 5 | pass |
| Inner checks | 40 | 43 | +3 | — | pass |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

Full replay strengthened weights-only and inner performance, but whole-system
quality regressed. The candidate was rolled back and adapter 10 remains
deployed.

## Locked behavior and interference

- Task 40 again became a valid read of unseen `eval-long-nu` (0.5), with the
  wrong range 13–13 instead of 699–710.
- Task 41 remained the exact read of unseen `eval-long-psi`, lines 1320–1334
  (1.0).
- Tasks 32 and 36 both changed from strong final contract JSON answers (0.8182
  and 0.9167) to unnecessary searches (0.0).

The accepted-history artifact contains 115 native trajectories: 36 target a
tool call and 79 target a final answer, including 28 JSON finals. Fifty-one
rows carry offered tool definitions; among those, 36 target another tool and
15 target the final JSON. This structural audit uses only training artifacts,
not locked expected answers, and helps explain the stop-vs-continue pressure.

## Conclusion and next control

Replaying every accepted example is not sufficient at two epochs. It improved
several retained abilities but increased total optimization from 128 to 230
updates and still over-applied continued tool use. Replay coverage is therefore
falsified as the sole repair.

The next controlled intervention keeps full accepted-lineage replay but reduces
training from two epochs to one. This tests optimizer/update strength without
adding examples, changing selection, inspecting challenge content, or adding a
domain rule. It also avoids repeating the previously falsified post-hoc adapter
interpolation branch. No rejected candidate is deployed or used in GovMachine.
