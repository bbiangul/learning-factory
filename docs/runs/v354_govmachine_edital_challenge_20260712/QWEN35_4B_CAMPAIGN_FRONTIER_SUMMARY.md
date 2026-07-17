# Qwen 3.5 4B campaign frontier summary (v1-v10)

Recorded: 2026-07-15 (America/Sao_Paulo), after ten UI-only campaigns on
clean `mlx-community/Qwen3.5-4B-MLX-4bit` under the unrelaxed nine-item
ladder. Every campaign: freeze before DB creation, byte-exact UI imports,
one visible Practice start, fresh-process verification, retention 12/12,
zero prohibited-content hits, training under the 18 GiB guard.

## Score trajectory on the frozen v3 promotion gate (clean base 0.4375)

| campaign | recipe | corpus | promotion (whole-system/weights-only) |
|---|---|---|---|
| r16 | 1 layer, rank 16 | v1 | 0.667 (gate later retired as not schema-fair) |
| r32 | rank 32 | v1 | 0.696 |
| v2 | rank 32 | declared-spec | 0.815 |
| v3 | rank 32 | evidence-bound | **1.000 — 8/8, fresh-reproduced** |
| v4 | rank 32 | + short flows/quotes/labels | 0.988 (count leaf) |
| v5 | rank 32 | + count variety | 0.988 (count leaf) |
| v6 | rank 32 | + budget==calls | 0.926 (count leaf + collision) |
| v7 | rank 32 | + decorrelated flows | 0.988 (count leaf) |
| v8 | **rank 64** | v7 + doubled signal | **1.000 — 8/8, fresh-reproduced** |
| v9 | rank 128 | + label assignment | 0.875 (destabilized) |
| v10 | rank 64 | + sentence drills | 0.929 (regressed) |

## Best candidate: v8 champion

- promotion: 8/8 exact, both lanes, in-server and fresh-process;
- H1R2: **7/8** (clean base 3/8) — only task 14: mapping judgments to
  declared Portuguese labels per field;
- long gate: **0.976 / 0.976** (clean base 0/2) — the only missed leaf on
  each is the sentence `<metric>` placeholder filled with the numeric
  reading instead of the metric name; audit counts, values, dates, nested
  schemas, teams, stores all exact at 13,760 and 33,155 tokens; 18.8 s and
  44.2 s, far within limits;
- retention 12/12, no regressions, deployed by the product's own gate.

## Established limits (each falsified by direct measurement)

1. Far-context numeric binding (audit count) is solvable — rank 64 fixed
   what four curricula at rank 32 could not.
2. Rank 128 destabilizes; 8,192-token training exceeds the 18 GiB guard
   (22.4 GiB probe). The training ceiling stays at 4,096 versus a 13k/33k
   long-gate regime.
3. The two remaining leaf types resisted every curriculum lever tried:
   - far-context free-text template compliance (sentence `<metric>` slot:
     linguistic prior substitutes the number beyond training length);
   - per-field label mapping in Portuguese context (H1R2 task 14; generic
     English label drills in v9/v10 did not transfer).
4. Curriculum iterations past v8 show negative returns: targeted drills fix
   nothing new and perturb previously exact behavior — the signature of a
   capacity frontier, not a curriculum gap.

## 9B arc addendum (2026-07-15/16, campaigns v11-v17)

Owner approved the backbone step-up to `mlx-community/Qwen3.5-9B-MLX-4bit`
(5.6 GB, training footprint 11.8-13.1 GiB, inside the guard; the 27B is
untrainable here by measured precedent). Seven campaigns:

| campaign | change | promotion |
|---|---|---|
| v11 | v8 corpus, rank 64, 48 updates | 0.801 (3/8) |
| v12 | 3 epochs | 0.804 (counts fixed) |
| v13 | rotated next-action families | 0.804 |
| v14 | stage-biased next-action, 4 epochs | **0.866 (6/8)** |
| v15 | new verb families, attains template | 0.866 |
| v16 | ambiguous index verbs, 6 stage-0 rows | 0.804 (t8 churned) |
| v17 | rank 96 on v14 corpus | 0.866 (= v14) |

Decisive 9B findings:

- **Long task 18 (33,155 tokens) byte-exact including the sentence
  template — the leaf no 4B configuration ever produced.** Far-context
  template compliance is confirmed as a backbone-capacity property.
- H1R2: 7/8 on the v11 diagnostic (task 14 still missed, plus policy
  leaks later trained away).
- Two prior-locked leaves resist five corpora and two ranks: promotion
  task 5 (the unseen index verb "survey" reads as an action; the champion
  opens the record directly — probes show the same for "inventory" and
  "catalog" while five other families work) and task 2 ("LCK-562 opens"
  grammar absorption of the verdict plus the r3 round leaf).

Combined cross-backbone frontier: the 4B v8 champion passes promotion 8/8
but misses the far-context sentence leaf and H1R2 task 14; the 9B passes
the far-context sentence but misses two promotion tasks its sibling
passes. No single candidate clears all 18 byte-locked tasks under the
24-example, one-tail-layer, guard-bounded regime.

## Pre-registered decision point

Per `QWEN35_4B_PRODUCTION_SCALE_V9_RESULT_AND_V10_FREEZE.md`, the choice
among (a) a larger-backbone screen (e.g. Qwen3.5-8B 4-bit, which fits the
serving envelope and plausibly clears both residual leaf types), (b) a
schema-fair re-contract of the long-gate sentence leaf (precedented, but
does not fix H1R2 task 14), or (c) stopping with the current findings,
belongs to the owner. No GovMachine SIMPLE run is authorized until the full
ladder passes.
