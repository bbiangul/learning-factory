# H1 transfer round 13 atomic-curriculum audit

Run: Learning Factory practice job `13`, started and observed through the
visible Practice UI on 2026-07-14.

Decision: **rolled back; `pack1-adapter4` remains champion**.

## Intervention and lineage

- Candidate: `pack1-adapter10` (adapter registry ID `9`).
- Parent: `pack1-adapter4`.
- New cohort: exactly examples `202-213`, the 12 frozen V3 atomic lessons.
- The lessons used three approved non-H1 procurement source families. They did
  not contain an H1 prompt or target and did not name GovMachine application
  functions; their only tool was the generic imported `search` trace.
- Training file: 33 rows: 12 new, 8 replay, 13 structural balancing copies.
- Training: 96/96 updates, rank 8, one trainable tail layer, maximum sequence
  length 1,536, completion-only loss.
- Tensor comparison: both parent and candidate contain 62 adapter tensors; 14
  candidate tensors changed and 48 are byte-identical to the parent.
- Candidate artifact SHA-256:
  `ef116bf2571d54d8d0a6ac568a338b04381fb726d7c08e4d46239bbeee9b1334`.

## Resource result

- MLX-reported peak: `5.654 GB`.
- Independent parent-plus-trainer RSS peak: `5,056.4 MB` (`1,437.6 MB`
  parent and `3,659.4 MB` child).
- No memory guard, swap storm, crash, or adapter-name reuse occurred.

The former 73-118 GB allocation-retention defect did not recur. Round 13 is a
second independent successful low-memory run after the fix.

## Product gate

The comparable 50-task baseline was `0.711667` whole-system and `0.705000`
weights-only. The candidate scored `0.671667` and `0.665000`.

- Whole-system wins/losses: `0/2`.
- Weights-only wins/losses: `0/2`.
- Tasks `9` and `17` regressed from exact enumeration-first actions to searches
  containing invented collection identifiers. Each fell from `1.0` to `0.0`
  in both lanes.
- Inner checks: `29/29` before and after.
- Ordinary retention: `12/12` before and after.
- H1 exact scores: all six remained `0.0`; H1 wins: `0`.
- Exact GovMachine SIMPLE harness: not run, as required by the frozen H1 gate.

The zero-score H1 outputs were not behaviorally neutral. Task 49 changed from a
compact but imperfect item record into truncated, recursively repeated `itens`
objects. Task 52 changed from a verbose but recognizable conflict record into a
truncated repetition of line references. Those are material H1 regressions in
addition to the absence of two required H1 wins.

## Direct atomic-lesson fit

The champion and candidate regenerated the final answer for each V3 lesson
from its native conversation prefix, with the target withheld. The same
structural JSON-leaf scorer used by trajectory evaluation scored the answers.

- Champion: mean `0.037500`, 2/12 nonzero, 0/12 perfect.
- Round 13 candidate: mean `0.058333`, 3/12 nonzero, 0/12 perfect.
- Evidence: `round13_atomic_curriculum_fit.json`, SHA-256
  `5c79611d08991f1e1dc3efdbeef6f6471300fc8092971af7b1659e7c148478a9`.

The candidate learned fragments such as the divergent TIC identifier, Fundep
selection name, dates, and contract duration. It still changed field names,
flattened arrays, omitted source objects, emitted invalid JSON set syntax, and
repeated keys. This is a small weight-level learning signal, not successful
internalization of even the taught records.

## Checkpoint reconstruction audit

Training checkpoints contain only the 14 tensors updated in this round. The
diagnostic therefore overlaid each checkpoint on the 48 frozen parent tensors
in a temporary directory before inference. It did not mutate any run artifact.

| Checkpoint | Mean taught-lesson fit | Nonzero | Perfect |
|---|---:|---:|---:|
| Champion | 0.037500 | 2/12 | 0/12 |
| 16 | 0.051389 | 3/12 | 0/12 |
| 32 | 0.047917 | 3/12 | 0/12 |
| 48 | 0.037500 | 2/12 | 0/12 |
| 64 | 0.037500 | 2/12 | 0/12 |
| 80 | 0.072222 | 4/12 | 0/12 |
| 96/final | 0.058333 | 3/12 | 0/12 |

Evidence: `round13_atomic_checkpoint_fit.json`, SHA-256
`4abd2965d6f5bdb373cd382e0b937d7cc43b18753bb7c2660e6802588531738d`.
The final directory and the reconstructed step-96 lineage produced identical
measurements. No checkpoint earned one exact taught lesson, so selecting step
80 after inspecting this diagnostic would not be a defensible promotion or
early-stop rule.

## Visible product UX

The Practice screen reported: “new version weakened some checks; previous
version kept,” followed by explicit explanations that nothing was replaced and
all saved items remained. The Progress screen retained the champion at 81%
with notes and 80% without notes. This is a truthful, fail-closed self-learning
experience for a nontechnical user.

The actionable UX gap is diagnosis. “Add varied examples” is no longer enough:
this round already used short, varied, cross-document lessons. The UI does not
tell the owner that the concrete failures were premature tool routing and
malformed/repetitive structured answers, nor which ability needs another kind
of practice.

## Conclusion

The low-entropy rewrite produced a measurable but very small learning signal
and did not fix transfer. The checkpoint curve also rules out a simple
overtraining explanation. The present one-tail-layer update budget is not
stably representing exact procurement schemas. A justified next experiment is
a pre-registered capacity test that keeps the generic curriculum and frozen H1
gate but trains two tail layers under a shorter safe sequence cap; H1 must not
be used to select its checkpoint or configuration.
