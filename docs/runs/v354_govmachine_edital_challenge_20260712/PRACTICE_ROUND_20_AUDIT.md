# Practice round 20 audit — combined controls over-stabilize old policy

## Intervention

- Round 20 resumed accepted champion adapter 10.
- It combined all 111 accepted-lineage replay rows with four pending examples
  selected by the unchanged least-attempted scheduler.
- Structural action balancing repeated 21 final-answer rows, balancing offered-
  tool targets at 36 tool calls and 36 final answers.
- Total artifact: 136 rows, 272 updates, two epochs, `2e-6`, completion-only
  loss, and a 16,384-token cap.
- Loss: 0.170 at update 136 and 0.062 at update 272.
- Throughput at update 272: 0.429 updates/s and 28.892 tokens/s.
- Trained tokens: 18,300; peak memory: 49.535 GB.
- Train JSONL SHA-256:
  `df516d643e31ba16f03ffaceae65edbc52e47197a9fa62f49d27834c00360395`.
- Candidate adapter SHA-256:
  `5c114710ee566d0f01209fe8e92cca0361e50181142c01c235fa513ffb34fb05`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.422395 | 0.410384 | -0.012010 | 4 / 5 | fail |
| Weights only | 0.349224 | 0.351441 | +0.002217 | 6 / 3 | pass |
| Inner checks | 40 | 40 | 0 | — | pass |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The candidate was rolled back and adapter 10 remains deployed.

## Composition result

The combined controls strongly protected final-action behavior:

- task 32 improved 0.8182→0.9091;
- task 36 improved 0.9167→1.0; and
- inner checks were fully preserved.

However, locked task 41 returned to the same repeated search as champion 10
(0.0). Task 40 remained a valid but wrong-range read (0.5). Full replay plus
equal action classes therefore over-stabilized the old search policy enough to
suppress the exact new range-copy transition.

## Conclusion and bounded backtrack diagnostic

Round 20 falsifies simple composition of maximum replay and exact action-class
balance. Round 19 remains the closest candidate: it retains exact task 41 and
tasks 32/36, improves weights-only by 0.0386, and misses whole-system deployment
by only 0.0041 with one inner loss.

A single research-only 90% interpolation from champion 10 toward candidate 19
is frozen before evaluation. It uses no new examples or training and is not
registered or deployed. The fixed 0.90 fraction modestly shrinks candidate 19's
update while staying much closer to it than the round-11 25%/50% backtracks
that lost the learned transition. No alpha sweep will be run on this evaluation
surface. If the one fixed backtrack fails, this branch is closed.

## Fixed-backtrack result: research failure, branch closed

The single frozen interpolation was evaluated and failed the precommitted gate.
It preserved the important composition behavior—task 40 remained a valid read,
task 41 remained exact, and tasks 32/36 remained final structured answers—but
the full matched-task statistics were still unsafe:

| Lane | Baseline | Interpolation | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.422395 | 0.424427 | +0.002033 | 3 / 5 | fail |
| Weights only | 0.349224 | 0.387842 | +0.038618 | 4 / 3 | pass |
| Inner checks | 40 | 38 | -2 | — | fail |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The aggregate whole-system mean alone would have looked positive, but the
per-task gate and inner-suite guard correctly rejected the candidate. The
interpolation was never registered or deployed, and no further alpha values
were tried. Adapter 10 remains the champion.

- Interpolated adapter SHA-256:
  `c730f30ab5f0ee5d14bbcb38861ff48b8ddbc53a4a894f627bbbbdd285f98339`
- Evaluation JSON SHA-256:
  `2f736629819c986adb59e4f19d06bc530d559efecf2e3e566e41fbab332f6a98`
- Artifact:
  `interpolations/adapter10_to_19_a09/evaluation.json`
