# H1 evaluation rubric freeze

Frozen: 2026-07-14, before semantic access to H1.

## Frozen H1 identity

- Edital: `/Users/brunobiangulo/Downloads/92774405900572026000/P.E. 90057_2026 - ED. 11109.pdf`
- SHA-256: `230365a931887051ce09617786da534c60e81525eb6fe69d585776c712c1ec8d`
- Item relation: `/Users/brunobiangulo/Downloads/92774405900572026000/RelacaoItens92774405900572026000.pdf`
- SHA-256: `71792e4662f3a16870a1ca7bb8d5de9935c618573d9509c65ba0b2b3a81c2a92`

Neither document had been semantically opened when this rubric and the curriculum manifest were frozen.

## Evaluation-only micro-holdouts

After H1 is opened, create exactly six locked, evaluation-only native tool-trajectory challenges. Their prompts, tool results, and targets must never enter `adapter_training_example`.

1. Identity and principal legal regime.
2. Portal/session plus distinct operational dates.
3. Item/group/adjudication structure, including every avulso versus explicit group visible in the relation file.
4. Technical and economic-financial qualification; no invented percentages.
5. Contract term, guarantee, delivery/operation, and any cross-document contradiction.
6. Risk/clarification judgment: separate explicit defect from missing evidence and never fabricate a legal citation.

Each target must:

- have at most six top-level fields, including `fontes`;
- be at most 384 tokenizer tokens;
- cite literal H1 evidence with document, line range, section, and page where available;
- preserve conflicts instead of resolving them silently;
- use only tools from the unchanged GovMachine harness;
- be saved through the visible Learning Factory UI as a separate challenge.

## Micro-holdout promotion gate

A candidate is eligible for the exact H1 SIMPLE harness only if all are true:

- candidate aggregate on the six H1 challenges is at least 0.75;
- at least two H1 challenges improve over the current champion;
- zero H1 challenges regress materially;
- the generic independent retention suite remains 12/12;
- no challenge prompt/reference appears in the candidate training-example IDs;
- preprocessing retained grounding for every training row.

Challenge 46 and PE17 can be used only as diagnostic history; neither contributes to this gate.

## Exact GovMachine comparison rubric

Run the unchanged GovMachine harness, changing only the model endpoint, after the micro gate. Score the model and DeepSeek V4 Flash against the same H1 source.

| Dimension | Weight |
|---|---:|
| Correct factual/schema leaves | 50% |
| Critical-field recall | 20% |
| Literal/resolvable source support | 15% |
| Absence of unsafe invention | 15% |

Critical errors include: wrong principal regime, invented group/adjudication structure, conflated dates, wrong value/base, fabricated legal citation, silently resolving a material document conflict, or converting missing evidence into a factual claim.

To beat DeepSeek at a level, the learned model must score at least five percentage points higher, have no more critical errors, and produce valid schema output. SIMPLE must pass before MEDIUM; MEDIUM before DEEP. A rejected adapter never runs the exact harness.

GLM remains optional adjudication only: at most one authorized call per disputed level, never a training source for H1.
