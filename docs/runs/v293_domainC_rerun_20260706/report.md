# v293: Domain C re-run with F43-fixed router — convergence replication CLOSED

## Domain C (shipping tiers) — corrected curve
F43 fixed the compute-lane over-trigger (rule lookups containing a number no
longer misroute to compute_failed). Re-run on the same frozen held-out, cached
frontier line, F41-fixed scorer, F42 gate, clean DB (active_adapter=None base).

whole-system: **0.0 -> 0.5 -> 0.7 -> 0.9 -> 1.0** vs frontier 1.0
gap-closed: **44.4% -> 100.0%**, CROSSES the frontier at iter4.
Manually hand-verified (numeric-aware): my re-derivation AGREES with the auto
score at every iteration; final-iter 10/10 genuinely correct, 0 false positives.

## Updated 4-domain replication verdict: GENERALIZES (clean)
| domain | base -> iter4 | gap-closed | outcome |
|---|---|---|---|
| A clinic scheduling | 0.0 -> 1.0 | 100% | crosses frontier |
| B warranty/returns | 0.0 -> 0.8 | 80% | plateaus below |
| C shipping tiers (F43) | 0.0 -> 1.0 | 100% | crosses frontier |
| v291 travel policy | 0.0 -> 0.8 | ~80% | plateaus below |

The weak-model rule catch-up REPLICATES across 4 invented private-rule domains:
all in the 80-100% band, TWO crossing to full frontier parity. Not a fluke.

## The load-bearing honest nuance: SYSTEM learning, not weight learning
In every C iteration the WEIGHTS-ONLY lane stayed 0.0 (all weights gates rolled
back); the catch-up is entirely WHOLE-SYSTEM (retrieval/context-driven), same as
v291 (weights lane cleared the gate only 3/12 across domains). So the precise,
honest claim is: **the weak model PLUS the factory's learned retrieval reaches —
and sometimes crosses — the frontier on private rule-work; the base model's
weights do not internalize the rules.** This is exactly the lookup-vs-learning
boundary the paper instruments: the SYSTEM converges to the frontier; weight
internalization remains the harder, rarer path.

## Also validated
- F42 (route-quality gate guard): fired correctly in v292 (rolled back a
  compute-lane-breaking adapter); no spurious vetoes here.
- F43 (router precision): lifted C from 44% to 100% — the low number was a
  routing artifact, not a learning ceiling, now confirmed.
- Audit: my manual per-iteration re-derivation matches auto 5/5; base clean.
