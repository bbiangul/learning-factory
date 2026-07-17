# Pre-registration: deterministic compounding re-run (v250)

Date: 2026-07-02. Written BEFORE the run starts. This re-run answers two
self-critiques of v235/v238/v242: (a) all prior compounding curves were
measured under silently-sampled generation (finding F8; fixed — decoding is
now greedy at temperature 0), and (b) the reported "compounding" lane was
chosen after seeing results (skill_only in v235, learning_selected in v242 —
outcome switching).

## Protocol (identical to v235)

- `scripts/domain_learning_compounding_cycles.py --cycles 3` (gentle config:
  epochs 1, rank 4), pack `analytics_sql_v1`, model `google/gemma-4-E4B-it`,
  13-item playground, frozen 4-case held-out, out-dir
  `docs/runs/v250_compounding_deterministic_20260702`.

## Pre-registered outcomes

- PRIMARY: `skill_only` lane mean over the frozen held-out set. The
  compounding claim is SUPPORTED only if cycle3 > cycle2 > cycle1 (strictly
  monotone) AND (cycle3 - cycle1) >= +0.03.
- SECONDARY (reported either way, no headline): `learning_selected` trend and
  `adapter_only` trend.
- If the primary fails, the paper's compounding language is downgraded to
  "directional, not confirmed under deterministic decoding" — no substitute
  metric may be promoted.

## Notes

- Generation is now deterministic (greedy); remaining nondeterminism is
  limited to MPS numerics.
- No fixes, prompts, lessons, or code may be changed between cycles or after
  seeing intermediate results; the run is one command.

## ADJUDICATION (2026-07-02, run complete)

- PRIMARY: NOT SUPPORTED. skill_only = 0.542 -> 0.602 -> 0.602: net +0.060
  (threshold met) but not strictly monotone.
- Mechanism, visible only under deterministic decoding: cycles 2 and 3 are
  bitwise-identical runs — practice passed 0/13 every cycle, so no examples
  were harvested and no new lesson categories appeared after cycle 1; with
  identical assets and greedy decoding, the system is at a FIXED POINT by
  cycle 2. The earlier stochastic "curves" were sampling noise around a
  one-step effect.
- The honest claim: lesson injection from failed practice produces ONE
  deterministic improvement step in the skill lane (+0.060); continuing
  compounding requires new verified experience the current playground does
  not yield for this weak model. Secondary lanes: learning_selected DECLINED
  with lessons (0.828 -> 0.784) — lesson text can interfere with the
  strongest prompt lane; adapter_only flat (0.402).
- Per the pre-registration, the paper's compounding language is downgraded
  to "one-step lesson effect confirmed; compounding not confirmed", and no
  substitute metric is promoted.
