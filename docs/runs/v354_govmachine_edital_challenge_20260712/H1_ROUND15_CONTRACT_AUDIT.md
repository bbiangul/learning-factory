# H1 round 15 repeated-contract curriculum audit

Run completed on 2026-07-14 under the frozen protocol in
`MULTIDOC_CURRICULUM_V4_CONTRACT_FREEZE.md`.

## Verdict

Round 15 is **rejected**. Repeating four public GovMachine SIMPLE contract
shapes across three approved, non-H1 source families produced measurable
partial learning of the taught contract, but no exact lesson reproduction, no
H1 transfer win, and two catastrophic regressions on previously solved locked
tasks. `pack1-adapter4` remains the champion.

The exact GovMachine SIMPLE harness was not run. MEDIUM, DEEP, H2, and the
sealed final edital remain untouched by this round.

## Frozen run identity

- Learning Factory job: `15`.
- Candidate registry row: `11`, `pack1-adapter12`.
- Parent: champion `pack1-adapter4`.
- New examples: exactly `214-225` (12), imported and started through the
  visible Learning Factory UI.
- Replay examples: exactly `1, 40, 70, 71, 72, 144, 171, 176` (8).
- Structurally balanced copies: 13; final training rows: 33.
- Updates: 96; LoRA rank/scale: 8/16; learning rate: `1e-5`.
- Trainable tail layers: 2; maximum prepared length: 1,024.
- Candidate artifact SHA-256:
  `f5be890e868fd238294b1b77ed29184fb7af41dc6ed2a1b22eec2087234351f8`.

The parent and candidate each contain 62 adapter tensors. Exactly 30 tensors
changed, all in model layers 30 and 31, while 32 tensors remained
byte-identical. This matches the frozen capacity intervention and rules out an
accidental full-adapter rewrite.

## Resource and interruption result

- MLX reported peak active memory: 11.358 GB.
- The 13 GB physical-memory guard did not trip.
- Checkpoints were persisted at updates 16, 32, 48, 64, 80, and 96.
- The earlier 73-118 GB runaway footprint did not recur.

After optimizer completion and candidate persistence, the live process became
stuck during candidate evaluation in a stale Hugging Face/CloudFront TLS
connection. No optimizer state or score was inferred from the interrupted
process. The process was stopped and job 15 was recovered offline with
`scripts/resume_candidate_gate.py`, which reused only the already-persisted
candidate, verified its path, registry identity, and lineage, then reran the
ordinary baseline, candidate, inner, retention, and promotion evaluators. The
normal controller wrote the final rollback result. This recovery mechanism is
model-, domain-, task-, and score-independent; it does not change a gate or
manufacture a passing result.

## Ordinary product gate

| measure | champion | candidate | decision |
|---|---:|---:|---|
| With notes / whole system | 0.711667 | 0.671667 | worse |
| Without notes / weights only | 0.705000 | 0.665000 | worse |
| Wins / losses, each lane | - | 0 / 2 | fail |
| Inner checks | 29/29 | 29/29 | preserved |
| General retention | 12/12 | 12/12 | preserved |

Locked tasks 9 and 17 each fell from 1.0 to 0.0 in both lanes. The fail-closed
controller rolled the candidate back and kept the previous version.

## Independent H1 development gate

All six H1 scores were 0.0 in both whole-system and weights-only lanes:

| H1 task | topic | champion | candidate |
|---:|---|---:|---:|
| 47 | identity and regime | 0.0 | 0.0 |
| 48 | portal and dates | 0.0 | 0.0 |
| 49 | item and adjudication | 0.0 | 0.0 |
| 50 | qualification | 0.0 | 0.0 |
| 51 | contract and guarantee | 0.0 | 0.0 |
| 52 | contradictions and risk | 0.0 | 0.0 |

Frozen H1 gate result:

- mean at least 0.75: **fail** (`0.0`);
- at least two H1 wins: **fail** (`0`);
- zero material H1 regressions: **fail**;
- ordinary retention 12/12: **pass**;
- clean lineage: **pass**;
- grounded, contract-conformant output: **fail**.

Some candidate answers retained useful source facts, including the H1 item
quantity, unit, unit price, total, contract term, and guarantee percentage.
They nevertheless used the wrong output paths or omitted required source
objects. Task 52 materially regressed into repeated duplicate keys and was
truncated mid-value. Whole-system and weights-only H1 outputs were identical,
so notes did not hide or repair the failure.

H1 is adaptive development evidence at this stage, not a clean final estimate.
No H1 prompt, target, source excerpt, value, locator, or tool result entered the
V4 curriculum or candidate lineage.

## Direct V4 contract fit

This diagnostic replays each approved native-chat lesson only up to its final
assistant turn, withholds that turn, and scores generated JSON leaves. It is
not a promotion evaluator and it does not use H1.

| adapter/checkpoint | mean | nonzero | exact |
|---|---:|---:|---:|
| champion | 0.116667 | 8/12 | 0/12 |
| step 16 | 0.116667 | 9/12 | 0/12 |
| step 32 | 0.141667 | 9/12 | 0/12 |
| step 48 | 0.170833 | 10/12 | 0/12 |
| step 64 | 0.143750 | 7/12 | 0/12 |
| step 80 | 0.222917 | 11/12 | 0/12 |
| step 96 / final | 0.220833 | 11/12 | 0/12 |

The final candidate improved mean taught-contract fit by 0.104167, or about
89% relative to the champion, and made three more lessons partially correct.
It learned stable field names, normalized values, nested `fontes` objects, and
some approved output enums. It still swapped fields, shortened evidence
locators, omitted qualifiers, emitted strings where arrays were required, and
occasionally repeated content until the generation limit. No checkpoint
produced an exact lesson.

The step-80 checkpoint was marginally higher on this non-H1 diagnostic, but it
was not evaluated on H1 or selected for promotion. A 0.002083 fit difference
with zero exact lessons is insufficient evidence to spend another adaptive H1
look, and no checkpoint may be selected using H1.

Artifacts:

- `round15_contract_fit_champion.json`, SHA-256
  `a51f9922a7210ad8896b446dec9f1d4a4688c4bc8c0c26e233275df1a7bba5b5`;
- `round15_contract_fit_candidate.json`, SHA-256
  `5062c1aae01cebb8f5c1f3c6d86b83d28358d446920a34460b52df0762277588`;
- `round15_contract_checkpoint_fit.json`, SHA-256
  `b1fca445c7dd715a6305c017d08aa58456cc5f2916025f3f7833d2f9d22e1cb3`.

## Visible UI verification

The run was imported, started, and inspected through the Learning Factory UI.
After offline recovery, the Practice page showed job 15 as done with the
receipt: the new version weakened checks; the previous version was kept;
nothing was replaced. The suggested next action was to add varied examples
before retrying. The Progress page still showed the active kept version at 81%
with notes and 80% without notes and explicitly stated that the latest attempt
did not replace it.

This is the intended final-user safety contract: partial learning attempts are
visible and explained without silently deploying a weaker model.

## What this establishes

Round 15 is useful negative evidence and evidence of actual bounded learning.
The candidate changed only the intended adapter tensors and improved withheld
final-turn reproduction across independently sourced lessons, so the result is
not a hard-coded edital lookup. At the same time, exact fit remained zero,
unseen H1 transfer remained zero, and generic locked behavior regressed. It
therefore does not support a claim of transferable edital-analysis competence
or superiority over DeepSeek V4 Flash.

Three consecutive curriculum interventions with the same Qwen3.5-4B backbone
have now produced partial fit without H1 success. The next rational experiment
is a separately frozen backbone screen, beginning with inference and LoRA
train/reload compatibility under a strict memory guard. It must continue to
protect the accepted champion and may not touch the exact GovMachine harness,
H2, or the sealed edital unless the existing gates authorize them.
