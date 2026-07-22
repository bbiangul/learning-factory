# Qwen 3.5 9B v19 GovMachine development SIMPLE result (owner diagnostic #3)

Run completed: 2026-07-20 (America/Sao_Paulo).

## Verdict

**Completed in 12m47s — the fastest run of the challenge — but with a
severe new schema-conformance regression that DeepSeek V4 Flash does not
share.** The annex-coverage curriculum's specific lesson (read the
contract annex before declaring sufficiency) did **not** fire: evidence
gathering was capped by the recovery threshold before it ever reached the
annex/minuta region. MEDIUM and DEEP remain closed.

Run shape (vs the 14 v14 diagnostic's 6 rounds / 309k tokens / 15m26s):

- **6 rounds, 308,222 tokens**: one index call, then a batched round of 6
  keyword `search` calls, then two rounds of sequential `read_lines`
  sweeps (round 3: lines 1–450 in five ~100-line chunks; round 4: lines
  450–950 in five 100-line chunks) — 17 tool calls total, exceeding the
  14-call recovery threshold;
- the recovery mechanism fired: round 5 is a forced `reflection` (no tool
  calls, `finish_reason=stop`) producing a 1,340-token answer; round 6
  repeats it byte-for-byte (the config's post-hoc validation pass);
- schema-valid JSON, inside the 25-minute deadline with over 12 minutes
  to spare — the fastest completion of any candidate in the challenge.

## New finding: the output is not schema-conformant

The real GovMachine SIMPLE schema (`goreason/agentic/edital_extraction.go`,
`EditalSimpleSchema.OutputSchema`) defines ~46 flat top-level fields, plus
one `fontes` object whose contract is narrow and explicit: "for EACH of
these 5 decision fields — `vigencia_contrato`, `garantia_contratual`,
`valor_estimado`, `estrutura_disputa`, `habilitacao_tecnica_resumo` —
copy the literal, exact excerpt from the document that supports it."

The v14 diagnostic honored this exactly: 46/46 top-level keys present,
`fontes` scoped to its 5 designated keys. **The v19 output does not:**

- only **11 of 46** required top-level keys are present;
- **28 fields were dumped inside `fontes`** instead — including fields
  that have nothing to do with sourcing (`numero_edital`, `orgao_licitante`,
  `sistema_compras_url`, `restricoes_participacao`, `pontos_de_atencao`,
  `sicaf_obrigatorio`, `regime_contratacao`, `patrimonio_liquido_minimo`,
  `tipo_sessao`, `tipo_julgamento`, ...), with synthesized values, not
  literal excerpts — itself a further violation of what `fontes` is
  specified to contain;
- **entirely absent, not even inside `fontes`**: `indices_financeiros`,
  `lotes`, `numero_edital`, `modalidade`, `lei_aplicavel`, `prazo_*` (all
  three), `restricoes_participacao`, `pontos_de_atencao`, `is_srp`,
  `modo_disputa`, `modo_adjudicacao`, `tipo_sessao`, `tipo_julgamento`,
  `tipo_entrega`, `sistema_compras`, `uasg_code`, `visita_tecnica_obrigatoria`,
  and both `garantia_contratual` / `vigencia_contrato` / `valor_estimado`
  / `sicaf_obrigatorio` / `regime_contratacao` at top level;
- one internal contradiction survives: top-level `estrutura_disputa`
  states "2 itens avulsos ... menor preço global por item" (correct) while
  `fontes.estrutura_disputa` simultaneously says "Não encontrado."

Any consumer reading the documented schema (as DeepSeek's output does)
would see this candidate as having answered barely a quarter of the
form — even where the underlying extraction, buried in the wrong location,
was actually correct. The GovMachine test harness's PASS is a
JSON-parseable-within-deadline check, not a per-field schema check, so it
did not catch this. This is a new failure mode: v14 never exhibited it.

## Field-by-field against the source (PDF `15cb86ca…ca6bb9`), scored by
## the value actually present anywhere in the payload

Verified independently against the source text (not just against
DeepSeek), via `pdftotext -layout` line references:

1. `garantia_contratual` (only in `fontes`): "não exigida" — **wrong**;
   clause 11.1 (source line 1823) requires 5% ("comprovante de prestação
   de garantia no valor correspondente a 5%..."). Same wrong value as v14,
   now also missing from top level.
2. `vigencia_contrato` (only in `fontes`): "Não encontrado" — **wrong**;
   clause 9.1 (source line 1810) states 12 months, extendable to a decenal
   ceiling ("prazo de vigência ... será de 12 (doze) meses ... respeitada
   a vigência máxima decenal"). Identical miss to v14 — the evidence
   trajectory never reached line ~1810 in either run.
3. `indices_financeiros`: **absent from the payload entirely** (v14 at
   least had the key, empty). Ground truth (source lines 594–606): ILG,
   ISG, ILC, each required >1,0.
4. `patrimonio_liquido_minimo` (only in `fontes`): "não exigido" —
   **wrong**; source line 608–611 makes the 10%-of-proposal-value PL
   requirement conditional on any index being ≤1,0 — present but
   unconditioned-away incorrectly, same as v14.
5. `certificacoes_exigidas`: present (top level) but `[]` — **wrong**,
   unchanged from v14; source lines 700–704 require attestation of
   inclusion in the ISG Provider Lens 2025 reference matrix.
6. `sicaf_obrigatorio` (only in `fontes`): `true` — **wrong** in the same
   direction as v14; every SICAF mention in the source (lines 859–866,
   1084–1088, 1424–1429) is an Administration-side consultation duty, not
   a licitante eligibility gate.
7. `regime_contratacao` (only in `fontes`): "serviço com dedicação
   exclusiva de mão de obra" — **wrong**, and notably the word "dedicação"
   does not occur anywhere in the 2,178-line extracted source text (zero
   grep hits). This is the same fabricated conclusion v14 reached, carried
   over unchanged.
8. `valor_estimado` (only in `fontes`): "sigiloso" — **wrong** in the same
   way as v14; the word "sigiloso" likewise does not occur anywhere in the
   source text. DeepSeek's answer ("Não encontrado — indicated in an
   external Anexo I not included in the bundle") is the accurate read.
9. `lotes`: **absent from the payload entirely** — a regression vs. v14,
   which at least surfaced the 2-item structure with correct per-item hour
   totals (36.480h / 66.120h) inside `estrutura_disputa`.

Unchanged and still correct (buried in `fontes`, not top level, but
substantively right): `data_abertura` 14h10; the hour-quantified
`habilitacao_tecnica_resumo` breakdown (2.880h/8.640h/6.720h/4.800h/
12.480h/2.880h/5.760h across the seven technologies); no fabricated
subcontratação claim; the ME/EPP receita-bruta restriction.

## Correction (2026-07-20, later same day): the root-cause section below is superseded

The section immediately below ("the annex lesson didn't fire...") was written
from the trajectory log alone, without inspecting the serving stack's own
recovery logic. Owner directive afterward: "close the gap by testing against
the real EditalSimpleSchema shape." That work
(`schema_fidelity/edital_simple_schema.py`,
`schema_fidelity/validate_simple_output.py`,
`schema_fidelity/local_schema_selftest.py`,
`schema_fidelity/local_schema_selftest_realtext.py`) both quantified this run
precisely and overturned the mechanism originally proposed here. Corrected
findings:

1. **Quantified**: the automated validator scores this run at exactly
   10/44 (0.2273) real top-level fields present, versus 44/44 (1.0) for the
   DeepSeek comparator, the 4B v8 diagnostic, and the 9B v14 diagnostic —
   confirming the regression is unique to this run, not a pre-existing
   pattern.
2. **The recovery mechanism, confirmed to have fired**: reading
   `learning_core/llm/gateway.py:generate_tool_policy_chat` alongside
   `govmachine/goreason/agentic/agent.go`'s round loop shows that once
   cumulative prior tool calls reach `max_tool_calls_before_recovery` (14 in
   this serving config), the NEXT round is answered entirely by the frozen
   BASE model (`llm.set_adapter(None)`) with tools withdrawn — the trained
   v19 adapter has no say in that answer at all. Round 5 in this run's log
   (17 prior tool calls ≥ 14) mathematically must have taken this path;
   `agent.go`'s "one-time reflection" logic (line ~392) independently
   explains the observed "reflection round=5" log line regardless of which
   path produced the content.
3. **But the recovery path itself is not inherently broken**: a local
   self-test hitting the same `/v1/chat/completions` endpoint with the real
   `EditalSimpleSchema` prompt (system + output-schema + user instructions,
   transcribed verbatim from `goreason/agentic/prompt.go` and
   `edital_extraction.go`) and a forced prior-tool-call count of 17 —
   reproducing the exact recovery trigger — consistently returned
   **44/44-complete, largely accurate** JSON, whether tested with clean
   synthetic evidence (up to 64,689 prompt tokens, well past the real run's
   ~55k) or with real excerpts from this same source PDF (33,042 prompt
   tokens). In the real-text probe the recovery path correctly extracted
   `indices_financeiros` and `patrimonio_liquido_minimo` — both of which the
   real diagnostic got wrong — showing the base model, given equivalent
   real content and a normal token budget, does not collapse the schema.
4. **Net conclusion**: the recovery-to-base-model handoff is confirmed as
   the mechanism that removed the trained adapter's authority over the final
   answer, but it is not sufficient by itself to explain the collapse — the
   real round 5 saw something (the actual accumulated real conversation,
   not a reconstruction of it) that neither a long synthetic context nor a
   real-text reconstruction of similar size reproduced. This was NOT
   resolved by reconstruction; it requires capturing the real trajectory
   directly. `LEARNING_CORE_CAPTURE_CHAT_DIR` (already wired into
   `learning_core/api/app.py`'s `/v1/chat/completions` handler) was not set
   for this run; it should be set for any future SIMPLE diagnostic so the
   exact request/response pair is available if this recurs, closing the
   question definitively instead of by reconstruction.
5. The original coverage-policy finding stands independently of the above:
   the trajectory really did stop at line 950 without reaching the annex
   (lines ~1810/1823), via a blind sequential `read_lines` sweep rather than
   the trained targeted-search pattern. That is a real, separate defect from
   the schema-collapse mechanism analyzed here.

This corrects, but does not retract, the decision-rule outcome below: v19
still loses to DeepSeek, and by a wider margin than v14, for the reasons
re-verified above. It corrects only the mechanism, not the verdict.

## Root cause (original, partially superseded by the correction above): the annex lesson didn't fire, and coverage got worse, not better

Round 3–4's `read_lines` calls swept lines 1→950 sequentially in fixed
100-line chunks — a blind forward dump, not the trained pattern (index →
targeted `search` → read exact hits → a second `search` specifically for
contract/annex terms → read that hit). The document is ~2,178 extracted
lines / 43 pages; the contract-annex clauses that hold vigência (line
1810) and garantia (line 1823) sit well past line 950. By the time the
17th tool call was issued, the 14-call recovery threshold — carried over
unchanged from the v14 diagnostic's latency budget — forced termination
via `reflection` before evidence gathering ever reached that region.

The v19 curriculum trained the "search for the annex before declaring
sufficiency" behavior against a synthetic tool surface (`index`/`search`/
`read` verb families). Against GovMachine's real tools (`get_bundle_index`/
`search`/`read_lines`), the model fell back to a generic "keep reading
forward" heuristic instead of issuing the targeted annex-seeking search
the curriculum taught. The lesson did not transfer across the tool-surface
gap, and the fixed recovery cap cut off the sequential sweep before it
would have reached the annex on its own.

## Decision-rule outcome

Parseable JSON, inside the 25-minute deadline: yes. Materially better than
DeepSeek V4 Flash under manual field-by-field source review: **no, and by
a wider margin than the v14 diagnostic** — v19 loses on the same 7
substantive fields v14 lost, has newly lost `lotes` and
`indices_financeiros` outright, and additionally fails to deliver roughly
two-thirds of the required schema at the documented top-level paths. The
comparator stands. The diagnostic is evaluation-only and enters no
training.

## Standing of the thesis after three diagnostics

Across three owner diagnostics the Learning Factory has demonstrably
taught, through its product flow alone: bounded retrieval, deadline-safe
termination, batched evidence gathering, long-context structured
synthesis, and (when the answer path is actually reached) near-verbatim
extraction — on a real Portuguese procurement pipeline, from purely
synthetic English training data. What v19 newly exposes is a transfer gap
the promotion ladder cannot see: none of the synthetic gate tasks are
scored against the real GovMachine output schema, so a curriculum change
(the annex packet's extended skeleton) can silently erode top-level
schema discipline on the *actual* target schema without moving the gate
score at all (v19 deployed at 0.8631, no regression, by the synthetic
gate's own measure). Closing this would require either testing against
the real `EditalSimpleSchema` shape directly, or adding a schema-fidelity
check to the SIMPLE diagnostic decision rule itself, not just a factual
field-by-field read.
