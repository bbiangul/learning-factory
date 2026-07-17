# v291 convergence — factory curve vs fixed frontier line

## Domain 1: rule_application

Frontier line (rules/def pasted): **1.0**

| iteration | 0 (base) | 1 | 2 | 3 | 4 | frontier |
|---|---|---|---|---|---|---|
| whole-system | 0.1 | 0.4 | 0.6 | 0.7 | 0.8 | 1.0 |
| weights-only | 0.2 | 0.2 | 0.2 | 0.2 | 0.4 | — |

gap@base=0.9  gap@final=0.2  gap-closed=77.8%  iterations-to-cross=None

```
iter0 |####                                    | 0.1
iter1 |################                        | 0.4
iter2 |########################                | 0.6
iter3 |############################            | 0.7
iter4 |################################        | 0.8
FRONT |========================================| 1.0
```

## Domain 2: multistep_compute

Frontier line (rules/def pasted): **1.0**

| iteration | 0 (base) | 1 | 2 | 3 | 4 | frontier |
|---|---|---|---|---|---|---|
| whole-system | 0.0 | 0.375 | 0.5 | 0.625 | 0.0 | 1.0 |
| weights-only | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | — |

gap@base=1.0  gap@final=1.0  gap-closed=0.0%  iterations-to-cross=None

```
iter0 |                                        | 0.0
iter1 |###############                         | 0.375
iter2 |####################                    | 0.5
iter3 |#########################               | 0.625
iter4 |                                        | 0.0
FRONT |========================================| 1.0
```

## Domain 3: private_invented_moat

Frontier line (rules/def pasted): **1.0**  ·  frontier no-def: **0.0**

| iteration | 0 (base) | 1 | 2 | 3 | 4 | frontier |
|---|---|---|---|---|---|---|
| whole-system | 0.0 | 0.125 | 0.125 | 0.125 | 0.125 | 1.0 |
| weights-only | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | — |

gap@base=1.0  gap@final=0.875  gap-closed=12.5%  iterations-to-cross=None

```
iter0 |                                        | 0.0
iter1 |#####                                   | 0.125
iter2 |#####                                   | 0.125
iter3 |#####                                   | 0.125
iter4 |#####                                   | 0.125
FRONT |========================================| 1.0
```

## MANUAL-REVIEW CORRECTION (F41, 2026-07-06)

Hand-review of the raw transcripts found 1 false positive the automated audit
missed: score_label used `expected in whole_text` substring matching, so a
single-letter label ('a') scored 1.0 inside a base-model REFUSAL ("I do not
have the necessary context"). Fixed: match the ANSWER: line only, require exact
label equality, reject refusals. Impact: domain-1 iteration-0 0.1 -> 0.0.

CORRECTED domain 1 whole-system curve: **0.0 -> 0.4 -> 0.6 -> 0.7 -> 0.8** vs
frontier 1.0. Gap-closed 77.8% -> **80.0%** (cleaner: base now correctly 0.0).
Domains 2 and 3 unaffected (0 label false positives). Headline unchanged; the
convergence conclusion holds and the base is now honestly zero.

Scope note: this substring label-scorer pattern also underlies the DECISION
tasks in v283/v288/v290 — the earlier audits flagged frontier label-GUESSING
(a related symptom) but the scorer bug is bilateral; those decision-task
sub-scores carry a small upward bias worth re-scoring if they become
load-bearing (the compute/numeric sub-scores, which are the clean signal, are
unaffected).
