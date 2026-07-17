# v273: Level-2 self-improvement through the shipping product — CLOSED

The product controller, given only probe tasks (with checkers) and a
bridge-example generator as pack configuration, executed the full loop with
no experimenter decision inside it:

| step | result |
|---|---|
| 1. probe bare (knowledge / skill / composed) | 1.0 / 1.0 / 0.0 |
| 2. diagnose | "composition" (correct) |
| 3. generate + verify curriculum (execution) | 200 staged / 0 rejected |
| 4. train via ordinary train_and_gate | trained |
| 5. merit gate (EXECUTABLE rubrics) | baseline 0.0 -> candidate 1.0, **deployed** |
| 6. blind tax on 12 unseen values (deployed weights) | **1.000** |

## F20 (found and fixed on the way): the gate is only as honest as its judge
Two earlier runs wrongly ROLLED BACK a candidate that scores 1.0 blind:
(a) substring keyword inflation ("180000" in "1800000", ubiquitous "for");
(b) even discriminative keywords failed — wrong-band code contains the right
VOCABULARY ("tabela", "nominal", "break") and scored 0.9. Keyword judges
measure vocabulary; correctness lives in execution. Fix shipped in the
product judge: executable rubrics ({"exec_expected": value}) — extract the
fenced code, run sandboxed, compare the printed ANSWER. Right-words-wrong-
values now scores exactly 0. Unit-tested; suite 646/646.

## Scope, honestly
The factory now diagnoses which link of a capability chain is broken
(knowledge / skill / composition), generates its own verified bridge
curriculum, trains, and self-gates on execution — end to end in the product.
Still supplied by the pack designer: the probe tasks and the bridge-example
TEMPLATE (the generator). Auto-authoring probes/generators from raw failures
remains open. Single domain, single run, invented/scorer-bound caveats as in
Sections 6.5-6.7 of the paper.
