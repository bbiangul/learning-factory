# Qwen 3.5 rejected-adapter strength sweep freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before evaluating any scaled adapter.

## Purpose and authority

This is a closed-split diagnostic over the already rejected complete-pass
adapter and its already exposed 20-task evaluation surface. It cannot deploy an
adapter, authorize the GovMachine harness, consume a new promotion split, or
change any prior decision. No training and no edital analysis are performed.

The hypothesis is that the full adapter's useful structural tool transfer may
appear at a lower effective LoRA delta before its source-discipline regressions.
Three strengths are frozen in advance: `0.25`, `0.50`, and `0.75`. No other
strength will be evaluated in this sweep.

## Scaling method

For each LoRA pair, `lora_a` is preserved and `lora_b` is multiplied by the
frozen strength. Since the effective LoRA update is proportional to
`(x @ A) @ B`, this scales the model delta linearly. Scaling both factors would
incorrectly square the requested strength.

Source full-strength adapter SHA-256:
`ee37ea8e87f8da97f3b82801b793d899e96c94321d31c4882ba327ed3d07c6d6`.

Scaled artifacts:

- `0.25`: `9828e269bd4604396887cb5a8a80a5e666ad3a170a7b0f854bc17ccb29cf079a`;
- `0.50`: `68f3a06e8ecec7dc398749df84702a8d267f83b9fc93d2cac8b33e9269e90065`;
- `0.75`: `313e5721bef229843b3a7a1774ffe8c2d68a84cb68b5df89e9665eee808368de`.

The utility rejects missing A/B pairs, non-LoRA tensors, out-of-range strengths,
and existing output directories. Each artifact records its source and scaling
operation.

## Measurements and decision rule

Each strength is compared against the exact recorded pre-training baseline from
complete-pass job 1 using unchanged whole-system, weights-only, inner,
retention, aggregate, and catastrophic guards. Results are research diagnostics
only.

A strength is worth preregistering on a future independent split only if it:

1. retains the unseen engineering initial-tool improvement in both lanes;
2. removes the semantic regressions confirmed by the prior GLM adjudication;
3. preserves 12/12 ordinary retention and does not reduce inner checks below
   the baseline 29.

The second sealed edital remains unread, and the exact GovMachine harness is
forbidden regardless of this sweep's outcome.
