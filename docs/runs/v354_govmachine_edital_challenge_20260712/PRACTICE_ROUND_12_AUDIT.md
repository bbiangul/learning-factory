# Practice round 12 audit — rejected range-copy batch

## Intervention

- Round 12 resumed the accepted adapter 10 champion in generic incremental
  mode.
- Adapter 10 had not accepted examples 117–120 from rejected round 11. The
  round therefore contained all 16 unseen examples 117–132 plus 36
  deterministic lineage-replay examples: 52 rows and 104 updates (two epochs).
- The 16 unseen examples comprised ten production-shaped long-context
  trajectories and six compact evidence-to-contract-JSON trajectories.
- Learning rate: `2e-6`; maximum length: 16,384; completion-only masking
  enabled.
- Final reported loss: 1.168; throughput: 0.076 updates/s and 4.150 tokens/s.
- Peak memory: 49.535 GB.
- Train JSONL SHA-256:
  `60393ea3e8722a84a9fe8abe47f08316ab744055b725e53e5babfd625ce2e66b`.
- Candidate adapter SHA-256:
  `f3b8597a88e617243514e2737ad1905da81b5ec758e0979947e104dc520d1179`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.422395 | 0.168699 | -0.253695 | 1 / 18 | fail |
| Weights only | 0.349224 | 0.152439 | -0.196785 | 4 / 13 | fail |
| Inner checks | 40 | 31 | -9 | — | fail |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The whole-system loss fraction was 43.90% and the weights-only loss fraction
was 31.71%, both above the 25% bound. The safety gate rejected adapter 12 and
restored adapter 10. Native tool tasks 30–39 account for most of the collapse:
the candidate frequently emitted repeated pseudo-tool syntax or parsed tool
calls with empty names.

## Locked long-context results

Task 40 remained evaluation-only. Its exact target is
`read_lines(eval-long-nu, 699, 710)` at 22,907 prompt tokens.

- Adapter 10 repeated `search`, score 0.0.
- Adapter 12 changed toward a read action but emitted repeated malformed
  `call_line_read` text with unrelated lines 100–111, score 0.0.

Task 41 was frozen before examples 121–132 were added. Its exact target is
`read_lines(eval-long-psi, 1320, 1334)` at 13,614 prompt tokens.

- Adapter 10 repeated `search` against `eval-long-psi/odl`, score 0.0.
- Adapter 12 preserved unseen document `eval-long-psi` and start line 1320,
  but emitted repeated malformed `call_line_read` text and ended at 1325,
  score 0.0.

The partial copying signal is not a learned pass and was not deployed.

## Serialization and contamination audit

The native training rows serialize correctly under the Gemma 4 chat template.
For example, the exact development correction has 16,075 tokens, a prompt mask
offset of 16,034, and a 41-token supervised suffix containing
`call:read_lines` with document `Edital_PE_17-2026` and lines 76–86.

Synthetic range example 121 similarly supervises the exact unseen document and
1460–1474 range. The failure is therefore not explained by right truncation,
missing targets, or a malformed UI import.

Exact scans found no occurrence of the second sealed edital filename or hash
prefix in the database or round-12 adapter data. No filename route,
challenge-answer branch, or edital-specific inference rule was introduced.

## Rejected-delta backtracking check

Because round 11 had learned the broad long-context read transition with only a
small aggregate regression, two research-only interpolations were evaluated
between champion adapter 10 and rejected adapter 11. They used no new examples
and were never registered or deployed.

| Fraction of round-11 delta | Whole system | Weights only | Inner | Retention | Task 40 | Task 41 |
|---:|---:|---:|---:|---:|---:|---:|
| 25% | 0.385809 | 0.365484 | 41 | 11/12 | 0.0 | 0.0 |
| 50% | 0.380081 | 0.345528 | 42 | 11/12 | 0.0 | 0.0 |

Both backtracks lost whole-system quality and neither retained the target
long-context behavior. The planned 75% check was stopped because it only
approaches the already-rejected adapter 11. Simple delta scaling is therefore
not a valid recovery mechanism for this intervention.

## Conclusion

Round 12 falsifies the assumption that all examples absent from the current
champion can safely be accumulated into one incremental batch. After a rejected
round, that policy grew the unseen cohort from four to 16 examples; ten highly
correlated long trajectories then caused broad tool-format interference despite
correct completion-only targets.

The next intervention should bound how many unseen examples a generic
incremental round absorbs and raise deterministic replay coverage. Selection
must depend only on example identity and accepted lineage—not filenames,
domains, prompt text, or locked challenge answers. The sealed second edital
remains unavailable until the development harness is conformant at all three
levels and the pre-registered contamination and retention gates pass.
