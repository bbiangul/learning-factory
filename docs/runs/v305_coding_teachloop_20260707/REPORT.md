# v305 — The coding teach-loop: a frontier teacher, a held-out pool, and what transfers

**Question (Bruno):** run the base model on a real coding benchmark, teach it
via the teacher skill WITHOUT overfitting, and measure generalization.

## Protocol (pinned before any teaching)
HumanEval; TEACH pool 20 / HELD-OUT pool 20 (seed 305, pools.json). The
teacher (the coding agent, per the mode-1 teaching skill) may see ONLY
teach-pool failures — the harness structurally refuses to print held-out
items. Teaching = one ≤4000-char artifact of GENERALIZABLE guidance
(teaching.md), zero per-task solutions. Greedy pass@1 throughout; completions
executed against official tests in a resource-limited subprocess.

**Harness honesty note:** the first baseline scored 0/40 on visibly perfect
completions — RLIMIT_AS breaks CPython on macOS. An absurd score is a harness
bug until proven otherwise; fixed and disclosed.

## Results

| Lane | Teach pool | Held-out pool |
|---|---|---|
| Bare (baseline) | 15/20 (0.750) | 14/20 (0.700) |
| Always-on guidance | 13/20 (0.650) ↓ | 15/20 (0.750) |
| **Verification-gated repair** | **19/20 (0.950)** | **15/20 (0.750)** |

- **Teacher diagnosis** (from the 5 teach failures only): the dominant failure
  modes were HYGIENE, not knowledge — docstring-copying corrupts examples and
  code (`result..append`, mutated example values — the F37 corruption family
  in a new domain), long identifiers scramble (NameError), commentary bloat
  hits the token cap. Plus one SEMANTIC miss (first-word vs startswith).
- **Always-on guidance is a double-edged sword**: it fixed 3/5 diagnosed
  failures but broke 5 previously-passing teach tasks — reproducing v250's
  "lesson text interferes with the strongest lane" in a new domain. Static
  context injection has a tax.
- **Verification-gated repair** (the factory's own pattern — guidance applied
  ONLY where the verifier says the bare attempt failed) makes regression
  structurally impossible and attributes gains cleanly: at temperature 0 a
  bare retry reproduces the identical failure, so every fix is the teaching.
  Teach 15→19; held-out 14→15; overall +5/40 (+12.5 pp) with zero regressions.
- **What generalizes — the mode, not the pool**: every hygiene-class failure
  was fixed wherever it occurred (teach 4/4; held-out 1/1 — the one held-out
  hygiene failure, a docstring-copy truncation, was fixed by guidance derived
  from OTHER tasks). Every semantic/logic-class failure resisted in both
  pools — including the sharpest artifact: the repaired attempt on the
  first-word task follows nine of the ten guidance points (docstring gone,
  short names, no comments) yet still writes `startswith("I")`, the exact
  semantic rule point 6 taught. **Style transfers in-context; semantics
  resist at 4B** — the coding-domain echo of the campaign's rule-vs-reasoning
  split.

## Bounds
n=20/pool, single seed, single run, pass@1 greedy, 512-token cap; one teaching
round (the protocol seals held-out failures from the teacher, so iterating on
them is out of scope by design); the repair lane consumes one extra
generation on failures only (~a third of a cent of energy at v303 rates).
Weights-lane internalization of coding style is future work (v270's
harvest-must-match-deploy caution applies).

Artifacts: pools.json, teaching.md (the exact guidance), baseline.json,
guided.json, repair.json (all completions preserved).
