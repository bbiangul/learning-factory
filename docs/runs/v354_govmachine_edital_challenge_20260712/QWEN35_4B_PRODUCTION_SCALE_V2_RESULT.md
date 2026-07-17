# Qwen 3.5 4B production-scale v2 (schema-fair) result

Completed: 2026-07-15 (America/Sao_Paulo).

## Verdict

Deployed by the product merit gate at **0.8155** in both lanes (clean base
0.3125), retention 12/12, peak 9.23 GB, training loss 0.28 → 0.04 over 48
updates. Promotion exactness is 4/8, short of the frozen bar, so the
GovMachine rerun stays blocked; but the schema-fair recontract worked as
designed — the residual misses are now specific, mechanical, and fully
fair to measure:

| task | type | base | candidate | residual defect |
|---:|---|---:|---:|---|
| 1 | final, family p1 | 0.0 | 0.714 | row misalignment: dropped the main metric row, shifted others up |
| 2 | final, family p2 | 0.0 | 0.905 | `<workspace>` filled with store id; margins got observed values |
| 3 | final, family p1 | 0.0 | 0.952 | two leaves: `<workspace>` slots filled with store id |
| 4 | final, family p2 | 0.0 | 0.952 | two leaves: margin values misbound |
| 5 | next action, unseen verbs | 0.0 | 0.0 | jumped to `open_*` instead of index-first `survey_*` (base fails too) |
| 6-8 | next action | 1.0/1.0/0.5 | 1.0/1.0/1.0 | none |

## Interpretation

The declared-spec curriculum transferred: unseen 16-key nested schemas are
now rendered with the right keys, nesting, sentence template, dates,
verdicts, teams, stores, and audit blocks — 38 to 40 of 42 leaves exact on
three of four finals. Two placeholder-binding ambiguities and one
verb-generalization gap remain:

1. `<workspace>` does not name the evidence field it binds to (`class=`),
   so under pressure the model substitutes another prompt string (the store
   id). Same class of slip binds `<number>` placeholders in enumeratively
   ambiguous rows (margin ← observed).
2. The index-first opening action is keyed to seen tool names (inventory,
   map) rather than tool descriptions; with unseen gamma verbs both clean
   base and candidate skip to the read tool.

## Preserved evidence

- checkpointed database, integrity `ok`, SHA-256
  `8e009e30d32b5c8a573dd2b44cabb1640839913304240eb8db4231a0a49e5b95`;
- gate JSON `job1_train_result.json`, SHA-256
  `e90c186789cac68fc087b67184fc50df167c067b88d1cb59c37e780a62f82b62`;
- champion adapter, SHA-256
  `e5427a7bb1d7501523b8b4ef035261f42f52388b8372e2f20370962fb730ecd4`;
- UI provenance: workspace, 32 imports, single Practice start through the
  visible UI; imports byte-exact verified; prohibited-content zero hits.

## Binding next step

Curriculum v3, frozen separately: identical structure to v2 with (a) every
placeholder renamed to its exact evidence key (`<class>`, `<observed
number>`, `<limit number>`, `<sample_count number>`, `<quality_index
number>`, `<quality_floor number>`, `<primary store>` …), (b) arrays fully
enumerated in the declared skeleton (one explicit row skeleton per expected
row, no "repeat per item" instruction), and (c) training next-action tasks
spread over four tool-verb families so the index-first policy binds to
descriptions, not names. Promotion and long-gate verb families stay unseen.
Same backbone, recipe, guard, UI flow, and unrelaxed ladder.
