# Qwen 3.5 4B v8 GovMachine development SIMPLE result (owner diagnostic)

Run completed: 2026-07-16 (America/Sao_Paulo).

## Verdict

**The candidate completed the production SIMPLE pipeline — the first
Learning Factory candidate ever to do so — but does not beat DeepSeek V4
Flash on source fidelity. MEDIUM and DEEP remain closed.**

- finished in **17m37s, inside the unchanged 25-minute schema deadline**
  (every prior attempt, including the 27B, timed out at round 10-11 with
  no final);
- 18 evidence tool calls (search and read_lines over the Docling bundle),
  then a reflection round and a 1,223-token schema-valid final at a
  68,423-token prompt;
- result artifact:
  `e2e_local_Edital_PE_17-2026__learning-core-pack-1__qwen35-4b-v8-owner-diagnostic/01_simple_SIMPLE.json`;
- run totals: 20 LLM rounds, 851,329 tokens, local cost $0.

## Field-by-field source adjudication (PDF `15cb86ca…ca6bb9`)

Correct or tied with DeepSeek (majority of the ~45 schema fields):
modalidade, lei aplicável, número, órgão, objeto, segmento, sistema e URL,
tipo de sessão/julgamento/disputa, prazo de propostas (13h59 25/02/2026),
prazos de impugnação/esclarecimento (3 dias úteis), garantia contratual
(5%), consórcio vedado (4.1.6), não exclusivo ME/EPP, não SRP, atestado
exigido, patrimônio líquido 10% (sem a nuance condicional), locais Porto
Alegre.

Material errors against the source (DeepSeek correct in each):

1. `vigencia_contrato`: wrote "prorrogável até 60 meses"; clause 9.1 says
   vigência máxima **decenal** (120 meses) — and its `fontes` quote for
   this field cites the **insurance-validity clause 11.1.4.1**, a
   misattributed source;
2. `habilitacao_tecnica_resumo`: "atestado de 3 anos … ≥50% dos postos" —
   **fabricated**; the source requires hour-quantified atestados over 12
   meses (2.880h a 12.480h por tecnologia) and nowhere mentions postos or
   50%;
3. `valor_estimado`: "sigiloso" — **fabricated**; the source points to the
   Termo de Referência (placeholders "R$ xx"), with no sealed-budget
   clause;
4. `certificacoes_exigidas`: lists generic fiscal certidões and **misses
   the ISG Provider Lens 2025**, the edital's most distinctive requirement;
5. `indices_financeiros`: empty, though ILG/ISG/ILC > 1,0 are explicit
   (the candidate mentions them only in pontos_de_atencao);
6. `sicaf_obrigatorio`: true — the source uses SICAF only as an
   Administration-side check;
7. `visita_tecnica_obrigatoria`: true — clause 5.6.1 declares vistoria a
   **faculdade**, with a renunciation declaration option;
8. `regime_contratacao`: "com dedicação exclusiva" — the phrase does not
   occur in the source;
9. `restricoes_participacao`: "vedação a subcontratação" — minuta 15.2
   **permits** subcontratação a critério do contratante;
10. `data_abertura`: 13:59 (proposal deadline) instead of the session
    opening at **14h10**;
11. `estrutura_disputa`: "grupo único com **3** itens" — the TR shows
    **2** items (36.480h and 66.120h); the candidate is right that
    judgment is global (7.1, quoted verbatim in its fontes) where DeepSeek
    wrongly calls the items independent, but wrong on the count, and its
    `lotes` array is empty while DeepSeek's lists both items with correct
    quantities.

DeepSeek's own imperfections for the record: "itens independentes/disputa
por item individual" contradicts the global judgment criterion, and both
outputs put `modo_adjudicacao: por_item` against clause 7.1.

## Decision-rule outcome

Parseable, schema-valid, in-deadline: yes. Materially better than DeepSeek
V4 Flash under source review: **no** — DeepSeek wins on 10+ material
fields with only one nuance (global judgment) in the candidate's favor.
The diagnostic is evaluation-only and enters no training. Per the frozen
rule, the comparator stands and MEDIUM/DEEP remain closed.

## What the diagnostic proved

The two consistent production failure modes of every earlier candidate —
unbounded searching past the deadline and inability to emit a large
structured final over a 60k+ token context — are **solved** by the
UI-trained bounded-retrieval curriculum: the policy generalized from 24
synthetic English training trajectories to a real Portuguese procurement
pipeline, unseen tools, and a 68k-token context. The remaining gap is
extraction fidelity on a dense 2,100-line legal document — hour tables,
conditional clauses, attachment-level requirements — which is a knowledge
capacity gap of the 4B backbone, not a policy gap. The residual ladder
leaves (H1R2 task 14, the sentence template) correctly predicted the
error class that appeared here: fine-grained source-grounded fidelity.
