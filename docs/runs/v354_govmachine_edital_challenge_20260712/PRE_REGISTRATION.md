# GovMachine edital challenge — preregistration

Date frozen: 2026-07-12 (America/Sao_Paulo)

## Question

Can a locally runnable `google/gemma-4-E4B-it` cognitive core, taught through
the Learning Factory product UI, outperform the fixed
`deepseek/deepseek-v4-flash` baseline on GovMachine's existing edital analysis
harness at the simple, medium, and deep levels?

This is a model-swap comparison. The GovMachine document bundle, knowledge
tools, prompts, keyword groups, output schemas, agent reflection, maximum
rounds, and JSON parser stay fixed. The only permitted inference differences
are provider endpoint, model identifier, and the Learning Factory pack's
promoted adapter.

## Frozen split

| role | source | SHA-256 | permitted use |
|---|---|---|---|
| teaching / development | `Edital TERRACAP - SEI 199809775 07.05.pdf` (40 pages) | `76c756c61c16b73d48781db12cf3ea075fd08a4d108a9e58bc80bded396e8c89` | manual audit, UI teaching, corrections, promotion probes |
| sealed held-out | `PE 07-2026 - Desenvolvimento de IA.pdf` (221 pages) | `43bf4b53703e6dfb2e633b8c8900d820a03923416cc6f0fe79cd9eb45d82b588` | baseline run, independent gold construction, one pre-training local-base run, one final learned-model run; never UI teaching or training |

The held-out document, its gold annotations, DeepSeek answers, and local-base
answers must not be inserted into Learning Factory, paraphrased as teaching
examples, or used to select individual training examples. If the final learned
model loses, the result is a failed hypothesis, not an invitation to train on
the test.

## Frozen harness

- GovMachine commit at freeze: `404f9e48752d4659f4e2f4b25adf30fb6b4b497d`
- Learning Factory commit at freeze: `ed0aad2cb870ab9c5c824719e03926c900c851ed`
- Test: `worker/internal/knowledge/integration_e2e_test.go`,
  `TestIntegrationE2E_FullPipeline`, build tag `llm`, `SMOKE_LEVEL=all`.
- Simple: `SIMPLE`.
- Medium: `Q_HAB`, `Q_TEC`, `Q_OPERATIONAL`.
- Deep: `Q_CONTRACT`, `Q_RISK`, `Q_VIABILITY_EXTRA`, `Q_CONTRADICTIONS`,
  `Q_OMISSIONS`.
- Baseline model: `deepseek/deepseek-v4-flash` through OpenRouter.
- Learned model: Learning Factory's OpenAI-compatible local endpoint, with the
  final promoted adapter selected by a generic pack-qualified model name.

Any compatibility changes must be generic transport/runtime plumbing. They may
not mention TERRACAP, PE 07/2026, edital fields, DeepSeek answers, expected
facts, or scoring rules.

## Annotation and scoring

Ground truth is the source PDF, checked in two ways: layout-preserving text
extraction for search and rendered-page inspection for every disputed or
high-impact claim. Each schema gets an atomic gold ledger of expected facts.

For each expected atomic fact:

- `2`: correct and materially complete;
- `1`: directionally correct but incomplete, imprecise, or weakly grounded;
- `0`: missing, contradicted by the source, or placed in the wrong semantic field.

Every model-added atomic assertion not in the ledger is classified as:

- supported extra (no penalty);
- unverifiable inference (`-1`);
- source-contradicted or fabricated claim (`-2`);
- high-impact fabricated legal, financial, deadline, eligibility, or technical
  claim (`-4`).

Per schema:

`score = max(0, earned fact points + extra penalties) / maximum gold fact points`

Additional recorded metrics:

- JSON/schema validity and `was_able_to_answer` honesty;
- expected-fact recall;
- assertion precision;
- unsupported-claim count and high-impact unsupported-claim count;
- valid source locator/quotation rate where locators or quotes are supplied;
- wall time, rounds, tool calls, tokens, and cost when available.

Level score is the unweighted mean of its schema scores. Overall score is the
unweighted mean of the three level scores, preventing the five deep schemas
from dominating the result.

## Win condition

The learned model beats DeepSeek only if all conditions hold on the sealed
held-out edital:

1. parseable, schema-conformant output for all nine schemas;
2. learned-model score is strictly higher at **each** of simple, medium, and
   deep levels;
3. overall score improves by at least `0.05` absolute;
4. no increase in high-impact unsupported claims;
5. learned model is also better than its own clean base overall, establishing
   a learning contribution rather than only a strong starting model.

Ties, mixed level results, missing schemas, or a win limited to the TERRACAP
teaching document do not satisfy the claim.

## Leakage controls

- Training artifacts are hashed and scanned for held-out filename, edital
  number, distinctive entities, and gold-answer phrases.
- UI screenshots/event logs establish that all teaching actions used the
  shipped product surface.
- The model-serving compatibility endpoint binds only a promoted pack adapter;
  it does not retrieve held-out annotations or inject expected answers.
- The final report includes failures and qualitative regressions, not only
  aggregate scores.

## Safety amendment — 2026-07-12, before training

The local runtime/checkpoint is changed from full-bfloat16 Transformers
`google/gemma-4-E4B-it` to QLoRA-capable MLX
`mlx-community/gemma-4-e4b-it-4bit`. This amendment was made after three aborted
untrained transport/runtime probes and before any successful local held-out
output, UI correction, adapter training, or model selection.

Reason: full-bfloat16 Gemma 4 generation on the 48 GB M3 Max caused severe
unified-memory exhaustion. The macOS panic report
`panic-full-2026-07-12-190200.0002.panic` records a 90-second watchdog timeout,
100% compressed-memory segment use and 52 swapfiles. A subsequent isolated
SIMPLE probe, with Docker already stopped and output capped at 2,048 tokens,
reached 16.3/17.4 GB swap in 86 seconds and was aborted before another panic.

The quantized Gemma checkpoint was selected before inspecting any local-model
held-out answer. Apple's official `mlx-lm` supports QLoRA training against
quantized models, completion-only prompt masking and inference with the learned
adapter. The Learning Factory therefore still changes real model weights; this
is not an inference-only GGUF substitution. All other frozen elements remain
unchanged: DeepSeek baseline,
development/held-out split, GovMachine prompts/tools/schemas/rounds, scoring,
leakage rules and win conditions. This amendment weakens no success criterion;
the learned adapter must still beat DeepSeek at all three levels and its own
clean quantized Gemma base overall.
