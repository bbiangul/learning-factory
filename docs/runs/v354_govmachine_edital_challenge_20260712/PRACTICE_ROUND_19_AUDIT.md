# Practice round 19 audit — action balance fixes stop-control collapse

## Intervention

- Round 19 resumed accepted champion adapter 10.
- The least-attempted scheduler selected examples 123, 126, 127, and 130,
  exactly the same distinct new cohort used in round 16, plus the same 60
  deterministic replay rows.
- Among the 64 distinct rows with tools offered, 21 targeted a tool call and
  eight targeted a final answer. Generic structural balancing added 13
  deterministic final-answer repetitions, yielding 21/21 action rows.
- Total training artifact: 77 rows, 154 updates, two epochs, `2e-6`,
  completion-only loss, and a 16,384-token cap.
- Loss: 0.158 at update 77 and 0.070 at update 154.
- Throughput at update 154: 0.416 updates/s and 25.680 tokens/s.
- Trained tokens: 9,504; peak memory: 42.884 GB.
- Train JSONL SHA-256:
  `16a05ac6e03d6db425d2f55740c9f0d6664d018e0fc68a0c901aaed85f17a69e`.
- Candidate adapter SHA-256:
  `c39845ba472ebd0d17a5318246db8b4676fd42cc7b2198d8fc7bf19ca4de529e`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.422395 | 0.418330 | -0.004065 | 3 / 6 | fail |
| Weights only | 0.349224 | 0.387842 | +0.038618 | 4 / 3 | pass |
| Inner checks | 40 | 39 | -1 | — | fail |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The candidate was rolled back and adapter 10 remains deployed.

## Intended-control result

Action balancing fixed the recurring stop-vs-continue failure:

- task 32 preserved its 0.8182 final contract JSON score;
- task 36 preserved its 0.9167 final contract JSON score;
- task 40 remained a valid read on the unseen document (0.5); and
- task 41 remained the exact unseen document/range call (1.0).

This is the first candidate to combine exact locked range-copy transfer with
full preservation of both final contract-JSON controls. The repair used only
trajectory structure and generalized across unseen identities; no task ID,
prompt, answer, schema, filename, or domain feature entered selection.

## Remaining regressions

Whole-system tasks 2, 5, 8, 14, 16, and 20 regressed while tasks 13, 40, and 41
improved. The overall loss was narrow (-0.0041), but one inner check also fell.
Weights-only improved strongly and passed its matched per-task gate.

Round 19 shows that action balance and accepted-surface coverage solve distinct
problems. The earlier full-replay round improved inner checks 40→43 but did not
protect final-action behavior; action balance protected final-action behavior
but only replayed 60 of 111 accepted examples. The next controlled intervention
combines both generic controls.

## Conclusion

Structural action balancing is validated as a material stability mechanism, but
adapter 19 is not deployable. Round 20 will keep it enabled while replaying all
111 accepted-lineage examples. No new lesson, challenge, gate, inference rule,
GovMachine run, or sealed-edital access is introduced.
