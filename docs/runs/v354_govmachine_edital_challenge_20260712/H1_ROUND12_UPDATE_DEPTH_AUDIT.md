# H1 transfer round 12 update-depth audit

Run: Learning Factory practice job `12`, started and observed through the
visible Practice UI on 2026-07-14.

Decision: **rolled back; `pack1-adapter4` remains champion**.

## Frozen execution

- Candidate: `pack1-adapter9` (adapter registry ID `8`); the failed,
  unregistered `pack1-adapter8` directory was not reused.
- Parent: `pack1-adapter4`.
- New cohort: exactly examples `190-201`, the frozen 12-file V2 curriculum.
- Training file: 33 rows: 12 new, 8 replay, 13 structural balancing copies,
  plus 3 general anchors.
- Preprocessing: zero changed rows; maximum 1,499 tokens.
- Training: 96/96 optimizer updates, one trainable tail layer, rank 8.
- Tensor comparison: 14 of the 62 combined adapter tensors differ from the
  parent; the other 48 are byte-identical.
- Candidate artifact SHA-256:
  `d7afa4968fdb57614ebcb5c5c28ec86d713572359f74907c97cf976660833218`.

## Resource result

- MLX-reported peak: `5.664 GB`.
- Independent parent-plus-trainer RSS sample: `7.626 GB` peak
  (`3.764 GB` parent, `3.862 GB` child).
- No memory guard, swap storm, process crash, or artifact reuse occurred.

The former 73-118 GB allocation defect did not recur.

## Gate result

The comparable 50-task baseline was `0.711667` whole-system and `0.705000`
weights-only. The candidate scored `0.671667` and `0.665000`.

- Whole-system wins/losses: `0/2`.
- Weights-only wins/losses: `0/2`.
- Regressions: tasks `9` and `17`, each `1.0 -> 0.0` in both lanes.
- In both cases the champion enumerated the unknown collection first, while
  the candidate jumped directly to a search with an invented identifier.
- H1 exact wins/losses: `0/0`; all six remained `0.0`.
- Generic retention: `12/12` before and after.
- Inner checks: `29/29` before and after.
- Exact GovMachine SIMPLE harness: not run, per the frozen gate.

H1 task 49 moved toward the requested item schema but omitted unit price and
emitted duplicate keys. Task 52 collapsed into a repeated `O recorte do...`
string and lost the source conflict. Those are material invalid-output failures,
not scorer-only misses.

## Direct curriculum fit

After rollback, the champion and candidate each regenerated the 12 V2 final
assistant turns from their native system/user/search/result prefixes. The
mechanical scorer was the same structural JSON-leaf scorer used by trajectory
evaluation.

- Champion: mean `0.080688`, 4/12 nonzero, 0/12 perfect.
- Round 12 candidate: mean `0.151181`, 8/12 nonzero, 0/12 perfect.
- Evidence artifact:
  `round12_curriculum_fit.json`, SHA-256
  `ac77dbda7300434c40a34987a21f8ae45aaff7d496a76e7b2e219dde79b22671`.

The extra low-memory updates increased partial internalization but did not
produce one exact lesson. Errors included an unsupported Lei 8.666/1993,
an invented Fundep portal URL, wrong field shapes, and a fictional item.

## Product UX

The Practice screen showed the long-running comparison and then the final
decision: the new version weakened checks, the previous version was kept,
nothing was replaced, and varied examples were recommended. This accurately
communicated self-learning with a fail-closed outcome. The remaining UX issue is
that the roughly 21-minute job exposes one broad comparison label rather than
baseline/training/challenge/retention subphases.

## Consequence

Repeating the same high-entropy 6-field curriculum at greater update depth is
not justified: fit improved only partially and orchestration regressed. The next
round uses new, shorter, evidence-grounded lessons across the same non-H1 source
families, testing the project's stated low-entropy-to-high-entropy curriculum
principle without changing the proven low-memory training configuration.
