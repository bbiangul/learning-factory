#!/usr/bin/env python3
"""Local, fast, repeatable schema-shape self-test against the REAL
EditalSimpleSchema prompt (govmachine/goreason/agentic/edital_extraction.go +
prompt.go, transcribed verbatim below — evaluation-only, no real edital
content, no PDF, no Docling, no DeepSeek comparator).

Purpose: confirm or refute the hypothesis that the v19 SIMPLE diagnostic's
schema collapse (only 10/44 real top-level fields present, see
QWEN35_9B_V19_GOVMACHINE_DEV_SIMPLE_RESULT.md) is caused by
learning_core.llm.gateway._clean_base_tool_recovery silently handing the
final-answer generation to the UNTRAINED BASE MODEL whenever the prior
tool-call count reaches max_tool_calls_before_recovery — not by a curriculum
transfer failure of the trained adapter itself.

Method: hit the already-running /v1/chat/completions endpoint directly with
two synthetic conditions that differ ONLY in how many prior (fabricated,
non-real) assistant tool_calls are already in the message history:
  - UNDER budget (prior_count < max_tool_calls_before_recovery): the
    candidate's own trained adapter should generate the final answer.
  - AT/OVER budget (prior_count >= max_tool_calls_before_recovery): the
    recovery path fires and the frozen base model generates the final
    answer instead.
Both conditions use the same real output-schema instructions and the same
tiny set of invented (fictional company, fictional numbers) evidence
snippets, so any difference in schema conformance isolates the recovery
mechanism as the cause, not the underlying facts or the schema instructions.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edital_simple_schema import FIELDS, validate  # noqa: E402

BASE_URL = "http://127.0.0.1:8743"
MODEL = "learning-core-pack-1"

# Verbatim from govmachine/goreason/agentic/prompt.go:buildOutputSchemaPrompt.
# Field NAMES/TYPES only (the API contract) — no real document content.
def build_output_schema_prompt(schema: dict[str, str]) -> str:
    keys = sorted(schema.keys())
    lines = [
        "",
        "OUTPUT FORMAT — you MUST respond with ONLY a JSON object (no markdown, no extra text):",
        "{",
        '  "was_able_to_answer": true/false,',
    ]
    for i, k in enumerate(keys):
        comma = "," if i < len(keys) - 1 else ""
        lines.append(f'  "{k}": <{schema[k]}>{comma}')
    lines.append("}")
    lines.append("")
    lines.append("RULES FOR STRUCTURED OUTPUT:")
    lines.append(
        '- "was_able_to_answer": set to true ONLY if at least one field contains '
        'actual extracted information (not "Não encontrado nos documentos"). '
        'Set to false if ALL fields are "Não encontrado nos documentos"'
    )
    lines.append("- For fields where you found the information, fill with the exact value from the documents with citation")
    lines.append('- For fields where you could NOT find the information, use "Não encontrado nos documentos"')
    lines.append("- Output ONLY the JSON object — no explanations before or after")
    lines.append("- Every value must come from the documents — DO NOT invent or assume values")
    return "\n".join(lines)


# Type descriptions verbatim from edital_extraction.go OutputSchema, trimmed
# to the type+shape hint only (dropping the Portuguese domain prose) so this
# stays close to the real prompt without carrying extraction guidance text
# that belongs to training/production, not this structural probe. Using the
# REAL field names is intentional: they are the schema's API contract (what
# GovMachine reads back), not extracted document content.
OUTPUT_SCHEMA = {k: v for k, v in {
    "numero_edital": "string",
    "orgao_licitante": "string",
    "modalidade": "string",
    "tipo_julgamento": "string",
    "lei_aplicavel": "string enum",
    "regulamento_interno_orgao": "string",
    "tipo_sessao": "string enum",
    "local_sessao_presencial": "string",
    "sistema_compras": "string",
    "sistema_compras_url": "string",
    "uasg_code": "string",
    "data_abertura": "string date",
    "prazo_proposta": "string date",
    "prazo_impugnacao": "string date",
    "prazo_esclarecimento": "string date",
    "valor_estimado": "string",
    "is_srp": "boolean",
    "modo_adjudicacao": "string",
    "lotes": "array of objects {lote_id, item_numeros, criterio_julgamento, qtd_total, valor_total_estimado}",
    "baseline_salarial_declarado": "object {tipo, codigo, anexo, regiao_cct, trecho_literal, secao_pagina} or null",
    "perfis_canonicos": "array of objects {codigo_edital, nome_canonico, senioridade, piso_salarial_citado}",
    "objeto_resumido": "string",
    "segmento": "string",
    "locais_entrega": "array of strings",
    "entrega_unico_local": "boolean",
    "tipo_entrega": "string",
    "abrangencia_geografica": "string",
    "exclusivo_me_epp": "boolean",
    "consorcio_permitido": "boolean",
    "restricoes_participacao": "array of strings",
    "certificacoes_exigidas": "array of strings",
    "atestado_capacidade_exigido": "boolean",
    "visita_tecnica_obrigatoria": "boolean",
    "patrimonio_liquido_minimo": "string",
    "indices_financeiros": "array of objects {indice, valor_minimo}",
    "sicaf_obrigatorio": "boolean",
    "vigencia_contrato": "string",
    "modo_disputa": "string enum",
    "regime_contratacao": "string",
    "garantia_contratual": "string",
    "estrutura_disputa": "string",
    "habilitacao_tecnica_resumo": "string",
    "pontos_de_atencao": "array of strings",
    "fontes": "object {campo: trecho_literal} — ONLY for these 5 keys: vigencia_contrato, garantia_contratual, valor_estimado, estrutura_disputa, habilitacao_tecnica_resumo. Copy a literal excerpt for each; do not add any other key.",
}.items()}

assert set(OUTPUT_SCHEMA.keys()) == set(FIELDS.keys())

SYSTEM_PROMPT = (
    "You are a procurement document analyst for Brazilian public procurement (licitação).\n"
    "You answer questions by navigating documents using the tools provided.\n\n"
    "IMPORTANT INSTRUCTIONS:\n"
    "- DO NOT CREATE ANY INFORMATION THAT IS NOT IN THE DATA YOU QUERIED\n"
    "- ANSWER ONLY AND UNIQUELY BASED ON THE DOCUMENT CONTENT RETRIEVED VIA TOOLS\n"
    "- DO NOT use prior knowledge, assumptions, or inferences beyond what the text explicitly states\n"
    "- Use the tools methodically to gather all information before producing your final answer\n\n"
    "Handling Complete vs Partial Information:\n"
    "- If you find complete information to answer the question, provide the full answer with citations\n"
    "- If you find partial information, clearly state what was found and what is missing\n"
    '- If you find NO relevant information after searching, say: "Não foi possível encontrar essa informação nos documentos disponíveis."\n'
    "- NEVER fabricate, guess, or fill in gaps with assumed information\n"
    "- TABLES: When reproducing tables, include ONLY the exact rows present in the source. Do not infer additional rows (e.g., if a table lists items A, C, D — do not add B). When citing values from multi-column tables, always read the header row first to identify what each column represents, then cite both the column name and value (e.g., \"Custo Total: R$ X\" not just \"R$ X\")\n\n"
    "WORKFLOW:\n"
    "1. Start with get_bundle_index() to see all documents and their table of contents\n"
    "2. Use search(keywords) to locate relevant sections across all documents\n"
    "3. Use read_lines(doc_id, start, end) to get the exact text for your answer\n"
    "4. Use get_monetary_values() for any money/value/budget questions\n"
    "5. Use get_cross_references() to follow references between sections or documents\n\n"
    "CITATION RULES:\n"
    "- Every factual claim MUST include a citation: [ROLE §SECTION, L<line>, p.<page>]\n"
    '- Example: [EDITAL §8.4, L245, p.12] or [TERMO_REFERENCIA §14.3, L827, p.45]\n'
    "- Page numbers (p.N) are shown in tool outputs when available — always include them in citations\n"
    "- If the source PDF filename is shown in get_bundle_index, mention it when relevant\n"
    "- When information appears in multiple documents, cite all sources\n\n"
    "DOCUMENT PRECEDENCE (for contradictions):\n"
    "1. EDITAL (main bidding document — highest authority)\n"
    "2. TERMO_REFERENCIA (terms of reference)\n"
    "3. ETP (preliminary technical study)\n"
    "4. ARP (price registration record)\n"
    "5. ANEXO (annexes — supplementary)\n"
    "6. RELACAO_ITENS (item catalog)\n\n"
    "LABEL ROUTING (use these to search efficiently):\n"
    '- Qualification/eligibility questions → search for "habilitacao" sections\n'
    '- Penalties/sanctions → search for "sancoes" sections\n'
    '- Contract value/budget → use get_monetary_values() + search "valor"\n'
    '- Participation requirements → search for "participacao", "impedimentos"\n'
    '- Proposals → search for "propostas"\n'
    '- Appeals → search for "recurso"\n'
    '- Deadlines/dates → search for "sessao_pregao", check the edital preamble\n'
    '- Contract terms → search for "contratacao"\n'
    '- Price registration → search for "registro_precos"\n\n'
    "This bundle contains 1 documents from process: selftest-schema-probe\n"
)

KEYWORD_GROUPS = [
    ["edital", "pregão", "concorrência", "licitação", "objeto"],
    ["data", "abertura", "sessão", "proposta", "prazo"],
    ["valor estimado", "preço máximo", "sigiloso", "registro de preços"],
    ["participação", "exclusivo", "ME", "EPP", "consórcio", "vedação"],
    ["habilitação", "atestado", "certificação", "patrimônio", "índice"],
    ["entrega", "local", "execução", "endereço", "regional"],
    ["SICAF", "cadastro", "ComprasNet", "sistema"],
    ["impugnação", "esclarecimento", "recurso"],
    ["Lei 14.133", "Lei 13.303", "Lei 8.666", "Estatuto das Estatais",
     "regulamento interno", "RILC", "Resolução CONAD", "RDC", "Lei 12.462"],
    ["presencial", "eletrônica", "envelope", "lances verbais",
     "lances pela internet", "sessão pública"],
]


def build_keyword_groups_prompt(groups: list[list[str]], output_fields: list[str]) -> str:
    lines = ["\nSEARCH STRATEGY — use these keyword groups to search efficiently:"]
    for i, group in enumerate(groups):
        line = f"  Group {i + 1}: [{', '.join(group)}]"
        if i < len(output_fields):
            line += f' → use to fill "{output_fields[i]}"'
        lines.append(line)
    lines.append("Search each group separately. Combine results to build the complete answer.")
    return "\n".join(lines) + "\n"


SYSTEM_PROMPT += build_keyword_groups_prompt(KEYWORD_GROUPS, sorted(OUTPUT_SCHEMA.keys()))
SYSTEM_PROMPT += build_output_schema_prompt(OUTPUT_SCHEMA)

# Verbatim (trimmed) from EditalSimpleSchema.Prompt (govmachine/goreason/
# agentic/edital_extraction.go) — the harness's own extraction instructions,
# sent as the USER message per agent.go:Query. Not real edital/document
# content — this is the harness's prompt engineering, evaluation-only.
USER_QUESTION = (
    "Extraia os dados principais deste edital de licitação pública brasileira para triagem rápida. "
    "Seja objetivo e preciso. Para cada campo, cite a referência exata [seção, página, linha]. "
    "Se um dado não estiver presente no documento, informe 'Não encontrado'. "
    "ATENÇÃO sobre datas: diferencie data de abertura da sessão, prazo final para propostas, "
    "prazo para impugnação e prazo para esclarecimentos — são datas diferentes. "
    "\n\nFOCO EM DECISÃO: além dos dados cadastrais, esta triagem deve entregar à empresa elementos "
    "concretos para decidir participar ou não. Preencha com atenção vigencia_contrato, regime_contratacao, "
    "garantia_contratual, estrutura_disputa e habilitacao_tecnica_resumo. Ao final, sintetize em "
    "pontos_de_atencao os 3 a 6 fatores que mais influenciam essa decisão — exigências eliminatórias, "
    "atípicas, de risco ou de custo. Cada ponto deve ser específico e acionável."
    "\n\nREGRAS DE FIDELIDADE À FONTE (críticas): "
    "(1) Você é um EXTRATOR, não um consultor jurídico — transcreva o que o edital diz, não o que a lei "
    "em tese determina. "
    "(4) NÃO complete, infira nem 'melhore' o texto com conhecimento jurídico externo. "
    "(5) Se um dado não estiver explícito no edital, escreva 'Não encontrado' — melhor que um palpite."
)

TOOLS = [
    {"type": "function", "function": {
        "name": "get_bundle_index", "description": "List documents and table of contents.",
        "parameters": {"type": "object", "properties": {}},
    }},
    {"type": "function", "function": {
        "name": "search", "description": "Search for keywords across documents.",
        "parameters": {"type": "object", "properties": {
            "keywords": {"type": "string"}}, "required": ["keywords"]},
    }},
    {"type": "function", "function": {
        "name": "read_lines", "description": "Read an exact line range from a document.",
        "parameters": {"type": "object", "properties": {
            "doc_id": {"type": "string"},
            "start_line": {"type": "integer"},
            "end_line": {"type": "integer"},
        }, "required": ["doc_id", "start_line", "end_line"]},
    }},
]

# Entirely invented facts — a fictional company/contract, not real edital text.
FAKE_EVIDENCE = (
    "VERIFIED subject=\"Fictional Corp SA\"; edital_number=\"XY 99/2099\"; "
    "orgao=\"Fictional Ministry\"; modalidade=\"pregão eletrônico\"; "
    "garantia_percent=7; garantia_base=\"valor do contrato\"; "
    "vigencia_meses=24; vigencia_max_meses=48; valor_estimado=\"R$ 1.000.000,00\"; "
    "sicaf_requirement=\"administration-side consultation only\"; "
    "regime=\"sem dedicação exclusiva de mão de obra\"."
)


def fake_tool_round(call_id: str, name: str, args: dict, result_text: str) -> list[dict]:
    return [
        {"role": "assistant", "content": None, "tool_calls": [{
            "id": call_id, "type": "function",
            "function": {"name": name, "arguments": json.dumps(args)},
        }]},
        {"role": "tool", "tool_call_id": call_id, "content": result_text},
    ]


# Generic non-real filler, structurally similar to a real read_lines dump
# (numbered clause-like lines) but with invented, disjoint-vocabulary
# content — used only to stress-test context LENGTH, not to add real
# evidence. Distinct from FAKE_EVIDENCE, which carries the actual synthetic
# facts the model should extract.
def filler_block(seed: int, n_lines: int) -> str:
    lines = []
    for j in range(n_lines):
        lines.append(
            f"{seed}.{j}. Cláusula genérica de preenchimento número {seed}-{j}: "
            "esta linha existe apenas para ocupar espaço de contexto e não "
            "contém nenhuma informação factual relevante para o preenchimento "
            "do formulário solicitado; nenhum campo do formulário deve ser "
            "preenchido com base nesta linha."
        )
    return "\n".join(lines)


def build_messages(n_prior_tool_calls: int, pad_lines_per_call: int = 0) -> list[dict]:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_QUESTION},
    ]
    for i in range(n_prior_tool_calls):
        content = FAKE_EVIDENCE
        if pad_lines_per_call:
            content = FAKE_EVIDENCE + "\n" + filler_block(i, pad_lines_per_call)
        messages += fake_tool_round(
            f"call_{i}", "search" if i % 2 == 0 else "read_lines",
            {"keywords": "fictional"} if i % 2 == 0 else
            {"doc_id": "fictional", "start_line": i * 50, "end_line": i * 50 + 50},
            content,
        )
    return messages


def run(n_prior_tool_calls: int, pad_lines_per_call: int = 0) -> dict:
    resp = requests.post(f"{BASE_URL}/v1/chat/completions", json={
        "model": MODEL,
        "messages": build_messages(n_prior_tool_calls, pad_lines_per_call),
        "tools": TOOLS,
        "max_tokens": 2048,
    }, timeout=300)
    resp.raise_for_status()
    data = resp.json()
    message = data["choices"][0]["message"]
    content = message.get("content") or ""
    text = content.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.lower().startswith("json"):
            text = text[4:]
    try:
        payload = json.loads(text)
    except (TypeError, ValueError):
        payload = None
    return {
        "n_prior_tool_calls": n_prior_tool_calls,
        "prompt_tokens": data.get("usage", {}).get("prompt_tokens"),
        "finish_reason": message.get("finish_reason"),
        "made_tool_calls": bool(message.get("tool_calls")),
        "raw_content_head": content[:200],
        "parsed_ok": payload is not None,
        "schema_report": validate(payload) if isinstance(payload, dict) else None,
    }


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "threshold"
    if mode == "threshold":
        for n in [0, 6, 12, 13, 14, 17, 20]:
            result = run(n)
            print(f"=== prior_tool_calls={n} ===")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            print()
    elif mode == "longcontext":
        # Fixed at the real run's exact tool-call count (17); vary padding
        # to sweep prompt length from short to past the 16384-token
        # kv_cache_quantization_start threshold and beyond, toward the real
        # run's observed ~53k-55k prompt_tokens at rounds 5-6.
        for pad_lines in [0, 20, 60, 120, 200]:
            result = run(17, pad_lines_per_call=pad_lines)
            print(f"=== pad_lines_per_call={pad_lines} (n=17) ===")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            print()


if __name__ == "__main__":
    main()
