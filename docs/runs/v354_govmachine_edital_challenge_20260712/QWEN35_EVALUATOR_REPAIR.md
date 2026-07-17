# Qwen 3.5 evaluator repair

Implemented: 2026-07-14 (America/Sao_Paulo).

## Finding

The stage ablation exposed both real update instability and deterministic
rubric noise. Markdown emphasis split phrases such as `does **not** create`, and
minor descriptive insertions such as `two distinct titles` failed exact phrase
checks for `does not create` and `two titles`.

This did not overturn either rollback. A read-only replay using the repaired
matcher removes the wording-only losses, but plain-only still has a weights-only
loss on task 5 and tool-only still has a weights-only win on task 2 balanced by
a loss on task 7. Both gates remain failed.

## Generic repair

New rubrics may opt into `concept_groups`. The deterministic matcher:

- compares Unicode-normalized word tokens rather than raw Markdown text;
- tolerates a regular trailing-s plural;
- allows one preregistered descriptive token between phrase terms by default;
- preserves word order and a bounded gap;
- hard-fails if any `forbidden_concept_groups` claim is present.

Legacy `keywords` and `keyword_groups` keep their exact frozen behavior. The
repair therefore cannot revise any completed campaign after observing its
answers.

New UI-authored separate challenges now use this contract. The nontechnical
form also accepts optional **Wrong claims that must fail**, making contradictions
explicit rather than hoping a positive keyword list will detect them.

## Scientific boundary

This is model-, domain-, and language-content agnostic evaluator
infrastructure. No edital term, GovMachine field, model name, tool name, sealed
answer, or target output is encoded in the matcher. It is measurement repair,
not training and not a promotion event.
