# H1 transfer round 10 audit

Run: Learning Factory practice job `10`, started through the visible Practice UI
on 2026-07-14.

Decision: **rolled back; `pack1-adapter4` remains champion**.

## Frozen inputs and lineage

- Candidate: `pack1-adapter7`
- Parent: `pack1-adapter4`
- New examples: exactly `190-201`, the 12-file frozen V2 multi-document
  curriculum
- Candidate lineage: the 24 champion IDs plus exactly `190-201`
- H1 challenges: `47-52`, evaluation-only and absent from candidate lineage
- Preprocessing: 33 rows, zero changed rows, maximum 1,499 tokens at the
  frozen 1,536-token limit
- Adapter artifact SHA-256:
  `5eb65babe29d897fd9cc5f47484f59ab4bed4f4edc01f3dad4244e3735b17472`

## Resource audit

- 64/64 optimizer updates completed.
- 14 adapter tensors updated; 62 frozen parent tensors preserved.
- MLX-reported peak: `5.656 GB`.
- Independently sampled combined parent-plus-trainer RSS peak: `7.879 GB`.

The former 73-118 GB allocation defect did not recur.

## Gate result

The comparable 50-task baseline was `0.711667` whole-system and `0.705000`
weights-only. The candidate scored `0.651667` and `0.645000`.

- Whole-system wins/losses: `0/3`
- Weights-only wins/losses: `0/3`
- Regressions: tasks `9`, `17`, and `19`, each `1.0 -> 0.0`
- H1 exact wins/losses: `0/0`; all six remained at `0.0`
- Generic retention: `12/12` before and after
- Inner checks: `29/29` before and after
- Promotion: vetoed by the score gate and catastrophic-task regression guard
- Exact GovMachine SIMPLE harness: not run, per the frozen gate

## H1 behavior

Challenges 47, 48, 50, and 51 were effectively unchanged. Challenge 49 moved
toward the requested item schema but emitted duplicate object keys, invented
placeholder members, and still scored zero. Challenge 52 became shorter and
used the requested ambiguity framing, but multiplied the adhesion ambiguity
incorrectly (`460` instead of preserving the unresolved `460` versus
`2 x 230,000`) and omitted the Annex A/Annex E contradiction.

No H1 prompt, evidence, or target was copied into training.

## Direct curriculum fit audit

After rollback, the 12 V2 examples were regenerated once with the frozen
champion and once with candidate adapter 7, using each example's native chat
prefix and mechanical JSON-leaf scorer. This diagnostic never used H1.

- Champion mean leaf score: `0.080688`; 4/12 nonzero; 0/12 perfect.
- Candidate mean leaf score: `0.125631`; 7/12 nonzero; 0/12 perfect.
- Positive candidate deltas: examples `190`, `196`, `197`, and `199`.

The candidate internalized fragments of four schemas but could not reproduce a
single training target completely. The immediate bottleneck is therefore
adapter/update capacity before H1 transfer. Adding more source documents without
changing that bottleneck is not justified by this result.

## Structural replay defect

The V2 cohort contained 12 final-answer trajectories. The bounded eight-row
champion replay selected one initial-call row and one continuation-call row.
Global action balancing then filled 13 tool-action slots by alternating only
those two rows. The resulting 33-row file contained 15 tool targets, all copies
of one old edital-specific `get_bundle_index -> search` pair.

That replay technically balanced action counts but did not preserve action
diversity. The candidate consequently skipped enumeration and guessed search
arguments on tasks 9 and 17, and stopped after search instead of reading on task
19. The next run is blocked until balancing draws minority actions across the
full approved champion pool, using conversation structure and immutable IDs
only.
