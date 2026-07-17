# v314 — Cognitive-core system scope repair

## Result

| gate | score | status |
|---|---:|---|
| retrieval-off v1 executor | 0.958 (48 cases) | pass |
| undefined named-rule refusal | 1.000 (16 cases) | pass |
| explicit v2 source override | 0.750 (16 cases) | pass |
| general controls | 0.833 (6 cases) | pass |
| scope false-positive controls | 4/4 | pass |

Overall: **PASS**.

## Reading

v312 proved the adapter learned the invented Neral rule but also exposed that its
weights did not know the boundary of that knowledge. v313 tried to bake both
execution and abstention into one LoRA; it fixed refusal (1.000) by destroying
execution (0.500), so its gate rejected it. v314 keeps the strong v312 executor
and assigns scope to a domain-neutral controller guard backed by learned pack
material. Known and inline-defined rules reach the model; absent proper-noun
rules are refused without inventing a definition.

This is adaptive system evidence, not an independent replication and not proof
of universality across arbitrary domains.
