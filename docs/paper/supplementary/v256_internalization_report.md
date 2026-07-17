# v256: Weights Internalization Honestly Achieved — Ladder 1.0 (bare lane)

Date: 2026-07-03. Goal: honest weights internalization + 1.0 on the v255
mathematician generalization ladder.

## Result

| variant | training data prep | bare-lane ladder (L0/L1/L2/L3/L4, mean) |
|---|---|---|
| v1 | raw text, 300 worked examples, r16 | 0/0/0/0.33/0 = 0.067 |
| v2 | +QUESTION prefix, +MLP targets | all 0 |
| v3 | CHAT-TEMPLATED training text | 1.0/0.75/0.667/1.0/0.33 = 0.733 |
| v4 | +inversion METHOD examples, n=400 | **1.0/1.0/1.0/1.0/1.0 = 1.000** |

Every v3/v4 number identical on one-shot VIRGIN seeds (20260705, 20260706)
never used in development: zero dev-confirm gap. Bare lane = retrieval OFF,
notes absent, adapter ON: the WEIGHTS alone evaluate the invented operations
at never-generated points, compose them, transfer representations, solve
inversions, and answer the L4 property questions (commutativity, identity)
that were DELIBERATELY EXCLUDED from training — abstraction remained
un-taught and was answered anyway.

## Honesty boundary
- Training corpus (seed 424242) provably disjoint from eval seeds; property
  answers never trained; base model scored 0.0 (and frontier prompt-only
  scored 0.0 — no pretraining leak).
- The curriculum is self-generated and tool-verified (the system's own
  verified worked solutions), but its FORMS were designer-authored; the
  adapter is domain-specific and NOT globally promoted (gate philosophy
  unchanged).
- n per rung is 2-4 items; the saturated 1.0 across two virgin seeds is the
  strength, not effect-size precision.

## The decisive finding (F11, product-grade)
Adapters must be trained on CHAT-TEMPLATED sequences. The gateway wraps every
inference prompt in the tokenizer chat template; PeftTrainer trained on raw
concatenated text, so learned behavior never activated at inference. This one
data-preparation fix took internalization from 0.067 to 0.733 (then data
coverage to 1.0) — and retroactively explains every failed adapter and every
gate rejection in this campaign. The lever was never LoRA capacity; it was
format alignment.

Artifacts: results_v1/v2/v3.json, results.json (v4), corpus.jsonl,
adapter_v*/, console log. Script: scripts/internalize_math_weights.py.

## v258 completes the factorial: format x data volume

Post-F11 compounding rerun (identical protocol to pre-registered v250; F11
the only variable): adapter_only 0.404/0.404/0.404 — format alignment alone,
at the pack's 4 examples, produces NO internalization (v250 pre-F11: 0.402
flat). The one-step skill-lesson effect replicates (+0.053 vs v250's +0.060)
and the deterministic fixed point recurs (cycles 2 == 3).

The full factorial across runs:

| training format | examples | bare/adapter-only outcome |
|---|---|---|
| raw text (pre-F11) | 4 | ~0.40 = base (v250/v258-equivalent, all sessions) |
| raw text | 300 | 0.067 (v256-v1) |
| chat-templated | 4 | 0.404 = base (v258) |
| chat-templated | 300 | 0.733 (v256-v3) |
| chat-templated + coverage | 400 | 1.000, virgin-confirmed (v256-v4) |

Conclusion: weights internalization = format alignment AND sufficient
verified data; neither alone moves the weights. The factory's playground must
therefore yield verified examples at ~10^2 scale for the weights lane to
engage — exactly what the tool-verified self-generated curriculum provides.
