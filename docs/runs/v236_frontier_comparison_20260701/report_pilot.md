# Frontier Comparison — Cost-Limited Pilot (pre-registered v236)

Date: 2026-07-01
Status: `cost_limited_pilot` — stopped after 6 of 24 pinned cases on the
user's cost cap. Protocol otherwise exactly as pre-registered in
`v236_frontier_comparison_prereg_20260701.json` (frozen before any frontier
output existed). No case was excluded after seeing results; the 6 cases are
simply the first 6 in the pinned order (4 architect, 2 analytics SQL).

Lanes: L1 = `anthropic/claude-opus-4.8` prompt-only; L2 = same model + the
full pack sources in context; L3 = factory-selected `google/gemma-4-E4B-it`
output (pinned records, no regeneration). Judge: `google/gemini-2.5-pro`
(pre-registered fallback; `google/gemini-3-pro` unavailable on OpenRouter),
dual-order, position-consistent wins only.

## Deterministic validators (same checks as the official matrix)

| case | L1 full | L2 full | L3 full | L1 content-only | L2 content-only | L3 content-only |
|---|---|---|---|---|---|---|
| arch_holdout_001_rowhouse_annex | 0.18 | 0.78 | 1.00 | 0.188 | 0.806 | 1.0 |
| arch_holdout_002_micro_clinic | 0.44 | 0.85 | 1.00 | 0.469 | 0.903 | 1.0 |
| arch_holdout_003_warehouse_coworking | 0.67 | 0.72 | 1.00 | 0.696 | 0.750 | 1.0 |
| arch_holdout_004_youth_library | 0.33 | 0.91 | 1.00 | 0.344 | 0.938 | 1.0 |
| analytics_holdout_001_activation_channel | 0.27 | 0.96 | 1.00 | 0.286 | 1.000 | 1.0 |
| analytics_holdout_002_revenue_plan_channel | 0.41 | 0.90 | 1.00 | 0.433 | 0.966 | 1.0 |

- L3 beats L1 on 6/6 cases by a wide margin (H1 supported on validators).
- L3 beats or ties L2 on 6/6 content-only readings (5 wins, 1 tie at 1.0),
  despite L2 being a frontier model reading the exact same sources.

## Pairwise judge preference (subjective quality)

| comparison | L3 wins | frontier wins | tie |
|---|---|---|---|
| L3 vs L1 (prompt-only) | 0 | 0 | 6 |
| L3 vs L2 (+sources) | 0 | 6 | 0 |

The judge consistently prefers Opus-with-sources prose over the factory
output, and cannot consistently order L3 vs source-less Opus (all 6 are
dual-order disagreements).

## Honest reading

Two different questions get two different answers:

1. "Does the learned local system do the *domain work* correctly?" — Yes, and
   better than a frontier model even when the frontier model is handed the
   same sources: exact required facts, structures, executable SQL, policy
   citations, and forbidden-term discipline that the validators check.
2. "Whose text would a general-purpose judge rather read?" — The frontier
   model's. Opus writes richer prose; the factory output is optimized for the
   verifiable contract.

This is the routing thesis measured against the frontier: verifiable domain
correctness is where the factory's learning layers pay; general fluency is
not the fight to pick with a 300x-larger model. The pending blind human/domain
review (external gate) is the right arbiter for whether domain professionals
weigh contract-correctness over prose polish.

Caveats: n=6, 2 of 6 domains, single judge family, pilot stop. The remaining
18 pinned cases can be run at any time with the same command; per-case caching
means nothing is recomputed.

Artifacts: `cases.jsonl` (full texts + verdicts), `report_pilot.json`.
