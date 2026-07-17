# GDPval Clean v4 and Combined Gate Result

Date: 2026-06-27
Model: `google/gemma-4-E4B-it`
Judge: `unsloth/gemma-3-12b-it`

## Question

Do fresh held-out GDPval batches still show that the base model is weaker than
the post-learning factory system, without relying on the original two proof
cases or the diagnostic/dev batches?

## Clean v4 Run

- Manifest: `docs/runs/gdpval_batch_manifest_20260627_clean_v4.json`
- Run directory: `docs/runs/gdpval_batch_gemma4_clean_v4_policy_off`
- Cases: 10 held-out tasks from 10 unused occupations
- Training: 1 sibling text-only GDPval task per occupation
- Full adapter policy: `off`; adapters were trained and measured, but not used
  in the full lane because previous diagnostics showed unreliable adapter-only
  behavior.

| Lane | Structural mean | 12B judge mean | Judge delta vs base | Judge wins |
|---|---:|---:|---:|---:|
| `base` | 0.114 | 0.412 | - | - |
| `adapter_only` | 0.112 | 0.403 | -0.009 | 3/10 |
| `full` | 0.774 | 0.539 | +0.127 | 4/10 |

Gate read for `full`:

- Mean judge delta: `+0.127`
- Median judge delta: `+0.043`
- Wins/losses: `4/1`
- Loss fraction: `0.100`
- Content gate: passed
- Artifact gate: failed, with `2/10` validation failures
- Promotion gate: failed

The two v4 artifact failures were both `meta_or_refusal_language` failures. A
post-hoc check using the current cleaner validates both outputs, but that does
not retroactively change the official v4 run result.

## Combined Clean v3 + v4

Reports:

- `docs/runs/gdpval_clean_v3_v4_combined_gate_full.md`
- `docs/runs/gdpval_clean_v3_v4_combined_gate_adapter_only.md`

| Lane | Cases | Base mean | Lane mean | Mean delta | Median delta | Wins | Losses | Ties | Content gate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `full` | 24 | 0.401 | 0.538 | +0.137 | +0.115 | 15 | 4 | 5 | passed |
| `adapter_only` | 24 | 0.401 | 0.447 | +0.046 | +0.000 | 7 | 5 | 12 | failed |

Combined full-lane artifact validation:

- Artifact failures: `8/24`
- Artifact failure fraction: `0.333`
- Artifact gate: failed
- Promotion gate: failed
- Current-code replay: `8/8` old artifact failures now validate; see
  `docs/runs/gdpval_v3_v4_artifact_hygiene_replay_20260627.md`.
- Artifact smoke: a labeled repair-validation run passed `16/16` artifact checks
  across remaining GDPval text-only prompts; see
  `docs/runs/gdpval_artifact_smoke_result_20260627.md`.
- Tail content check: fresh base outputs vs repaired full outputs on those 16
  prompts produced `base=0.400`, `full=0.475`, mean delta `+0.076`, median
  delta `+0.072`, wins/losses/ties `9/3/4`, and artifact failures `0/16`.

## Dual-Order Pairwise Check

Report:

- `docs/runs/gdpval_clean_v3_v4_pairwise_full_vs_base.summary.md`

| Batch | Cases | Factory wins | Base wins | Ties | Factory win frac | Agreement |
|---|---:|---:|---:|---:|---:|---:|
| Clean v3 | 14 | 10 | 0 | 4 | 0.714 | 0.714 |
| Clean v4 | 10 | 7 | 0 | 3 | 0.700 | 0.700 |
| Combined | 24 | 17 | 0 | 7 | 0.708 | 0.708 |

The pairwise judge used both prompt orders. Any disagreement between orders was
demoted to a tie, so the 17 wins are position-consistent factory wins and the 7
ties are conservative non-wins.

## Interpretation

The clean v3 result was not a one-off. Clean v4 replicated the same directional
system-level content improvement on fresh held-out cases, and the combined
24-case content gate passes mean, median, and loss-fraction thresholds. The
dual-order pairwise check points the same way: no comparison produced a
position-consistent base win.

The proof is still not a production promotion. The artifact gate fails because
some outputs still contain wrapper/refusal/source issues, and the adapter-only
gate fails because weights-only learning has not produced a positive median
held-out delta.

## Current Next Steps

1. Treat `full_adapter_policy=off` as the default until adapter-only passes a
   real weights gate.
2. Keep the artifact cleaner patch and regression tests; validate it on a fresh
   batch or a new domain pack rather than editing old records.
3. Add unrelated control tasks before any production promotion claim.
4. Add a second judging view: blind pairwise local judging or official/OpenAI
   GDPval-compatible grading if available.
5. Start the domain-pack proof lane so the factory can move from public GDPval
   stress testing into a controlled, owned benchmark with train/dev/held-out
   splits and deterministic verifiers.
