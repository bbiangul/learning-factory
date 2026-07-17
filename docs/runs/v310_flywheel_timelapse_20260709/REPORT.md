# v310 — Flywheel time-lapse: the full turn, measured (and its boundary condition)

**Question (Bruno's):** the F53/F54 flywheel projection assumed months of
real usage. Can we remove the time variable and validate the second half —
accumulation → threshold → gated train → trajectory — now? **Method:** a
synthetic user (seeded template × facts generator: 6 topics × 6 clause types
× 3 JSON shapes) compresses 30 simulated days into 124 minutes of MPS
compute. Every stored example is harvested by the REAL production code path
(answer_production + night_shift), noise, guards and all. Frozen 20-task
exam authored and locked BEFORE any practice.

**Registered bound (stated before running):** this validates the pipeline
and harvested-data quality, not the human request distribution.

## The funnel, 30 simulated days

| stage | count |
|---|---|
| total attempts (240 direct asks + 180 night-shift) | 420 |
| first-try pass (zero-signal, correctly unfiled) | 167/180 night attempts (93%) |
| repair failed (teacher-tail territory; tail off) | 0 |
| number-guard skips (fabrication blocked) | 1 |
| **harvested experience examples** | **21 (yield ~5%)** |
| gated train rounds triggered | 1 (day 22, at 16 examples) |
| exam trajectory (gate = exam this run; see corrections) | 0.975 → 0.975 |

Gate event, verbatim: baseline 0.975 / candidate 0.925 → **rolled back**;
the live model was untouched and accumulation continued as if nothing
happened.

## What is now VALIDATED (was the untested half)

The full turn ran end-to-end live for the first time: organic accumulation
→ threshold → real `controller.train_and_gate` → refusal → run continues,
live model untouched. A weak 16-example corpus tried to become weights and
was refused on the first genuine attempt.

**Adversarial-review corrections (applied after the run; the review found
them, not us):**

1. **Gate = exam in this run.** The product's `train_and_gate` scores on
   `gdpval_task` — which here IS the frozen exam. "Exam protected at 0.975"
   is therefore tautological (the exam cannot fall while the gate refuses
   exam-lowering candidates) and is NOT independent evidence; had the
   candidate *raised* the exam, deployment would have been selected on the
   reported metric. What survives: the mechanical turn and the refusal.
   What does not: any "held-out protected" reading. Required upgrade before
   deploy-side claims: a probe slice disjoint from the exam, as v306–v309
   had.
2. **Exam/practice collision had no guard.** Same 972-combo template space,
   different seeds: 5 exam prompts were drawn as practice asks (10 episode
   rows). None was harvested — the training corpus is verified clean in the
   DB (0 verbatim, 0 clause-core matches) — but by luck plus F53's
   fail-only filter, not by construction. Guard added to the harness.
3. **The exam rubric is shallow** (keyword hit-fraction: fenced json + keys
   + the clause number): 0.975 measures format compliance, not verdict
   competence, and the 0.975→0.925 delta is one-to-two tasks of keyword
   loss (greedy-deterministic, so not sampling noise — but a format-level
   signal). Content-bearing checks are the exam upgrade.
4. **The mid-run trigger change (40→16) produced the gate event**: at the
   registered 40 the run ends with zero gate firings. Disclosed at the time
   as an ops knob; a pre-registered adaptive rule ("fire once ≥N by day
   20") is the clean form for future runs.
5. Funnel bookkeeping: 22 harvest events counted vs 21 rows filed (one
   day-23 event did not materialize a row); F53 gained filing-point dedupe
   so the counters are exact going forward. The SHAPES templates also
   emitted literal doubled braces into every prompt — cosmetic and shared
   by exam, baseline, and practice alike (relative comparisons unaffected),
   fixed in the harness.

## The boundary condition (the run's real scientific yield)

A flywheel spinning INSIDE the model's comfort zone produces both failure
modes at once: ~5% harvest yield (93% of practice passes first-try — 
zero-signal by definition, v306) and refusable corpora (the exam sits at
0.975 because the distribution is easy; 16 format-repairs contain nothing a
0.975 model lacks; training on them only perturbs — candidate 0.925). This
is v306's lesson re-emerging ORGANICALLY from simulated usage, and it
sharpens v307's positive result into an operating rule:

**The productive regime of the flywheel is the difficulty frontier.**
Night-shift practice must seek tasks the model FAILS (mutate from past
failures, escalate difficulty when first-try-pass dominates), not sample
the mean of the distribution. Filed as the F54 roadmap item
(frontier-seeking mutation policy); the paper's flywheel paragraph now
carries the measured boundary instead of a bare projection.

## Honest scope

- Synthetic user ≠ human distribution (registered before the run). Real
  users are messier; their failure rate on their own requests is plausibly
  HIGHER than this generator's, which would raise yield — unmeasured.
- One domain family, one trigger firing, single seed, stub embedder
  (retrieval context only; the LLM, trainer, gate and exam are real).
- TRAIN_TRIGGER lowered 40 → 16 at day 10 (ops knob; yield measurement kept
  its distribution constant throughout).

Artifacts: state.json (per-day funnel, gate record, exam scores),
timelapse.db (the pack, episodes, 21 experience rows, locked exam),
run.log, adapters/ (the refused candidate).
