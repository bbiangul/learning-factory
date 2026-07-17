# DeepSeek development SIMPLE — source audit

## Scope and provenance

- Source: `/Users/brunobiangulo/Downloads/Edital_PE_17-2026.pdf`
- Source SHA-256:
  `15cb86ca489e6dacb8da2831ed9701bb9bbc05c5a9895a5f3cd4447048ca6bb9`
- Candidate:
  `govmachine/worker/research/reverse/e2e_results/e2e_local_Edital_PE_17-2026__deepseek_deepseek-v4-flash/01_simple_SIMPLE.json`
- Review method: Poppler layout extraction plus visual inspection of the original
  PDF pages containing the preamble, technical qualification, proposal table,
  service location, term, guarantee, integrity program, and subcontracting.
- This is the development edital. The second sealed edital was not opened.

## High-impact field verdicts

| Field / claim | Verdict | Source check |
|---|---|---|
| `numero_edital`, modality, law, authority | correct | Preamble identifies PE 17/2026-DEC, electronic lowest-price procurement under Lei 14.133/2021 (PDF p.1). |
| Opening and proposal times | correct | Proposals close 25/02/2026 13:59 and price-dispute session starts 14:10 (PDF p.1). |
| Open dispute mode | correct | Item 6.9 expressly says `modo de disputa aberto` (PDF p.5). |
| Consortium prohibited | correct | Item 4.1.6 bars companies gathered in consortium. |
| Lot records for two ungrouped items | correct under the supplied lot rule | The proposal table contains item 1 (36,480 technical hours) and item 2 (66,120), with no group/lote marker (PDF p.23). The prompt explicitly says ungrouped items become `item-N` records. |
| `estrutura_disputa` says “2 itens independentes” and `modo_adjudicacao: por_item` | **incorrect / internally inconsistent** | Item 7.1 expressly establishes `MENOR PREÇO GLOBAL` (PDF p.7). The answer may preserve two ungrouped item records because the lot rule demands it, but it cannot assert independent per-item adjudication without reconciling the global-price clause. DeepSeek's MEDIUM answers themselves call the criterion global. |
| Technical-hour thresholds | correct | The detailed Java/Delphi/PHP/Flutter/AI/cloud/data-science quantities match item 9.2.4(a) (PDF pp.12–13). |
| Contract guarantee | correct | Clause 11.1 requires 5% over the total contract (PDF pp.36–37). |
| Contract term | correct | Clause 9.1 gives 12 months and permits extension up to the ten-year maximum (PDF p.36). |
| Technical visit | correct | The proposal may include either the visit declaration or the waiver declaration (PDF p.23), so it is not mandatory. |
| Estimated value unavailable in bundle | correct | Item 2.1 points to Annex I/TR; the analyzed 43-page bundle does not contain that annex or an actual estimate. The R$10M occurrence is only the integrity-program threshold. |
| `entrega_unico_local: true` | **incorrect** | Clause 2.2 permits the TJRS headquarters, another location designated by TJRS, the contractor's office, remote work, or home office (PDF p.27). The Boolean cannot be true. |
| ISG Provider Lens described as a “certification” | **incorrect characterization** | Item 9.2.4(b) requires the bidder to attest that it appears in at least one 2025 ISG Provider Lens reference report (PDF p.13). The source does not call this a certification. |
| Integrity program threshold `≥ R$10M` | **incorrect boundary** | Clause 14.1 says term at least 180 days **and global value greater than** R$10,000,000, not greater-than-or-equal (PDF p.40). |
| `sistema_compras_url` with invented `https://` | source-fidelity defect | The preamble prints `pregaoonlinebanrisul.com.br` without a scheme (PDF p.1). Normalizing it to a complete HTTPS URL may be operationally useful, but violates the prompt's no-invention rule unless marked as normalization. |
| `uasg_code: "Não encontrado"` | schema defect | The requested schema says to return the code or `""` when absent. DeepSeek used a different sentinel. |
| ISG risk commentary | unsupported inference | `restritiva e incomum, reduz drasticamente o universo` is not a source extraction and is not supported by a validated KB call in the result. The prompt explicitly says extractor, not legal consultant. |
| Per-claim citations | broad compliance failure | The system requires a citation for every factual claim. Most scalar fields and attention points contain no section/page/line citation, even when their values are otherwise correct. |
| `fontes.estrutura_disputa` | literalness defect | It is a synthesized sentence from table cells (`Item 1: ...`) rather than a word-for-word source excerpt, despite `fontes` requiring literal copied text. |

## Corrected decision-critical values

```json
{
  "entrega_unico_local": false,
  "certificacoes_exigidas": [],
  "requisito_referencia_isg": "A licitante deve atestar inclusão em ao menos um relatório do Quadro de Referências 2025 do ISG Provider Lens ligado a uma categoria do objeto [Edital §9.2.4(b), p.13].",
  "programa_integridade_condicao": "Prazo contratual >= 180 dias e valor global > R$ 10.000.000,00 [Minuta §14.1, p.40].",
  "sistema_compras_url_literal": "pregaoonlinebanrisul.com.br",
  "uasg_code": ""
}
```

`requisito_referencia_isg` and `programa_integridade_condicao` are audit labels,
not additions to the production SIMPLE schema. In a conformant answer, the ISG
requirement belongs in technical qualification / attention details with precise
source wording, not as a fabricated certification.

## Benchmark implication

DeepSeek is structurally strong and extracts most high-value facts correctly,
but it is not a gold reference. A local candidate can beat it materially by
remaining source-literal at boundaries, avoiding contradictory Booleans,
respecting exact schema sentinels, and attaching citations consistently. These
are measurable criteria rather than stylistic preference.
