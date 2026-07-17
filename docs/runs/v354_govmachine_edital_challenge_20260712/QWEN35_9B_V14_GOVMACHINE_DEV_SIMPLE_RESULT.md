# Qwen 3.5 9B v14 GovMachine development SIMPLE result (owner diagnostic)

Run completed: 2026-07-17 (America/Sao_Paulo).

## Verdict

**Completed in 15m26s — the fastest and most decisive run of the
challenge — with fidelity far above the 4B, but DeepSeek V4 Flash still
wins on completeness.** MEDIUM and DEEP remain closed.

Run shape (vs the 4B's 20 rounds / 851k tokens / 17m37s):

- **6 rounds, 309,374 tokens**: one bootstrap search, then three rounds of
  **batched tool calls** (6, 5, and 5 parallel calls — behavior the 4B
  never exhibited), then an unforced 1,722-token final at round 5 (the
  14-call recovery cap never had to fire);
- schema-valid, inside the 25-minute deadline with nine minutes to spare.

## Field-by-field against the source (PDF `15cb86ca…ca6bb9`)

Where the 9B fixed the 4B's errors (all verified against the source):

- `data_abertura` 14h10 ✓ (4B wrote the proposal deadline);
- `estrutura_disputa`/`lotes`: **2 items with the correct 36.480h and
  66.120h quantities** ✓ (4B invented "3 itens" and left lotes empty);
- `habilitacao_tecnica_resumo`: the hour-quantified requirements —
  2.880h SpringBoot+Angular, 8.640h Java EE, 6.720h PHP, 4.800h Flutter,
  12.480h IA, AWS, 5.760h Ciência de Dados, 12 meses, item 9.2.4 — the
  hardest extraction in the document, essentially perfect ✓ (the 4B
  fabricated "3 anos / 50% dos postos");
- `visita_tecnica_obrigatoria`: false ✓ (clause 5.6.1 faculty; 4B wrong);
- no false subcontratação claim, no fabricated 60-month vigência, and the
  ME/EPP receita-bruta restriction (4.1.10) surfaced correctly.

Remaining material errors (DeepSeek correct in each):

1. `garantia_contratual`: **"não exigida" — wrong**; minuta clause 11.1
   requires 5% (both DeepSeek and even the 4B got this);
2. `vigencia_contrato`: "Não encontrado" — the 12-month/decenal clause is
   minuta 9.1 (a miss, though notably not a fabrication);
3. `indices_financeiros` empty and `patrimonio_liquido` "não exigido" —
   ILG/ISG/ILC > 1,0 and the conditional 10% PL are explicit;
4. `certificacoes_exigidas` empty — misses ISG Provider Lens 2025;
5. `sicaf_obrigatorio`: true (SICAF is only an Administration-side check);
6. `regime_contratacao`: "com dedicação exclusiva" — unsupported;
7. `valor_estimado`: "sigiloso" — unsupported (the TR indicates values).

## The new, sharper failure signature

Errors 1-3 share one mechanism: they live in the **contract minuta and
qualification annex (source lines ~595 and ~1810-1870)** — regions the
model never read. Its four evidence rounds covered searches plus early
document sections, then it declared sufficiency. Critically, **everything
it actually read, it extracted essentially verbatim-correctly** — the
long-gate fidelity transferred. The 4B's problem was extraction fidelity;
the 9B's problem is **evidence coverage policy**: its trained sufficiency
checklist (measurements, bounds, ownership, controls, sources) does not
include "read the contract annex before answering". That is a curriculum
statement away, not a capacity wall.

## Decision-rule outcome

Parseable, schema-valid, in-deadline: yes. Materially better than DeepSeek
V4 Flash: **no** — DeepSeek remains ahead on seven material fields with
none in the 9B's favor. The comparator stands; the diagnostic is
evaluation-only and enters no training.

## Standing of the thesis after two diagnostics

Across two owner diagnostics the Learning Factory has now demonstrably
taught, through its product flow alone: bounded retrieval, deadline-safe
termination, batched evidence gathering, long-context structured synthesis,
and near-verbatim extraction of read material — on a real Portuguese
procurement pipeline, from 24 synthetic English trajectories. The single
remaining gap to DeepSeek V4 Flash is a coverage checklist (read the
annexes/minuta before declaring sufficiency), which is precisely the kind
of behavior this corpus format already teaches.
