# Practice round 9 audit — anti-loop replay from base

## Intervention

- Two locked evaluation-only challenges (38–39) were added before practice.
- Fourteen varied UI-imported trajectories (examples 103–116) reinforced
  focused search, bounded reading, duplicate-search escape, and the canonical
  contract JSON schema.
- Cumulative fresh-base training: 111 examples, 47 trajectories, 222 updates,
  two epochs, learning rate `7.5e-6`, maximum length 16,384.
- Loss: 2.078 at update 111 and 0.824 at update 222.
- Peak memory: 45.253 GB.
- Train JSONL SHA-256:
  `fdf359a7c13d182dd42252622d205ede1e63581d46fc64bdb172219135d2e159`.
- Adapter SHA-256:
  `cf4074d4f38000a09bc37890cacf87a9f66fcb6da867816a5a55d2a74122d73a`.

## Gate result

| Lane | Baseline | Candidate | Delta | Gate |
|---|---:|---:|---:|---|
| Whole system | 0.410062 | 0.416278 | +0.006216 | pass |
| Weights only | 0.356643 | 0.279526 | -0.077117 | **fail** |
| Inner checks | 36 | 40 | +4 | gain, insufficient for promotion |

Whole-system wins/losses were 4/3. Weights-only wins/losses were 1/9. The
candidate was rolled back and adapter 7 remained champion.

Challenges 38 and 39 scored 1.0 under both the champion baseline and candidate.
Therefore short-context anti-loop competence was already present; adding more
short examples did not address the production defect. The failures concentrated
in weights-only exactness: final-answer completeness, canonical keys, precise
search keywords, and a continued-search action.

## Mechanism conclusion

Repeated cumulative retraining from the immutable base is now falsified as the
right continuation strategy for this intervention. It relearns the whole
adapter under pressure from a small new cohort and causes broad behavioral
drift. The next round must resume the accepted champion and optimize only unseen
examples plus bounded deterministic replay at a substantially lower learning
rate. MLX exposes this natively as `resume_adapter_file`; the implementation is
generic and remains opt-in.

