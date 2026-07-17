# H1 transfer round 11 capacity freeze

Frozen: 2026-07-14, before starting the next UI practice run.

## Single controlled capacity change

Round 10 showed only `0.125631` mean JSON-leaf fit on its own 12-example
curriculum and zero perfect training examples. Round 11 therefore changes one
training-capacity variable:

- `mlx_trainable_tail_layers`: `1 -> 2`

Everything else remains fixed: Qwen3.5 4B 4-bit base, rank 8, four LoRA layers,
learning rate `1e-5`, two requested epochs capped at 64 updates, 1,536-token
completion-preserving limit, batch size 1, gradient checkpointing, and 13 GiB
watchdog.

## Cohort and replay

- The one-time generic retry rule selects exactly the latest tied rejected
  cohort, examples `190-201`.
- If this cohort is rejected again its attempt count becomes higher than other
  pending lessons, so normal least-attempted rotation resumes.
- Bounded replay remains examples `1, 40, 70, 71, 72, 144, 171, 176`.
- Action balancing is now allowed to draw from every approved champion action
  row. The 13 balancing slots rotate over `71, 72, 148, 151`, alternating
  initial and continuation stages.
- Expected training rows: 33; expected optimizer updates: 64.

Frozen implementation hashes:

- Config: `deed28910a0da9975e76572a1b390e81d03513f8236b012a9f6e467533882abc`
- Controller: `c912deee51e6d80cb85aba5232641dc29ddd6b89ba6d5e44e55ab9e9ea858f18`
- V2 curriculum freeze: `11f2e1e0161f535f88ad1c58a5f8577aa15d88de69a1112ea5e31be4b2a5b6bc`

The selector and replay logic use only attempt counts, recency, conversation
roles, offered-tool presence, and immutable IDs. They contain no domain, edital,
H1, task-prompt, tool-name, or answer-content condition.

## Frozen gate

The H1 promotion gate remains unchanged: mean at least 0.75, at least two H1
wins, zero material H1 regressions, retention 12/12, clean lineage, and retained
grounding. The exact GovMachine SIMPLE harness remains forbidden unless every
gate condition passes. MEDIUM and DEEP remain downstream of SIMPLE.
