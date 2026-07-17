# UI practice round 1 audit

Status: **rolled back** by the Learning Factory gate.  
Candidate: `pack1-adapter1` (MLX QLoRA, 24 UI corrections, 72 steps).  
Held-out edital use: none. The sealed GovMachine test was not run against this
rejected candidate.

## Gate result

| measure | clean base | candidate | result |
|---|---:|---:|---|
| independent challenges, whole system | 0.365 | 0.000 | regression |
| independent challenges, weights only | 0.229 | 0.000 | regression |
| exact saved checks | 18/24 | 0/24 | regression |
| general retention probes | 12/12 | 12/12 | preserved by scope guard |

The whole-system gate recorded zero wins, six losses and two ties across the
eight owner-authored transfer challenges. The weights-only gate recorded zero
wins, four losses and four ties. The adapter therefore received no deployment
authority and the previous base version remained active.

## Failure signature

The candidate did not merely fail to learn enough. Its answers degenerated into
repetition such as `No...`, long runs of punctuation, and repeated `the`/`or`
tokens until the output cap. This drove every transfer and exact-check score to
zero. The clean base's retention behavior remained available only because the
scope guard correctly kept unrelated questions off the domain adapter.

The most plausible causes, based only on development/gate evidence, are:

1. The recipe was too aggressive for 24 examples: learning rate `2e-4`, three
   epochs and 72 updates on a quantized small model.
2. The first curriculum was dominated by short prohibitions (`No`, `Do not`,
   `not specified`) and meta-rules rather than balanced worked deliverables.
3. It did not contain enough complete GovMachine-style JSON answers or varied
   tool-use trajectories to teach the output behavior that the target harness
   requires.

## Integrity decision

- Do not run the sealed held-out edital against this rejected adapter.
- Treat the first eight transfer challenges as development evidence after this
  inspection; they are no longer sufficient as the only unseen gate.
- Before a second attempt, freeze a fresh challenge bank derived from synthetic
  non-heldout situations.
- Use only TERRACAP/development facts and generic workflow examples for the
  second training curriculum.
- Lower the QLoRA update strength and balance affirmative, negative, JSON and
  source-workflow examples. No PE 07/2026 fact may enter training.

## UX/runtime findings

- Challenge saves originally triggered automatic expensive score evaluations;
  this was fixed so only explicit refreshes and gates run the model.
- Complete-sentence corrections no longer wait for an unnecessary model
  restatement.
- Saved checks now use a bounded 256-token answer budget.
- Practice still exposes only `Working…` while performing baseline, training,
  transfer, exact and retention phases. This is inadequate for a final user.
- The full gate generated 104 answers and took far longer than the 72-step QLoRA
  training itself. Phase progress, task counts and short-task budgets are
  required product follow-ups.
