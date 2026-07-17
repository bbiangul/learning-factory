# Bonsai Ternary-27B GovMachine Development SIMPLE Freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before this candidate's first exact
GovMachine call.

## Question

Can the then-believed-independent and schema-fairly qualified Bonsai Ternary-27B
tool-policy adapter complete the unchanged production GovMachine SIMPLE harness
and materially beat the existing DeepSeek V4 Flash result on source fidelity?

This is a rerun of the already-open development edital only. PE17 remains
diagnostic and withdrawn from training. No PE17 text, answer, capture, or error
may enter Learning Factory Practice. H2, sealed S1, retired PE07, MEDIUM, and
DEEP remain prohibited at this stage.

## Frozen source, candidate, and comparator

- development PDF:
  `/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf`;
- PDF SHA-256:
  `15cb86ca489e6dacb8da2831ed9701bb9bbc05c5a9895a5f3cd4447048ca6bb9`;
- candidate model identifier: `learning-core-pack-1`;
- base model: `prism-ml/Ternary-Bonsai-27B-mlx-2bit`;
- champion adapter:
  `backbone_campaign_bonsai_ternary27b_tool_policy/adapters/pack1-adapter3`;
- adapter tensor SHA-256:
  `1de78eee7c09fbdabe709dfaeeec4450317dfcb76a4b7a6e7547f603c94d0ffe`;
- Repair B serving config:
  `configs/govmachine_challenge_bonsai_ternary27b_validity_guard_serving.yaml`;
- serving-config SHA-256:
  `f151e3180104d8ad474788b66102322644b6f556f148c4ef9bf37e0ba4d7a2b0`;
- DeepSeek comparator:
  `/Users/brunobiangulo/projects/govmachine/worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__deepseek_deepseek-v4-flash/01_simple_SIMPLE.json`.

The serving-only completion ceiling is 8,192 tokens. This does not modify
training or promotion evaluation and prevents the local 2,048-token ceiling
from deciding a comparison whose reference artifact is roughly 20 KB. Complete
JSON stopping remains generic. Repair B retains the 18-call hard recovery and
the learned stop after at least two prior tool calls.

## Qualification required before execution

No exact call may start until the visible Learning Factory UI completes its
66-challenge Repair B refresh. The already completed gates are:

- H1R2 8/8 exact before and after Repair B;
- tasks 29-44 16/16 exact;
- native tasks 9-20 exactly unchanged;
- consumed task 49 blocked by its generic six-key contract;
- consumed task 52 blocked by severe-repetition detection;
- second fresh-process H1R2 reproduction 8/8;
- active training byte-for-row identical to the predecessor and free of H1R2.

The UI gate subsequently completed at 67% with notes and 68% without notes over
all 66 challenges. After clean shutdown and WAL checkpoint, the qualified
Learning Factory database integrity check was `ok` and its SHA-256 was
`87b3321540c2aaa8b6e1b6868a4412d39552df9794d9ff535ee75b745a0880cc`.
The conditional SIMPLE execution is therefore authorized under this unchanged
freeze.

## Unchanged GovMachine harness

The integration test remains the production local-PDF → Docling → agentic
bundle → KB-augmented SIMPLE schema path. Only provider, base URL, API key, and
model identifier are swapped. The sole provenance patch adds an optional result
tag; its file SHA-256 is
`581c602e79ba340f5dced086229d946f197cac659f2e8186da60c82c2dd9485e`.
Local Docling reported healthy and warm before this freeze.

Frozen environment:

```text
LOCAL_PDF=/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf
SMOKE_LEVEL=simple
E2E_LLM_PROVIDER=custom
E2E_LLM_BASE_URL=http://127.0.0.1:8743
E2E_LLM_API_KEY=local
MODEL=learning-core-pack-1
E2E_RESULT_TAG=bonsai-ternary27b-repair-b
DOCLING_API_URL=http://127.0.0.1:8000
```

Gateway captures, with no authorization headers, will be written to:

`docs/runs/v354_govmachine_edital_challenge_20260712/captures/dev_exact_bonsai_ternary27b_repair_b`

The command from `govmachine/worker` is:

```text
go test -tags llm ./internal/knowledge/ -count=1 \
  -run TestIntegrationE2E_FullPipeline -v -timeout 60m
```

Expected result directory:

`worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__learning-core-pack-1__bonsai-ternary27b-repair-b`

## Outcome

The frozen run completed on 2026-07-15. SIMPLE failed after exactly 25m0s when
round 11 exceeded the schema context deadline. The first ten rounds all emitted
tool calls and no final JSON was produced. MEDIUM and DEEP therefore remain
closed. See `BONSAI_TERNARY27B_GOVMACHINE_DEV_SIMPLE_RESULT.md` for the complete
trace, isolation check, and next-gate requirements.

A post-run provenance audit additionally found PE17-derived example IDs 70-72
in the champion adapter's recorded training set. The assumption that the
candidate was independent of PE17 was therefore false: withdrawal had blocked
new training but could not erase inherited adapter weights. The attempted
comparison is retrospectively void as a leakage-free benchmark, independently
of its timeout failure. Any successor must start from untouched base weights.

## Frozen SIMPLE decision rule

Returning parseable JSON is necessary but insufficient. The candidate must
finish inside the unchanged 25-minute schema deadline, satisfy the production
schema, and materially improve over DeepSeek when checked against the PDF.
Manual review must cover at least:

- the global-price clause versus the two ungrouped item records;
- multiple permitted execution locations and remote work;
- ISG Provider Lens as a reference-report requirement, not a certification;
- the strict `> R$ 10.000.000,00` integrity-program boundary;
- empty-string schema sentinels for unavailable codes;
- literal versus normalized procurement-system URL;
- unsupported legal/risk inference;
- source-literal `fontes` fields and per-claim citation coverage;
- every decision-critical scalar and any candidate/DeepSeek disagreement.

Any missing result, invalid/truncated JSON, fabricated decisive value, new
high-impact factual error, or nonterminating tool loop is a SIMPLE failure and
keeps MEDIUM/DEEP closed. A source-audited material win authorizes preparation
of a separately frozen MEDIUM run, not automatic MEDIUM execution. No GLM call
is authorized by this freeze.
