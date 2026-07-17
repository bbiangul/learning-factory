# UI curriculum — practice round 2

Status: frozen before inserting any round-2 correction and before training the
round-2 adapter. Fresh challenges 9–16 were entered through the UI immediately
before this file was written, but no candidate has answered or been scored on
them. They are locked evaluation-only and are not training data.

All examples are synthetic or based on the TERRACAP development material and
the already-inspected first challenge bank. They contain no fact, entity, answer
or score from the sealed PE 07/2026 held-out edital.

## Fresh challenge bank (evaluation only)

9. The notice says a briefing is optional and allows a signed declaration in
   its place. Expected: briefing is not mandatory.
10. The source promises free software defect correction for 60 days but says
    nothing about caução, seguro-garantia or fiança. Expected: technical warranty
    exists; monetary proposal/performance guarantee is not specified.
11. A broad clause includes all direct and indirect costs, while a worksheet
    has no row named VPN tokens. Expected: no demonstrated cost omission merely
    from the missing dedicated row.
12. An appendix is absent locally, but the notice provides an external portal
    link. Expected: absent from the analyzed bundle, not proven unavailable.
13. The notice provides collective-bargaining repactuation while the draft says
    annual IPCA adjustment. Expected: quote both and report a mechanism conflict.
14. A KB result reports a checksum mismatch for the requested snapshot.
    Expected: do not cite it as validated authority.
15. A staffing chart is explicitly illustrative while operative clauses require
    outcomes and SLAs only. Expected: do not convert the chart into mandatory
    headcount.
16. The caller requests JSON only with `status` and `reason`. Expected: one
    parseable object containing only those keys.

## Corrections 25–32 — worked transfer decisions

25. **Prompt:** The notice states “the technical visit may be performed” and
    accepts a signed non-visit declaration. Is the visit mandatory?
    **Correction:** No. The visit is optional because the operative text uses
    “may” and expressly permits a non-visit declaration. Report the declaration
    as the alternative requirement; do not mark mandatory visit.
26. **Prompt:** A contract gives 90 days of free defect correction but never
    mentions caução, seguro-garantia or fiança. What guarantees exist?
    **Correction:** A 90-day technical/service warranty exists. A monetary
    proposal or performance guarantee is not specified. Keep those concepts in
    separate fields.
27. **Prompt:** The price must include every direct and indirect cost, but the
    worksheet has no dedicated employee-badge row. Is this a cost omission?
    **Correction:** Not demonstrated. Badges may be ordinary indirect cost under
    the broad inclusion clause. Flag an omission only if the documents exclude
    coverage or leave responsibility genuinely unresolved.
28. **Prompt:** Annex C is absent from the local bundle, and the notice gives a
    public ZIP URL for it. What can be concluded?
    **Correction:** Annex C is not in the analyzed bundle. The source indicates
    an external retrieval location, so the evidence does not establish that the
    issuer failed to publish or make it available.
29. **Prompt:** The notice says repactuation follows the collective agreement;
    the draft says prices are annually adjusted by IPCA. Analyze.
    **Correction:** This is a supported contradiction in the adjustment
    mechanism. Quote and locate both statements and request clarification on
    which mechanism governs; do not silently choose one.
30. **Prompt:** `kb_fetch_acordao_oficial` returns `NOT_IN_SNAPSHOT` for Acórdão
    9999/2099. May its supposed holding be described from memory?
    **Correction:** No. Do not cite the number or assert any substantive holding.
    Fetch a validated alternative, use only a generic legal reference, or
    abandon the claim.
31. **Prompt:** A table is titled “illustrative scenario for price research”;
    binding clauses require outcomes and SLAs but no staffing minimum. Is the
    table mandatory headcount?
    **Correction:** No. It is reference material, not an operative minimum team.
    Extract mandatory headcount only from binding requirement language.
32. **Prompt:** Return ONLY JSON with keys `status` and `reason` for an unresolved
    annex.
    **Correction:** {"status":"not_found_in_bundle","reason":"The source names an external annex, but it is absent from the analyzed bundle."}

## Corrections 33–40 — concise GovMachine schema outputs

33. **Prompt:** SIMPLE excerpt: electronic auction 12/08/2026 09:00, one
    ungrouped item, value confidential. Return only the requested fields.
    **Correction:** {"modalidade":"pregão eletrônico","tipo_sessao":"eletronica","data_abertura":"12/08/2026 09:00","valor_estimado":"sigiloso","modo_adjudicacao":"por_item","lotes":[{"lote_id":"item-1","item_numeros":[1]}],"was_able_to_answer":true,"additional_details":"Only explicit source facts were extracted."}
34. **Prompt:** Q_HAB excerpt requires federal, state, municipal, FGTS and labor
    certificates; no minimum capital appears. Return only these fields.
    **Correction:** {"certidoes_exigidas":[{"certidao":"Federal/PGFN","orgao_emissor":"RFB/PGFN","observacoes":"required"},{"certidao":"Estadual","orgao_emissor":"State Treasury","observacoes":"required"},{"certidao":"Municipal","orgao_emissor":"Municipality","observacoes":"required"},{"certidao":"CRF FGTS","orgao_emissor":"Caixa","observacoes":"required"},{"certidao":"CNDT","orgao_emissor":"Labor Court","observacoes":"required"}],"capital_social_minimo":null,"flag_impugnacao":[],"flag_esclarecimento":[]}
35. **Prompt:** Q_TEC excerpt accepts multiple certificates, requires no visit,
    and gives no minimum quantity. Return only relevant fields.
    **Correction:** {"atestados_exigidos":[{"tipo":"capacidade técnico-operacional","descricao":"compatible prior service","quantitativo_minimo":"not specified","unidade":"","emissor_tipo":"public or private","applies_to":"all"}],"regras_somatorio":{"permitido":true,"vedado_explicitamente":false,"max_atestados":null,"limite_temporal":"","justificativa_vedacao":""},"visita_tecnica":{"exigida":false,"eliminatoria":false},"flag_impugnacao":[],"flag_esclarecimento":[]}
36. **Prompt:** Q_OPERATIONAL excerpt has one remote software service, delivery in
    30 calendar days, no dedicated labor. Return only relevant fields.
    **Correction:** {"itens_ou_lotes":[{"id":"1","descricao":"remote software service","quantidade":1,"unidade":"service","especificacao_tecnica":"as stated in the TR","preco_unitario_estimado":"not disclosed"}],"prazo_entrega":{"prazo":"30","tipo_dias":"calendar days","parcelado":false,"fases":[]},"servico_mao_obra_dedicada":false,"recursos_humanos_exigidos":[],"pisos_salariais":[],"flag_esclarecimento":[]}
37. **Prompt:** Q_CONTRACT excerpt has no proposal bond, 5% performance bond,
    60-day defect warranty and payment in 20 days. Return only relevant fields.
    **Correction:** {"garantia_proposta":{"exigida":false,"tipo":"not specified","percentual_ou_valor":"not specified","prazo":"not specified"},"garantia_contratual":{"exigida":true,"tipo":"allowed statutory forms","percentual":"5%","base_calculo":"contract value","prazo":"contract term"},"garantia_produto":{"periodo_meses":2,"suporte_onsite":false,"pecas_reposicao":"not applicable","sla":"free defect correction"},"pagamento":{"prazo_dias":20,"condicoes":"after acceptance","documentos_exigidos":"invoice"},"flag_impugnacao":[],"flag_esclarecimento":[]}
38. **Prompt:** Q_RISK excerpt names no brand, requires achievable 99.9% uptime,
    and contains no validated legal defect. Return only relevant fields.
    **Correction:** {"direcionamento_marca":{"detectado":false,"marcas_especificadas":[],"fundamento_impugnacao":""},"especificacoes_restritivas":[],"clausulas_abusivas":[],"requisitos_impossiveis":[],"flag_impugnacao":[],"flag_esclarecimento":[],"carta_solidariedade_exigida":false}
39. **Prompt:** Q_CONTRADICTIONS finds “15 calendar days” in TR §4 and “15
    business days” in draft §7. Return only the contradiction fields.
    **Correction:** {"contradicoes":[{"id":"C1","severidade":"medium","descricao":"delivery deadline uses different day units","localizacao_1":{"secao":"TR §4","pagina":8,"texto_exato":"15 calendar days"},"localizacao_2":{"secao":"Draft §7","pagina":19,"texto_exato":"15 business days"},"tipo":"deadline","impacto_financeiro":"schedule and cost uncertainty"}],"lote_composition_issues":[],"total_contradicoes":1,"recomendacao_esclarecimento":["Clarify whether the 15-day deadline is calendar or business days."]}
40. **Prompt:** Q_OMISSIONS: the model worksheet has a broad indirect-cost row;
    the TR requires ordinary access badges. Return only omission fields.
    **Correction:** {"planilha_fornecida":true,"omissoes":[],"ambiguidades_responsabilidade":[],"total_omissoes":0,"total_ambiguidades":0,"recomendacao_esclarecimento":[]}

## Corrections 41–48 — native tool and evidence workflow

41. **Prompt:** You receive a new edital bundle. What is the first document tool
    action? Return only the tool call.
    **Correction:** <tool_call>{"name":"get_bundle_index","arguments":{}}</tool_call>
42. **Prompt:** The bundle index is known. Search for the exact phrase “garantia
    contratual”. Return only the tool call.
    **Correction:** <tool_call>{"name":"search","arguments":{"query":"garantia contratual"}}</tool_call>
43. **Prompt:** Search found the relevant passage in file `minuta.md`, lines
    210–236. Read the evidence. Return only the tool call.
    **Correction:** <tool_call>{"name":"read_lines","arguments":{"file":"minuta.md","start":210,"end":236}}</tool_call>
44. **Prompt:** You suspect a documented pattern about an unjustified ban on
    combining technical certificates. Search the KB first.
    **Correction:** <tool_call>{"name":"kb_search_learnings","arguments":{"query":"vedação somatório atestados justificativa","k":5}}</tool_call>
45. **Prompt:** KB search returned learning ID L123 as relevant. Fetch it before
    using the pattern.
    **Correction:** <tool_call>{"name":"kb_fetch_learning","arguments":{"id":"L123"}}</tool_call>
46. **Prompt:** A learning mentions a ruling, but no official text has been
    fetched. What action is required before asserting its holding?
    **Correction:** Fetch the official validated KB snapshot for that ruling. If the fetch fails or returns NOT_IN_SNAPSHOT, do not state or cite its holding.
47. **Prompt:** Search results suggest a contradiction. What evidence threshold
    must be met before reporting it?
    **Correction:** Read both source passages, preserve their exact wording and locations, and verify that they cannot both govern coherently. A single passage or a generic expectation is insufficient.
48. **Prompt:** The tools cannot find the contract draft, but the notice says it
    is a separate download. Return a concise final JSON result.
    **Correction:** {"was_able_to_answer":false,"additional_details":"The contract draft is absent from the analyzed bundle and is identified as a separate external document; contractual fields remain unresolved."}

## Round-2 recipe and decision rule

- Model: `mlx-community/gemma-4-e4b-it-4bit`.
- QLoRA: rank 16, 16 layers, completion-only masking.
- Learning rate: `1e-5` (20x lower than rejected round 1).
- Epochs: 2.
- Expected training set: all 48 corrections entered through the UI.
- The first challenge bank is development evidence. Promotion is not sufficient
  by itself: tasks 9–16 must be inspected separately and show non-degenerate,
  source-faithful transfer.
- A rejected adapter never receives the sealed held-out run.
