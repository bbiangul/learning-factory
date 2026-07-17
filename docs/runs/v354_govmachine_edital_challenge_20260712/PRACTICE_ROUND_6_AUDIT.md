# Practice round 6 audit — native tool evaluation

## Final decision

**Rolled back after gate-policy audit.** The original controller marked adapter 6
as deployed because its whole-system score rose and its inner/ordinary-retention
checks did not regress. Audit immediately found that its weights-only score had
fallen. Since the external GovMachine harness consumes the adapter itself, a
retrieval-assisted gain cannot authorize a weaker cognitive core. Champion 3 was
restored before any exact GovMachine or sealed run.

The gate now requires non-regression in both whole-system and weights-only means,
in addition to inner and ordinary-retention guards. A regression test reproduces
the round-6 failure mode.

## Intervention and integrity

- 82 examples: 64 legacy corrections and 18 native tool trajectories.
- 12 new varied traces; zero occurrences of challenge IDs `notice-A`, `draft-B`,
  `notice-C`, or `contract-Z` in training data.
- Two epochs, 164 steps, learning rate 5e-6.
- Loss 2.696 at step 82 to 1.356 at step 164.
- Peak memory 8.017 GB.
- Dataset SHA-256: `4b7647ab2021b4d612d366bbe276e5276de9eda27be89f0fc0b1d5e18aa2bb7c`.
- Adapter SHA-256: `51d7254aae82a9eae11a4ddd78dc71f88a620171768baa8788f0f9db19232e6f`.

## Aggregate result

| Measure | Champion 3 baseline | Adapter 6 candidate |
|---|---:|---:|
| Whole-system mean | 0.263021 | 0.333333 |
| Weights-only mean | 0.190104 | 0.169271 |
| Inner checks passed | 36 | 37 |
| General retention | 11/12 | 11/12 |

Whole-system had 6 wins and 1 loss. Weights-only had 3 wins and 8 losses. The
weights-only regression is dispositive even though the whole-system mean and
inner count rose.

## Unseen native trajectory evidence

The new native evaluator produced auditable OpenAI-compatible responses:

- Task 29, search after index: champion 3 emitted a malformed non-executable
  string; adapter 6 emitted an executable offered `search` call with the correct
  `notice-A` document but imperfect keywords (score 0 → 0.5).
- Task 30, bounded read after hit: both emitted exact `read_lines` with
  `doc_id=draft-B`, `start_line=410`, `end_line=438` (1.0 → 1.0).
- Task 31, continue after identity evidence: champion 3 stopped with prose;
  adapter 6 emitted an executable offered `search` call for the correct
  `notice-C` document, but its keywords repeated `ateste` (0 → 0.5).
- Task 32, final JSON after complete evidence: both stopped with copied request
  prose and produced no JSON (0 → 0).

This is genuine cross-document next-action learning, but it is incomplete and
does not yet justify a GovMachine harness run. The next curriculum must improve
argument selection and evidence-to-final-JSON behavior without reducing the
weights-only aggregate.
