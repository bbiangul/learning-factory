# Practice round 22 audit — byte-identical deterministic replication

## Intended change versus actual loaded setting

The file-level config changed `incremental_max_new_examples` from four to eight
before the UI button press. The running server had loaded its settings at
startup, however, so round 22 correctly continued using its in-memory bound of
four. This was detected from the registered lineage and artifact hashes before
the result was interpreted.

Round 22 is therefore not the planned combined-cohort experiment. It is an
unplanned but useful deterministic replication of round 21. No claim is made
that the eight-example intervention ran.

## Artifact identity

Both runs resumed champion 10, selected IDs 133–136, replayed the same 60
accepted-lineage rows, added the same 13 structural final-action repetitions,
and performed 154 updates over 77 rows.

| Artifact | Round 21 | Round 22 |
|---|---|---|
| Train JSONL SHA-256 | `a12eb69cbc00c2e690c7b8198bc9f88191d40c78cc64c288d5744f05af6dd930` | same |
| Adapter SHA-256 | `2cf8260fa1f6854b595908d68e1fd976159fdb71068fe4956a7b58a2b66a5fce` | same |
| Training rows | 77 | 77 |
| New / replay / balance copies | 4 / 60 / 13 | 4 / 60 / 13 |

## Evaluation replication

The full aggregate and matched-task statistics replicated exactly:

| Measure | Round 21 | Round 22 |
|---|---:|---:|
| Baseline whole system | 0.4345898004 | 0.4345898004 |
| Candidate whole system | 0.3780487805 | 0.3780487805 |
| Baseline weights only | 0.3492239468 | 0.3492239468 |
| Candidate weights only | 0.3800813008 | 0.3800813008 |
| Whole-system wins / losses | 1 / 6 | 1 / 6 |
| Weights-only wins / losses | 6 / 1 | 6 / 1 |
| Inner checks | 41→41 | 41→41 |
| Ordinary retention | 11/12→11/12 | 11/12→11/12 |

Adapter 22 was rolled back. This exact replication is evidence that greedy
training and evaluation are stable under identical artifacts on this machine;
it does not add independent training evidence.

## Round-23 freeze

The server will be stopped and restarted so the already-frozen bound of eight
is actually loaded. The generic selector must then choose IDs 133–136 plus four
rows from the next least-attempted immutable-ID bucket. The result will be
verified from the adapter lineage before interpretation.
All other controls remain unchanged and the sealed editais remain unread.

The registered round-23 lineage subsequently verified the old-row selection as
IDs 118, 123, 126, and 131. IDs 117, 122, 127, and 132 had gained an additional
failed attempt in round 20 and were therefore not in the minimum old bucket.
The verified cohort contains three long `read_lines` targets, one final JSON
target, and the four plain cross-domain fidelity corrections. This correction
was recorded before any round-23 score was read.
