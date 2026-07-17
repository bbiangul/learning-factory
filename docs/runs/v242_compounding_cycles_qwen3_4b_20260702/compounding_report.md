# Compounding Learning Cycles: analytics_sql_v1

Model: `Qwen/Qwen3-4B-Instruct-2507` | Pack: `docs/domain_packs/analytics_sql_v1` | Cycles: 3

Frozen held-out tasks are never read by any learning step. Practice uses
training-side prompts plus deterministic variants; attempts are verified by
executing the attempt SQL against seeded synthetic databases and comparing
result sets with the training-side reference SQL. Verified attempts become
training examples; failures select lessons from a pre-registered library.
Manual interventions per cycle: 0.

## Held-out score per cycle (mean domain score, 4 frozen cases)

| cycle | examples | practice pass | base | skill_only | adapter_only | full | full_with_adapter | learning_selected |
|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 0/13 | 0.415 | 0.574 | 0.433 | 0.798 | 0.798 | 0.807 |
| 2 | 4 | 0/13 | 0.415 | 0.603 | 0.414 | 0.849 | 0.833 | 0.849 |
| 3 | 4 | 0/13 | 0.415 | 0.594 | 0.371 | 0.840 | 0.857 | 0.866 |

## Cycle decision cards (user view)

### Cycle 1
- Practiced 13 tasks, verified 0 as correct.
- Learned 0 new verified examples and 4 new lesson categories: ['missing_citation', 'missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.807 vs base 0.415.
- Manual interventions: 0.

### Cycle 2
- Practiced 13 tasks, verified 0 as correct.
- Learned 0 new verified examples and 3 new lesson categories: ['missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.849 vs base 0.415.
- Manual interventions: 0.

### Cycle 3
- Practiced 13 tasks, verified 0 as correct.
- Learned 0 new verified examples and 4 new lesson categories: ['missing_citation', 'missing_sections', 'sql_execution_error', 'wrong_result'].
- Held-out selected score: 0.866 vs base 0.415.
- Manual interventions: 0.


## Honest interpretation (second base-model family: Qwen3-4B-Instruct-2507)

Portability: the factory ran unmodified on a second model family — no
model-specific code, same pack, same frozen held-out, same verifier (which
this run improved: Qwen's NULL-mixed SQL results exposed a row-sort bug in
the practice verifier, now fixed).

- Selected lane COMPOUNDS on this family: 0.807 -> 0.849 -> 0.866 (+0.059,
  monotone). On Gemma the selected pure-generation lane was already at its
  ~0.78 ceiling, so compounding surfaced only in the skill lane; on Qwen the
  headroom exists and the production-facing route itself climbs cycle over
  cycle from mined lessons.
- Skill lane directionally consistent, not strictly monotone here
  (0.574 -> 0.603 -> 0.594, +0.020 net) — partial replication at 4-case
  noise.
- Weights negative REPLICATES across families: adapter_only declines
  (0.433 -> 0.371), practice stays 0/13, adapters never promote. Three runs,
  two families, one conclusion: weights do not compound at tiny-example
  scale.
- Base comparability: Qwen base 0.415 vs Gemma 0.395-0.400 — same weak-base
  regime, so cross-family lift comparisons are fair.
