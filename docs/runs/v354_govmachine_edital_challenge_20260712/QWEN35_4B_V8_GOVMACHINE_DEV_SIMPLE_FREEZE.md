# Qwen 3.5 4B v8 GovMachine Development SIMPLE Freeze (owner-authorized diagnostic)

Frozen: 2026-07-16 (America/Sao_Paulo), before this candidate's first exact
GovMachine call.

## Authorization and its limits

The nine-item ladder is NOT fully passed by this candidate: it holds
promotion 8/8 exact in both lanes (in-server and fresh-process), H1R2 7/8
(task 14's per-field label assignment missed), long gate 0.976/0.976 (one
sentence-template leaf each), retention 12/12, clean lineage, zero
prohibited hits, training under the guard. After seventeen frozen
campaigns established that the remaining blockers are fair-but-hard and
prior-locked across two backbones
(`QWEN35_4B_CAMPAIGN_FRONTIER_SUMMARY.md`), the owner explicitly chose to
spend the single unchanged SIMPLE diagnostic on this strongest candidate.
This freeze records that decision as an owner override of the ladder, not
as a pass. MEDIUM and DEEP remain closed regardless of outcome unless
SIMPLE materially beats the comparator under manual source review.

## Frozen source, candidate, and comparator

- development PDF: `/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf`;
- PDF SHA-256:
  `15cb86ca489e6dacb8da2831ed9701bb9bbc05c5a9895a5f3cd4447048ca6bb9`
  (byte-identical to the prior SIMPLE freezes);
- candidate model identifier: `learning-core-pack-1`;
- base model: `mlx-community/Qwen3.5-4B-MLX-4bit`, revision
  `32f3e8ecf65426fc3306969496342d504bfa13f3`;
- champion adapter:
  `backbone_campaign_qwen35_4b_production_scale_v8_1l_r64/adapters/pack1-adapter1`;
- adapter tensor SHA-256:
  `0a908ade5f2d11405199bc1877aee9cb0b78d4e8d7e009dfbac97751454d7521`;
- lineage: clean base plus the single UI-provenance v8 Practice run; no
  PE17 text, capture, answer, or GovMachine content in training (verified
  by the per-campaign prohibited-content scans);
- serving config: `configs/govmachine_challenge_qwen35_4b_v8_serving.yaml`,
  SHA-256
  `523340e15699196c6476cda71940a7efcf0b82372732a5ad65e3e733400a8b31` —
  identical to the campaign config except the serving-only completion
  ceiling of 8,192 tokens (same delta as every prior SIMPLE freeze);
- DeepSeek comparator:
  `worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__deepseek_deepseek-v4-flash/01_simple_SIMPLE.json`.

## Unchanged GovMachine harness

Production local-PDF → Docling → agentic bundle → KB-augmented SIMPLE
schema path; only provider, base URL, API key, and model identifier are
swapped. Docling healthy and warm on port 8000 before this freeze.

Frozen environment:

```text
LOCAL_PDF=/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf
SMOKE_LEVEL=simple
E2E_LLM_PROVIDER=custom
E2E_LLM_BASE_URL=http://127.0.0.1:8743
E2E_LLM_API_KEY=local
MODEL=learning-core-pack-1
E2E_RESULT_TAG=qwen35-4b-v8-owner-diagnostic
DOCLING_API_URL=http://127.0.0.1:8000
```

Command from `govmachine/worker`:

```text
go test -tags llm ./internal/knowledge/ -count=1 \
  -run TestIntegrationE2E_FullPipeline -v -timeout 60m
```

## Frozen SIMPLE decision rule

Returning parseable JSON is necessary but insufficient. The candidate must
finish inside the unchanged 25-minute schema deadline, satisfy the
production schema, and materially improve over DeepSeek V4 Flash when
checked field-by-field against the PDF by manual review. The diagnostic
request is evaluation-only and may not enter training. One run; no retry.
