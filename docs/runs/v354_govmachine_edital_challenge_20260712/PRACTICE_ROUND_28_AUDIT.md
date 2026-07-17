# Practice round 28 audit — bounded stabilization fails; Gemma-4 branch closed

## Verified intervention

- No examples were added. Immutable-ID sampling selected exactly IDs 138, 140,
  142, 144, 145, 147, 149, and 151, the complementary one-attempt cohort frozen
  before training.
- The cohort contained one initial tool call, two continuation calls, four final
  answers, and one plain correction. Structural stage balance repeated initial
  row 145 once. Global tool-vs-final balance added 13 final repetitions.
- Artifact: 82 rows, 164 updates, two epochs, `1e-6`, completion-only loss,
  16,384-token cap, continued from adapter 10.
- Train JSONL SHA-256:
  `7ba9e89add578513c6a5528c847dd0e0065c8218fddc3f146c7f821bbf0152ad`.
- Candidate adapter SHA-256:
  `8170b4bf2440a020ae24683083b66a94bcd7a58bcc9b76899620d0cc029da39b`.

## Evaluation result

| Lane | Baseline | Candidate | Delta | Wins / losses | Matched-task gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.436622 | 0.359756 | -0.076866 | 1 / 8 | fail |
| Weights only | 0.349224 | 0.327236 | -0.021988 | 4 / 4 | fail |
| Inner checks | 42 | 42 | 0 | — | no improvement |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The working-task guard vetoed whole-system tasks 5, 31, 32, and 35 and
weights-only tasks 31, 32, and 35. Adapter 28 was rolled back automatically;
adapter 10 remains champion.

## Raw sensitive-task audit

- Task 23 stayed exact at 1.0 in both lanes and emitted the correct initial
  bundle-index call. The structural initial-state protection transferred.
- Task 25 stayed at 0.25 whole-system but fell 0.5→0.25 weights-only and selected
  a weak continuation.
- Tasks 31 and 35 changed valid evidence-seeking behavior into unsupported or
  incomplete final answers, each 0.5→0 in both lanes.
- Task 32 retained the correct facts but emitted prose instead of the required
  JSON contract, falling 0.8182→0 in both lanes.
- Task 36 stayed at 0.9167 in both lanes.
- Tasks 40 and 41 stayed at 0; neither long-context continuation was learned.

The lower learning rate preserved the inner count and the initial-state skill,
but did not solve destructive interference among continuation and final states.
The failure is therefore not evidence that the UI curriculum was ignored; it is
evidence that this Gemma-4 LoRA continuation cannot safely compose these skills
under the present optimizer, replay, and adapter parameterization.

## Branch decision and sealed-test state

The precommitted stopping rule is now active. There will be no further Gemma-4
adapter tuning on the PE17 development surface before a backbone or optimization
reassessment. Promotion gates will not be weakened and locked-task answers will
not be converted into training data.

No exact GovMachine harness was run because the candidate did not promote. The
second sealed edital remains unread and unrun. The visible UI continues to serve
adapter 10 and its safe deployed-score headline.
