"""Real GovMachine EditalSimpleSchema, transcribed verbatim (field names and
types only, no prose) from
govmachine/goreason/agentic/edital_extraction.go:EditalSimpleSchema.

Evaluation-only artifact: field NAMES and TYPES are the API contract we test
candidates against, not extracted document content. Kept out of any training
corpus per the standing "zero GovMachine/editais content in training" rule.
"""
from __future__ import annotations

# type in {"string", "boolean", "array", "object"}
FIELDS = {
    "numero_edital": "string",
    "orgao_licitante": "string",
    "modalidade": "string",
    "tipo_julgamento": "string",
    "lei_aplicavel": "string",
    "regulamento_interno_orgao": "string",
    "tipo_sessao": "string",
    "local_sessao_presencial": "string",
    "sistema_compras": "string",
    "sistema_compras_url": "string",
    "uasg_code": "string",
    "data_abertura": "string",
    "prazo_proposta": "string",
    "prazo_impugnacao": "string",
    "prazo_esclarecimento": "string",
    "valor_estimado": "string",
    "is_srp": "boolean",
    "modo_adjudicacao": "string",
    "lotes": "array",
    "baseline_salarial_declarado": "object",
    "perfis_canonicos": "array",
    "objeto_resumido": "string",
    "segmento": "string",
    "locais_entrega": "array",
    "entrega_unico_local": "boolean",
    "tipo_entrega": "string",
    "abrangencia_geografica": "string",
    "exclusivo_me_epp": "boolean",
    "consorcio_permitido": "boolean",
    "restricoes_participacao": "array",
    "certificacoes_exigidas": "array",
    "atestado_capacidade_exigido": "boolean",
    "visita_tecnica_obrigatoria": "boolean",
    "patrimonio_liquido_minimo": "string",
    "indices_financeiros": "array",
    "sicaf_obrigatorio": "boolean",
    "vigencia_contrato": "string",
    "modo_disputa": "string",
    "regime_contratacao": "string",
    "garantia_contratual": "string",
    "estrutura_disputa": "string",
    "habilitacao_tecnica_resumo": "string",
    "pontos_de_atencao": "array",
    "fontes": "object",
}

# fontes is explicitly scoped to exactly these 5 keys, each a literal
# verbatim excerpt (not a synthesized/normalized value).
FONTES_ALLOWED_KEYS = {
    "vigencia_contrato",
    "garantia_contratual",
    "valor_estimado",
    "estrutura_disputa",
    "habilitacao_tecnica_resumo",
}

# 44 schema-defined fields; a fully conformant response (e.g. v14's) also
# carries "was_able_to_answer" and "additional_details" (not schema fields,
# always allowed) for 46 top-level keys total.
assert len(FIELDS) == 44, len(FIELDS)

_PY_TYPE = {
    "string": str,
    "boolean": bool,
    "array": list,
    "object": dict,
}


def validate(payload: dict) -> dict:
    """Score a SIMPLE result payload against the real schema shape.

    Returns a report dict; does not touch field VALUES/correctness, only
    structural conformance (presence, placement, type, fontes scope).
    """
    top_keys = set(payload.keys())
    required = set(FIELDS.keys())

    present = top_keys & required
    missing = required - top_keys
    unexpected_top = top_keys - required - {"was_able_to_answer", "additional_details"}

    type_mismatches = []
    for k in present:
        expected = _PY_TYPE[FIELDS[k]]
        v = payload[k]
        if expected is bool and isinstance(v, bool):
            continue
        if not isinstance(v, expected) and v is not None:
            type_mismatches.append((k, FIELDS[k], type(v).__name__))

    fontes = payload.get("fontes")
    fontes_report = {"present": isinstance(fontes, dict)}
    if isinstance(fontes, dict):
        fontes_keys = set(fontes.keys())
        fontes_report["extra_keys"] = sorted(fontes_keys - FONTES_ALLOWED_KEYS)
        fontes_report["missing_keys"] = sorted(FONTES_ALLOWED_KEYS - fontes_keys)
        # fields that belong at top level but ONLY appear inside fontes
        fontes_report["orphaned_in_fontes_only"] = sorted(
            k for k in fontes_keys if k in required and k not in top_keys
        )

    # internal contradiction: same field present at both top level and in
    # fontes with materially different values (best-effort string compare)
    contradictions = []
    if isinstance(fontes, dict):
        for k in FONTES_ALLOWED_KEYS & top_keys & set(fontes.keys()):
            top_v = payload.get(k)
            fontes_v = fontes.get(k)
            if isinstance(top_v, str) and isinstance(fontes_v, str):
                if ("não encontrado" in fontes_v.lower()) != ("não encontrado" in str(top_v).lower()):
                    contradictions.append(k)

    completeness = len(present) / len(required)

    return {
        "required_count": len(required),
        "present_count": len(present),
        "completeness": round(completeness, 4),
        "missing_top_level": sorted(missing),
        "unexpected_top_level_keys": sorted(unexpected_top),
        "type_mismatches": type_mismatches,
        "fontes": fontes_report,
        "contradictions_top_vs_fontes": contradictions,
    }
