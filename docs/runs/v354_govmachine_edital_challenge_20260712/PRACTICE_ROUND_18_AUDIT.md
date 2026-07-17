# Practice round 18 audit — one epoch preserves more, learns too little

## Intervention

- Round 18 resumed accepted champion adapter 10.
- Full accepted-lineage replay supplied 111 old rows and the unchanged
  least-attempted scheduler selected examples 122, 124, 129, and 131.
- The 115-row cohort ran for one epoch: 115 updates, four new rows, 111 replay
  rows, and 12 deferred examples.
- Learning rate: `2e-6`; maximum length: 16,384; completion-only masking.
- Final loss: 0.180; throughput: 0.448 updates/s and 23.350 tokens/s.
- Trained tokens: 5,998; peak memory: 45.179 GB.
- Train JSONL SHA-256:
  `838863943f4c62eb38492c666ad34f13bb8e3bcb2dbfbe49913821da6e12ee34`.
- Candidate adapter SHA-256:
  `ac26c21d6d43a391fcdb882f1b40e1f80031872a927cbd6b0f504d7d76d7d000`.

## Gate result

| Lane | Baseline | Candidate | Delta | Wins / losses | Gate |
|---|---:|---:|---:|---:|---|
| Whole system | 0.422395 | 0.399852 | -0.022542 | 0 / 4 | fail |
| Weights only | 0.349224 | 0.328714 | -0.020510 | 2 / 5 | fail |
| Inner checks | 40 | 41 | +1 | — | pass |
| Ordinary retention | 11/12 | 11/12 | 0 | no regressions | pass |

The candidate was rolled back. Adapter 10 remains deployed.

## Threshold result

One epoch preserved most of task 32: its final JSON moved only 0.8182→0.7273
instead of collapsing to a search. Task 36 stayed unchanged. However, locked
tasks 40 and 41 both remained repeated searches at 0.0. The one-exposure update
therefore retained more old stop behavior but did not acquire the new
long-context transition.

Across rounds 14–18, two exposures at `2e-6` reliably learn task 41 but
over-apply continued tool use, while one exposure does not cross the learning
threshold. Simple update scaling is not the missing repair.

## Structural action-balance diagnosis

The three 64-row cohorts in rounds 14–16 each contained 29 trajectories with
tools offered: 21 tool-call targets and only eight final-answer targets. Full
replay in rounds 17–18 preserved nearly the same ratio, 36 to 15. This
structural imbalance is independent of domain and textual content and matches
the recurring stop-vs-continue failure.

The next generic intervention returns to the controlled 4-new/60-replay,
two-epoch recipe and deterministically oversamples the minority action class
among trajectories with tools offered. It balances tool-call and final-answer
row counts using message structure only. It does not inspect target text,
challenge results, filenames, domains, or edital content, and repetitions do
not enter adapter lineage as new examples.
