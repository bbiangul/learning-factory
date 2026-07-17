# Qwen 3.5 9B v14 GovMachine Development SIMPLE Freeze (owner-authorized diagnostic)

Frozen: 2026-07-17 (America/Sao_Paulo), before this candidate's first exact
GovMachine call. Owner directive: run the diagnostic with the 9B champion
after quirk-closing attempts concluded.

## Authorization and candidate qualification state

The nine-item ladder is not fully passed. The v14 champion holds:

- promotion 6/8 exact both lanes (0.8661; the two misses are the
  prior-locked synthetic-gate artifacts documented in
  `QWEN35_9B_V18_FREEZE.md` — an unseen bare index verb and a free-text
  template absorption — neither of which has a production analogue in the
  GovMachine harness);
- **long gate 2/2 byte-exact** (13,760 and 33,155 tokens — the first
  candidate in the entire challenge to pass it, sentence leaves included);
- H1R2 6/8 fresh (`v14diag_h1r2_fresh.json`: task 14 label mapping, task
  15 policy leak);
- retention 12/12, clean lineage, training under the guard, byte-exact
  UI/API-equivalent imports.

The owner explicitly chose to spend a SIMPLE diagnostic on this candidate;
this freeze records the override. MEDIUM and DEEP remain closed unless
SIMPLE materially beats the comparator under manual source review.

## Frozen source, candidate, and comparator

- development PDF: `/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf`,
  SHA-256
  `15cb86ca489e6dacb8da2831ed9701bb9bbc05c5a9895a5f3cd4447048ca6bb9`;
- candidate model identifier: `learning-core-pack-1`;
- base model: `mlx-community/Qwen3.5-9B-MLX-4bit`, revision
  `938d8919941c6e7efd3c7150eff7fe9d12afa631`;
- champion adapter:
  `backbone_campaign_qwen35_9b_v14_biased/adapters/pack1-adapter1`,
  tensor SHA-256
  `65424bfec06b09782e6e66ecd99b43f3c6c54200fbded0066032ee8065f99ddd`;
- serving config: `configs/govmachine_challenge_qwen35_9b_v14_serving.yaml`,
  SHA-256
  `8edcf5b2ee385e68ff51aa1516726faf395767b8f0a8513cbf5c90719026055b`.

Serving deltas from the campaign config, both generic and pre-registered:

1. completion ceiling 8,192 tokens (same delta as every prior SIMPLE
   freeze);
2. hard-recovery threshold lowered 18 → 14 evidence calls. Justification:
   measured 9B/4B latency ratios (1.17× at 13.7k, 1.47× at 33k tokens)
   project the 4B's 20-round trajectory at ~26.4 minutes on the 9B —
   past the unchanged 25-minute deadline; capping evidence at 14 rounds
   projects ~20-21 minutes. The 4B's fidelity errors did not stem from
   insufficient evidence rounds. The threshold is a serving-side resource
   policy (Repair B precedent) and is disclosed here before the run.

- DeepSeek comparator:
  `worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__deepseek_deepseek-v4-flash/01_simple_SIMPLE.json`;
- secondary reference: the 4B v8 diagnostic result
  (`…__qwen35-4b-v8-owner-diagnostic/01_simple_SIMPLE.json`).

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
E2E_RESULT_TAG=qwen35-9b-v14-owner-diagnostic
DOCLING_API_URL=http://127.0.0.1:8000
```

```text
go test -tags llm ./internal/knowledge/ -count=1 \
  -run TestIntegrationE2E_FullPipeline -v -timeout 60m
```

## Frozen SIMPLE decision rule

Unchanged: parseable, schema-valid, inside the 25-minute deadline, and
materially better than DeepSeek V4 Flash under manual field-by-field
source review. One run; no retry; evaluation-only.
