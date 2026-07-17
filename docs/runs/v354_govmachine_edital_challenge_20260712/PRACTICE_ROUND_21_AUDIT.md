# Practice round 21 audit — source fidelity transfers partially, candidate rejected

## Intervention

- Four corrections were entered through the visible Learning Factory UI.
- The examples were deliberately outside procurement: clinical instructions,
  an engineering drawing, a finance agreement, and a compliance JSON enum.
- Their transferable rule is that an analogous example supplies the method or
  format, while current-source names, values, frequencies, and allowed enum
  values must remain literal.
- The unchanged least-attempted selector chose new IDs 133–136 because each had
  zero rejected-lineage attempts.
- Round 21 resumed accepted champion adapter 10 with 60 accepted-lineage replay
  rows and structural action balancing.
- Artifact: 64 distinct rows plus 13 final-action repetitions, 77 rows and 154
  updates across two epochs at `2e-6` with completion-only loss and a 16,384-
  token cap.
- Loss: 0.252 at update 77 and 0.059 at update 154.
- Trained tokens: 9,196; peak training memory: 6.812 GB.
- Train JSONL SHA-256:
  `a12eb69cbc00c2e690c7b8198bc9f88191d40c78cc64c288d5744f05af6dd930`.
- Candidate adapter SHA-256:
  `2cf8260fa1f6854b595908d68e1fd976159fdb71068fe4956a7b58a2b66a5fce`.

## Gate result

Adding the corrections immediately changed retrieval-assisted behavior before
training: champion-10 whole-system baseline rose from the earlier 0.422395 to
0.434590, while weights-only stayed exactly 0.349224. This is genuine memory-
layer learning, but not yet weight internalization.

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.434590 | 0.378049 | -0.056541 | 1 / 6 | fail |
| Weights only | 0.349224 | 0.380081 | +0.030857 | 6 / 1 | pass |
| Inner checks | 41 | 41 | 0 | — | pass |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

Adapter 21 was rolled back and adapter 10 remains deployed.

## Completion-level result

The intended ability transferred on one independent procurement challenge:
task 20 improved from 0.25→0.75 whole-system and 0→0.25 weights-only. The
candidate preserved the exact current-source entities `INPC`, `CDI`, `annual`,
and `quarterly` while applying the comparison method learned from unrelated
SOFR/EURIBOR material.

The transfer was not reliable enough:

- task 5 lost its exact mechanism names despite retaining the correct method;
- task 2 remained malformed structured output;
- task 16 still replaced the allowed enum `optional` with `not_mandatory`;
- task 32 regressed from a strong final JSON answer (0.8182) to another search;
- tasks 40 and 41 remained repeated searches because this cohort contained no
  pending long-context range lessons; and
- the weights-only task-14 answer dangerously suggested that successful memory
  recall could substitute for a validated source, even though its keyword score
  did not expose the semantic defect.

The raw-answer audit therefore confirms both a real partial gain and a real
safety regression. Aggregate weights-only improvement is not sufficient.

## Planned bounded composition control

The next cleanly restarted round changes only the generic new-example bound
from four to eight. With
attempt counts fixed before selection, IDs 133–136 have one failed attempt and
the older pending IDs 117–132 have prior rejected-lineage history. The unchanged
selector therefore chooses all four source-fidelity rows and then samples four
older rows from the next least-attempted bucket by immutable ID. The exact IDs
must be verified from the registered lineage before score interpretation.

This will test whether the general source-fidelity lessons can stabilize the same
balanced long-action/final-action cohort that previously transferred the tool
policy. Replay remains 60, action balancing remains enabled, and all other
training and promotion controls remain unchanged. No challenge answer or sealed
edital enters training. The first button press after this file-level config
change became round 22, but the already-running server still held the old bound
in memory; its separate replication result is documented in the round-22 audit.
