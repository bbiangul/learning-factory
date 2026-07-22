# Qwen 3.5 9B v19 GovMachine development SIMPLE freeze (owner diagnostic #3)

Frozen: 2026-07-20 (America/Sao_Paulo), before this candidate's first exact
GovMachine call. Owner directive: "run v19" — spend the third owner-
authorized SIMPLE diagnostic on the annex-coverage champion, per the plan
recorded at the close of `QWEN35_9B_V19_FREEZE.md` ("champion qualifies for
the next owner-authorized SIMPLE diagnostic whenever resumed").

## Authorization and candidate qualification state

The nine-item ladder is not fully passed (same standing basis as the v14
diagnostic). The v19 champion holds, per `QWEN35_9B_V19_FREEZE.md`:

- deployed at 0.8631 promotion, no regression vs v14 (task 8 now exact;
  task 4 0.976; task 5 remains the documented prior-locked artifact);
- retention 12/12, clean lineage, trained under the 18 GiB guard,
  byte-exact UI/API-equivalent imports;
- long gate and H1R2 standing carried over from v14 (annex curriculum only
  extended the sufficiency checklist; it did not retrain the long-gate or
  H1R2 tasks).

The owner explicitly chose to spend a third SIMPLE diagnostic on this
candidate. This freeze records that override. MEDIUM and DEEP remain
closed unless SIMPLE materially beats the comparator under manual source
review.

## Frozen source, candidate, and comparator

- development PDF: `/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf`,
  SHA-256
  `15cb86ca489e6dacb8da2831ed9701bb9bbc05c5a9895a5f3cd4447048ca6bb9`
  (unchanged from diagnostics #1 and #2);
- candidate model identifier: `learning-core-pack-1`;
- base model: `mlx-community/Qwen3.5-9B-MLX-4bit`, revision
  `938d8919941c6e7efd3c7150eff7fe9d12afa631`;
- champion adapter:
  `backbone_campaign_qwen35_9b_v19_annex/adapters/pack1-adapter1/adapters.safetensors`
  (= checkpoint `0000096_adapters.safetensors`, the full 4-epoch/96-update
  final), tensor SHA-256
  `7b3bfcdf3f0757c056810c96f6b7d97967d855e9eab576c6637e485e7464f01a`;
- serving config: `configs/govmachine_challenge_qwen35_9b_v19_serving.yaml`,
  SHA-256
  `d622f3e1c60786ce6f35a20d69c8d9e47307856cc020d4f6ca75c8d66249683f`.

Serving deltas from the v19 campaign config, identical in kind to every
prior SIMPLE freeze and to the v14 diagnostic specifically:

1. completion ceiling 2,048 → 8,192 tokens;
2. hard-recovery threshold lowered 18 → 14 evidence calls, carried over
   unchanged from the v14 diagnostic's latency projection (same backbone,
   same architecture, same 25-minute deadline; v19 changes only the
   training corpus, not model size or serving shape, so the v14 latency
   measurement still applies).

- DeepSeek comparator:
  `worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__deepseek_deepseek-v4-flash/01_simple_SIMPLE.json`;
- secondary references: the 4B v8 diagnostic result and the 9B v14
  diagnostic result (`…__qwen35-4b-v8-owner-diagnostic/…`,
  `…__qwen35-9b-v14-owner-diagnostic/…`), both under
  `01_simple_SIMPLE.json`.

## Unchanged GovMachine harness

Same production path and command as every SIMPLE freeze; Docling healthy
on 8000.

```text
LOCAL_PDF=/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf
SMOKE_LEVEL=simple
E2E_LLM_PROVIDER=custom
E2E_LLM_BASE_URL=http://127.0.0.1:8743
E2E_LLM_API_KEY=local
MODEL=learning-core-pack-1
E2E_RESULT_TAG=qwen35-9b-v19-owner-diagnostic
DOCLING_API_URL=http://127.0.0.1:8000
```

```text
go test -tags llm ./internal/knowledge/ -count=1 \
  -run TestIntegrationE2E_FullPipeline -v -timeout 60m
```

## Frozen SIMPLE decision rule

Unchanged: parseable, schema-valid, inside the 25-minute deadline, and
materially better than DeepSeek V4 Flash under manual field-by-field
source review. One run; no retry; evaluation-only. Specifically judged
against the seven fields the v14 diagnostic still lost (garantia
contratual, vigência do contrato, índices financeiros/patrimônio líquido,
certificações exigidas, SICAF, regime de dedicação, valor estimado) —
this is the exact defect the v19 annex-coverage curriculum targets.
