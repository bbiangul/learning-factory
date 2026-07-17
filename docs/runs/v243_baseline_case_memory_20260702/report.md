# Named Baseline: Memento-Style Case Memory on analytics_sql_v1

Model: `google/gemma-4-E4B-it` (same base as the factory runs) | rounds: 3

Faithful method reimplementation: episodic case bank grown by practice,
verified-first top-2 retrieval as in-context exemplars, no weight updates,
no lessons, no repair, no selection. Same playground, verifier, frozen
held-out tasks, and scoring as v235/v238.

| round | practice pass | bank (verified) | memory_only | memory_plus_sources |
|---|---|---|---|---|
| 1 | 0/13 | 13 (0) | 0.421 | 0.489 |
| 2 | 0/13 | 26 (0) | 0.399 | 0.647 |
| 3 | 0/13 | 39 (0) | 0.409 | 0.564 |

Factory reference on the same pack/held-out (v235, cycle 3): base 0.400,
skill_only 0.619, full 0.722, learning_selected 0.770; official matrix
production route (with tools/repair/selection): 1.000.

## Honest comparison

Identical base model, pack, playground, verifier, frozen held-out, scoring:

- memory_only tracks the base (0.40-0.42 vs base 0.400): with 0/39 practice
  attempts verified, the bank contains only failed exemplars, and retrieving
  failures does not lift a weak model.
- memory_plus_sources reaches 0.49-0.65 with no monotone trend — below the
  factory's pure-generation selected lane (0.77-0.80) and far below the
  production route with tools/repair/selection (1.000).
- No compounding: round 3 is not better than round 2 on either lane.

Mechanistic reading: case-memory self-evolution needs SUCCESSES to store,
so on a domain where the weak agent cannot yet pass verification, its memory
starves. The factory's lesson mechanism is failure-driven — it converts
verified *failures* into corrective constraints — which is exactly why the
factory compounds on the same playground where the case bank cannot (v235:
skill +0.059; v242 Qwen: selected +0.059). The two methods are complementary
in principle, but on hard verified domains, failure-driven learning is the
one that moves first.

Caveats: faithful method reimplementation, not the authors' code; top-2
keyword retrieval (not a trained retrieval policy); n=4 held-out cases;
one domain.
