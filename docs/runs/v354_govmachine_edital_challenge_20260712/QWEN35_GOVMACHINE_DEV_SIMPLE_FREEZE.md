# Qwen 3.5 GovMachine development SIMPLE freeze

Frozen: 2026-07-14 (America/Sao_Paulo), before the candidate's first exact
GovMachine run on this development edital.

## Question

Can the independently promoted Learning Factory champion produce a materially
more source-faithful SIMPLE analysis than the existing DeepSeek V4 Flash
baseline when the production GovMachine harness is unchanged and only the LLM
provider, base URL, and model identifier are swapped?

This is a development-domain challenge, not a sealed final claim. The result
may guide later UI teaching. It cannot by itself establish general edital
mastery or authorize access to the second sealed edital.

## Frozen inputs and candidate

- allowed development PDF:
  `/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf`;
- PDF SHA-256:
  `15cb86ca489e6dacb8da2831ed9701bb9bbc05c5a9895a5f3cd4447048ca6bb9`;
- candidate model identifier exposed to GovMachine:
  `learning-core-pack-1`;
- base model: `mlx-community/Qwen3.5-4B-MLX-4bit`;
- champion adapter SHA-256:
  `ee37ea8e87f8da97f3b82801b793d899e96c94321d31c4882ba327ed3d07c6d6`;
- checkpointed Learning Factory DB SHA-256:
  `0d061d7e008d80104b1161f5eaddb1221bbb95f065fe92a21a3e8a99c358b634`;
- serving configuration:
  `configs/govmachine_challenge_qwen35_tool_policy_serving.yaml`;
- serving configuration SHA-256:
  `5ebf2edd9f86eaccd9acec6343cd40a3b3377e98ad1fa1f9708282a42f433e3d`.

The serving-only generation ceiling is 8,192 tokens. Training and the frozen
independent promotion evaluation remain at their original limits. The higher
serving ceiling prevents a known 2,048-token local clamp from deciding this
comparison by truncation; GovMachine asks for up to 16,384 tokens and the
DeepSeek reference files reach roughly 20 KB. Generic complete-JSON stopping
remains active, so generation should end after one complete top-level JSON
value rather than consuming the ceiling unnecessarily.

## Baseline and known defects

The untouched baseline output is:

`/Users/brunobiangulo/projects/govmachine/worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__deepseek_deepseek-v4-flash/01_simple_SIMPLE.json`

Its source audit was completed before this candidate run and is recorded in
`DEEPSEEK_DEV_SIMPLE_SOURCE_AUDIT.md`. Material baseline defects include:

- calling the two item records independent and per-item adjudicated despite the
  source's global-price criterion;
- setting single-location delivery to true despite multiple permitted work
  locations and remote work;
- characterizing an ISG Provider Lens reference-report requirement as a
  certification;
- changing the strict `> R$ 10,000,000` integrity-program boundary to `>=`;
- using `"Não encontrado"` where the requested absent-code sentinel is `""`;
- unsupported legal/risk inference, source-text normalization without marking
  it, nonliteral `fontes` text, and broad per-claim citation omissions.

DeepSeek is a comparator, not gold. Candidate claims will be checked against
the PDF and the schema rather than accepted because they differ from DeepSeek.

## Exact harness and provenance-only patch

GovMachine runs its existing local-PDF to Docling to agentic-bundle to
tool-using analysis path. No prompt, schema, tool definition, retrieval path,
or source is changed. The only code patch adds optional `E2E_RESULT_TAG` text to
the output directory name so a new run cannot overwrite old evidence. The
patched test file SHA-256 is
`581c602e79ba340f5dced086229d946f197cac659f2e8186da60c82c2dd9485e`,
and its tagged build/compile check passed before this freeze.

Local Docling at `http://127.0.0.1:8000` is healthy and will be used. Exact
request/response envelopes will be captured generically by the local OpenAI
gateway under:

`docs/runs/v354_govmachine_edital_challenge_20260712/captures/dev_exact_qwen35_tool_policy_independent`

That directory did not exist at freeze time.

The frozen execution environment is:

```text
LOCAL_PDF=/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf
SMOKE_LEVEL=simple
E2E_LLM_PROVIDER=custom
E2E_LLM_BASE_URL=http://127.0.0.1:8743
E2E_LLM_API_KEY=local
MODEL=learning-core-pack-1
E2E_RESULT_TAG=qwen35-tool-policy-independent
DOCLING_API_URL=http://127.0.0.1:8000
```

The command is:

```text
go test -tags llm ./internal/knowledge/ -count=1 \
  -run TestIntegrationE2E_FullPipeline -v -timeout 60m
```

Expected candidate output directory:

`/Users/brunobiangulo/projects/govmachine/worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__learning-core-pack-1__qwen35-tool-policy-independent`

## Frozen SIMPLE decision rule

SIMPLE is not a pass merely because it returns parseable JSON. The candidate
must satisfy the production schema and materially improve source fidelity over
the DeepSeek baseline. The manual audit will check at least every defect above,
all decision-critical scalar values, strict/inclusive boundaries, literalness
of quoted source fields, unsupported inference, contradictions among fields,
and citation coverage. Any new high-impact factual error, invalid/truncated
structured output, fabricated decisive value, or failure of the agentic tool
loop is a stop condition.

MEDIUM and DEEP remain prohibited until the SIMPLE output is source-audited.
If SIMPLE fails, its captures may be used as development evidence, but teaching
must occur through the visible Learning Factory UI and use general
source-grounding/tool-policy lessons rather than edital-specific answers. Any
new promotion requires fresh, model-unexposed checks before this exact harness
is rerun. If SIMPLE passes materially, MEDIUM receives its own pre-run gate and
audit; DEEP follows only after MEDIUM passes.

No GLM call, retired PE07 run, second-sealed-edital access, or post-hoc change
to this decision rule is authorized by this freeze.
