# Practice round 11 audit — rejected long-context intervention

## Intervention

- Round 11 resumed the accepted adapter 10 champion in generic incremental
  mode.
- The cohort contained four new checked long-context tool trajectories plus 36
  deterministic replay examples: 40 rows and 80 updates (two epochs).
- Learning rate: `2e-6`; maximum length: 16,384; completion-only masking
  enabled.
- Loss: 0.167 at update 40 and 0.160 at update 80.
- Peak memory: 49.536 GB.
- Train JSONL SHA-256:
  `f8f3a238451f03f4d80f0dea5304468dc69b3a848db8ee39349bd48a20046eaa`.
- Candidate adapter SHA-256:
  `b0958eba7886e2522bfa0ceebe84cecb8feb5d7e30b8a60cafb87ff02b5bd960`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.432955 | 0.402083 | -0.030871 | 3 / 4 | fail |
| Weights only | 0.357955 | 0.333333 | -0.024621 | 4 / 5 | fail |
| Inner checks | 40 | 41 | +1 | — | pass |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

Both aggregate domain lanes regressed, principally on tasks 32 and 36, so the
safety gate rejected adapter 11 and kept adapter 10 deployed. The whole-system
and weights-only loss fractions stayed within the 25% per-task cap, but that
does not override an aggregate regression.

## Locked long-context result

Task 40 was frozen before the four new examples were imported. Its 22,907-token
prompt uses an unseen synthetic document and six duplicate searches; the exact
target is `read_lines(eval-long-nu, 699, 710)`.

- Adapter 10: repeated another malformed search, score 0.0.
- Adapter 11: switched to the correct `read_lines` tool and preserved the
  unseen document ID, but emitted lines 13–15, score 0.5.

The change is diagnostic evidence that the examples taught the broad
search-to-read transition at long context. It is not a pass: the candidate did
not reliably copy the bounded range from the latest search evidence. Because
the challenge stayed evaluation-only and the candidate was rejected, this is
neither challenge memorization nor a deployed improvement.

## Conclusion

Round 11 falsifies the idea that four heterogeneous long sequences are enough
to teach precise evidence-range selection while preserving the current edital
abilities. The next intervention should isolate the remaining operation:
select the most recent relevant search result and copy its exact `doc_id`,
`start_line`, and `end_line`, while replaying the two heavily regressed
final-answer tasks. No inference routing, filename rule, or edital-specific
hardcoding should be added.
