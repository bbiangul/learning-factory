# H1 round 14 two-tail capacity audit

Run completed on 2026-07-14 under the frozen protocol in
`H1_ROUND14_CAPACITY_FREEZE.md`.

## Verdict

Round 14 is **rejected**. The second trainable tail layer increased direct fit
to the approved V3 curriculum, but it did not produce exact curriculum
reproduction, did not transfer to any H1 holdout, and regressed two previously
solved locked tasks. `pack1-adapter4` remains the champion.

The exact GovMachine SIMPLE harness was not run. MEDIUM, DEEP, H2, and the
sealed final edital remain unopened by this round.

## Frozen run identity

- Learning Factory job: `14`.
- Candidate registry row: `10`, `pack1-adapter11`.
- Parent: `pack1-adapter4`.
- New examples: exactly `202-213` (12).
- Replay examples: exactly `1, 40, 70, 71, 72, 144, 171, 176` (8).
- Structurally balanced copies: 13; final training rows: 33.
- Updates: 96; LoRA rank/scale: 8/16; learning rate: `1e-5`.
- Trainable tail layers: 2; maximum prepared length: 1,024.
- Candidate artifact SHA-256:
  `70e89cc6b81c8d06e9669633a2e74a28efeb3bf274a42e647a8e1ddbbd17425f`.

The candidate and parent each contain 62 adapter tensors. Exactly 30 tensors
changed, all in model layers 30 and 31; 32 tensors remained byte-identical.
This matches the pre-registered capacity intervention and rules out an
accidental full-adapter rewrite.

## Resource result

- MLX reported peak active memory: 11.356 GB.
- Independent sampler: 1,162 samples.
- Independent parent peak RSS: 6,401.0 MB.
- Independent child peak RSS: 3,451.7 MB.
- Independent combined peak RSS: 7,126.9 MB.
- The frozen 13 GB physical-memory guard did not trip.

The two-tail configuration is therefore operationally viable on this machine.
It did not reproduce the earlier runaway 73-118 GB footprint.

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

## Independent H1 gate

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
- clean lineage and grounded outputs retained: lineage **pass**, output quality
  **fail**.

Task 49 is a material regression even though the strict score was already
zero: the champion output included UST, the R$171 unit price, and the
R$39.33 million total, while the candidate omitted the unit and unit price.
Task 51 still confused the one-year ARP term with guarantee deadlines. Task 52
still converted the 230,000-versus-double-quantity ambiguity into an unsupported
recommendation. Whole-system and weights-only H1 outputs were identical, so
notes did not hide or repair the failure.

## Direct V3 curriculum fit

This diagnostic replays each approved native-chat lesson only up to its final
assistant turn, withholds that turn, and scores the generated JSON leaves. It
is not a promotion evaluator.

| adapter/checkpoint | mean | nonzero | exact |
|---|---:|---:|---:|
| champion | 0.037500 | 2/12 | 0/12 |
| step 16 | 0.051389 | 3/12 | 0/12 |
| step 32 | 0.047917 | 3/12 | 0/12 |
| step 48 | 0.037500 | 2/12 | 0/12 |
| step 64 | 0.072222 | 4/12 | 0/12 |
| step 80 | 0.140972 | 7/12 | 0/12 |
| step 96 / final | 0.172917 | 5/12 | 0/12 |

The final candidate learned meaningful portions of examples 203, 207, 209,
210, and 211. Example 211 reached 0.75 and preserved the 12-month term, the
up-to-10-year extension, the 5% guarantee, and the 90-day tail with locators.
However, field-name drift, omitted qualifiers, malformed JSON, and compressed
source objects prevented exact reproduction across the cohort.

Artifacts:

- `round14_atomic_capacity_fit.json`, SHA-256
  `bc1b66a399f7176c91fca621e8efca1b0caffb5ba55402b9a5174b20017f03e5`;
- `round14_atomic_capacity_checkpoint_fit.json`, SHA-256
  `90fb49c6283cc534271a42b25b7e55f1736326ac62cb1064284db3c5e2b69b69`.

The checkpoint curve does not support an overtraining explanation: fit was
highest at the final checkpoint and remained 0/12 exact throughout. The current
bottleneck is reliable schema/qualifier representation and transfer, not a
late-checkpoint collapse.

## Visible UI verification

The run was started and its outcome inspected through the Learning Factory UI.
The Practice page reported: new version weakened checks; previous version kept;
nothing was replaced. The Progress page still showed the kept version at 81%
with notes and 80% without notes, with job 14 recorded as a refused round.

This is the correct final-user behavior: the system makes partial learning
attempts visible without silently deploying a worse model.

## What this establishes

Round 14 is useful negative evidence, not a challenge success. It establishes
that two-tail local training fits safely, genuinely changes a broader bounded
set of weights, and learns substantially more of the taught semantic content
than one-tail training. It also establishes that this is still insufficient to
claim transferable edital-analysis competence or superiority over DeepSeek.

The next admissible intervention must be frozen independently of H1 answers and
derived from the public GovMachine output contract plus approved non-H1 source
documents. It should target stable schema emission and qualifier preservation;
it must not select a checkpoint using H1 and must continue to protect the
existing champion, retention probes, H2, and the sealed edital.
