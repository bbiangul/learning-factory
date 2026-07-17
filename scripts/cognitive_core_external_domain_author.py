"""Freeze externally authored, mechanically executable virgin-domain packets.

The local evaluation designer supplies only a domain-neutral schema.  One frontier
model invents three private domains; a different frontier model writes disjoint
held-out prompt templates and adversarial review notes.  Neither sees local-model
outputs.  The result is validated and hash-locked before any local model is loaded.

This script deliberately does *not* train or import the local LLM stack.  That
keeps the authoring/freeze event causally before baseline measurement and training.

Run:
  .venv/bin/python scripts/cognitive_core_external_domain_author.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.request
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/runs/v316_external_virgin_domains_20260710"
AUTHOR_MODEL = "anthropic/claude-sonnet-5"
REVIEWER_MODEL = "deepseek/deepseek-v4-pro"
ALLOWED_KINDS = ("classification", "numeric", "artifact")
ALLOWED_OPS = {
    "add", "sub", "mul", "div", "mod", "min", "max", "round", "abs",
    "and", "or", "not", "eq", "ne", "lt", "lte", "gt", "gte", "in",
    "is_prime", "if",
}


SCHEMA_TEXT = r"""
Return exactly one JSON object with key "domain" containing one domain object
of the requested kind.

Every domain object must contain:
  id: fictional lowercase snake_case identifier, not a known real domain
  title: a fictional proper-name domain title
  kind: classification | numeric | artifact
  source: a self-contained 150-350 word private handbook card defining every rule
  fields: 4-6 input field objects
  train_templates: exactly 6 materially different prompt templates

Each prompt template must use every field exactly by Python-style placeholders
such as {pressure}, and must mention the fictional title. It must NOT state the
rule, formula, expected label, or answer.

A field is one of:
  {"name":"x","type":"int","min":2,"max":90}
  {"name":"x","type":"float","min":0.5,"max":9.5,"decimals":1}
  {"name":"x","type":"bool"}
  {"name":"x","type":"enum","values":["a","b","c"]}

Expression language (JSON trees only):
  literal JSON scalars; {"field":"field_name"}; or
  {"op":"OP","args":[...]}. Allowed OP values are:
  add sub mul div mod min max round abs and or not eq ne lt lte gt gte in
  is_prime if. "if" has [condition, then, else]. "round" has [value, digits].
  "in" has [value, [literal, literal, ...]]. No code strings are allowed.

classification additionally contains:
  labels: exactly 2 distinct uppercase labels that are invented words
  oracle: expression that returns one of those labels and depends on >=3 fields
  answer_format: "VERDICT: <LABEL>"
Design the sampler ranges so both labels occur frequently (neither below 25%).

numeric additionally contains:
  oracle: numeric expression depending on >=4 fields, with at least two nested
          operations and one conditional; no division by a possibly zero value
  unit: short invented or engineering unit
  tolerance: positive number no larger than 0.05
  answer_format: "ANSWER: <number> <unit>"
The rule must require multi-step computation but stay in a practical magnitude.

artifact additionally contains:
  derived_fields: 3-5 objects {"name":"...","expr":EXPRESSION}; each expression
                  depends on inputs and may return string/number/bool
  contract: {
    "sections": exactly 5 required markdown section headings,
    "citations": exactly 2 invented source tags such as "[Veyra Card]",
    "json_key": an invented snake_case key,
    "json_fields": list of all input/derived names that must appear in one final
                   fenced JSON object's nested object under json_key,
    "render_template": a complete high-quality training answer using the five
                       headings, both citations, and placeholders for inputs and
                       derived fields; finish with the required fenced JSON.
  }
The artifact contract must test structured professional synthesis rather than
mere copying. Do not require external facts.

Across all three domains:
- invent names, terminology, rules, constants, labels, and source tags yourself;
- do not use Neral, Tovan, Zorren, Mirelith, Drosk, Meridian, legal, IT, finance,
  benefits, field operations, or any domain name mentioned in this request;
- do not use common textbook formulas or recognizable public standards;
- ensure the source prose exactly agrees with the executable oracle;
- never include held-out prompts, sampled cases, or local-model advice.
"""


def _author_prompt(kind: str) -> str:
    return (
        "You are an independent benchmark author. Invent one fictional private-work "
        f"domain of kind {kind!r} to test whether a small model can acquire new "
        "capability from teaching rather than retrieve public facts. Other authorship "
        "calls will create unrelated kinds. The benchmark runner has already fixed the "
        "schema below. Follow it exactly. Do not explain your choices and do not wrap "
        "the JSON in markdown.\n\n" + SCHEMA_TEXT
    )


def _key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if key:
        return key.strip()
    env = Path.home() / ".hermes/.env"
    if env.exists():
        match = re.search(r"^(?:OPENROUTER_API_KEY|OPENAI_API_KEY)=(\S+)",
                          env.read_text(), re.M)
        if match:
            return match.group(1)
    raise SystemExit("No configured OpenRouter teacher credential")


def _call(model: str, prompt: str, *, max_tokens: int = 8_000,
          reasoning_effort: str | None = None,
          temperature: float = 0.7) -> dict[str, Any]:
    request_body: dict[str, Any] = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "usage": {"include": True},
        "messages": [{"role": "user", "content": prompt}],
    }
    if reasoning_effort:
        request_body["reasoning"] = {"effort": reasoning_effort}
    body = json.dumps(request_body).encode()
    last: Exception | None = None
    for attempt in range(3):
        started = time.time()
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions",
                data=body,
                headers={"Authorization": f"Bearer {_key()}",
                         "Content-Type": "application/json"},
            )
            response = json.loads(urllib.request.urlopen(req, timeout=900).read())
            if not response.get("choices"):
                raise RuntimeError(f"OpenRouter error: {json.dumps(response)[:500]}")
            content = response["choices"][0]["message"].get("content") or ""
            if not content.strip():
                raise RuntimeError("empty model response")
            return {
                "model_requested": model,
                "model_returned": response.get("model"),
                "content": content,
                "usage": response.get("usage", {}),
                "latency_s": round(time.time() - started, 2),
            }
        except Exception as exc:  # noqa: BLE001 - bounded retry, then fail closed
            last = exc
            time.sleep(4 * (attempt + 1))
    raise RuntimeError(f"External author call failed for {model}: {last}")


def _parse_json(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, count=1)
        text = re.sub(r"\s*```$", "", text, count=1)
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            raise
        value = json.loads(text[start:end + 1])
    if not isinstance(value, dict):
        raise ValueError("top-level response must be an object")
    return value


def _field_names(domain: dict[str, Any]) -> set[str]:
    return {field["name"] for field in domain["fields"]}


def _walk_expr(expr: Any, fields: set[str], *, path: str) -> set[str]:
    if isinstance(expr, (str, int, float, bool)) or expr is None:
        return set()
    if isinstance(expr, list):
        used: set[str] = set()
        for index, child in enumerate(expr):
            used |= _walk_expr(child, fields, path=f"{path}[{index}]")
        return used
    if not isinstance(expr, dict):
        raise ValueError(f"{path}: invalid expression node {type(expr).__name__}")
    if set(expr) == {"field"}:
        name = expr["field"]
        if name not in fields:
            raise ValueError(f"{path}: unknown field {name!r}")
        return {name}
    if set(expr) != {"op", "args"} or expr["op"] not in ALLOWED_OPS:
        raise ValueError(f"{path}: invalid expression object {expr}")
    if not isinstance(expr["args"], list):
        raise ValueError(f"{path}: args must be a list")
    return _walk_expr(expr["args"], fields, path=f"{path}.args")


def _validate_fields(domain: dict[str, Any]) -> None:
    fields = domain.get("fields")
    if not isinstance(fields, list) or not 4 <= len(fields) <= 6:
        raise ValueError(f"{domain.get('id')}: expected 4-6 fields")
    names: list[str] = []
    for field in fields:
        if not isinstance(field, dict) or not re.fullmatch(r"[a-z][a-z0-9_]*", field.get("name", "")):
            raise ValueError(f"{domain.get('id')}: invalid field {field}")
        names.append(field["name"])
        kind = field.get("type")
        if kind in {"int", "float"}:
            if not isinstance(field.get("min"), (int, float)) or not isinstance(field.get("max"), (int, float)):
                raise ValueError(f"{domain.get('id')}.{field['name']}: missing numeric range")
            if field["min"] >= field["max"]:
                raise ValueError(f"{domain.get('id')}.{field['name']}: invalid numeric range")
        elif kind == "enum":
            values = field.get("values")
            if not isinstance(values, list) or len(values) < 3 or len(set(values)) != len(values):
                raise ValueError(f"{domain.get('id')}.{field['name']}: invalid enum")
        elif kind != "bool":
            raise ValueError(f"{domain.get('id')}.{field['name']}: invalid type {kind}")
    if len(set(names)) != len(names):
        raise ValueError(f"{domain.get('id')}: duplicate fields")


def _validate_templates(domain: dict[str, Any], key: str) -> None:
    templates = domain.get(key)
    if not isinstance(templates, list) or len(templates) != 6 or len(set(templates)) != 6:
        raise ValueError(f"{domain['id']}: {key} must contain six unique templates")
    expected = _field_names(domain)
    title_token = domain["title"].split()[0].lower()
    for index, template in enumerate(templates):
        found = set(re.findall(r"\{([a-z][a-z0-9_]*)\}", template))
        if found != expected:
            raise ValueError(f"{domain['id']}.{key}[{index}] placeholders {found} != {expected}")
        if title_token not in template.lower():
            raise ValueError(f"{domain['id']}.{key}[{index}] does not mention title")


def validate_domains(payload: dict[str, Any], *, template_key: str = "train_templates") -> list[dict[str, Any]]:
    domains = payload.get("domains")
    if not isinstance(domains, list) or len(domains) != 3:
        raise ValueError("expected exactly three domains")
    if sorted(d.get("kind") for d in domains) != sorted(ALLOWED_KINDS):
        raise ValueError("expected exactly one domain of each kind")
    ids: set[str] = set()
    for domain in domains:
        did = domain.get("id", "")
        if not re.fullmatch(r"[a-z][a-z0-9_]*", did) or did in ids:
            raise ValueError(f"invalid or duplicate domain id {did!r}")
        ids.add(did)
        if not isinstance(domain.get("title"), str) or not isinstance(domain.get("source"), str):
            raise ValueError(f"{did}: missing title/source")
        if len(domain["source"].split()) < 100:
            raise ValueError(f"{did}: source is too short")
        _validate_fields(domain)
        _validate_templates(domain, template_key)
        fields = _field_names(domain)
        if domain["kind"] == "classification":
            labels = domain.get("labels")
            if not isinstance(labels, list) or len(labels) != 2 or len(set(labels)) != 2:
                raise ValueError(f"{did}: invalid labels")
            used = _walk_expr(domain.get("oracle"), fields, path=f"{did}.oracle")
            if len(used) < 3:
                raise ValueError(f"{did}: oracle depends on fewer than three fields")
        elif domain["kind"] == "numeric":
            used = _walk_expr(domain.get("oracle"), fields, path=f"{did}.oracle")
            if len(used) < 4:
                raise ValueError(f"{did}: oracle depends on fewer than four fields")
            if not isinstance(domain.get("tolerance"), (int, float)) or not 0 < domain["tolerance"] <= 0.05:
                raise ValueError(f"{did}: invalid tolerance")
        else:
            derived = domain.get("derived_fields")
            contract = domain.get("contract")
            if not isinstance(derived, list) or not 3 <= len(derived) <= 5:
                raise ValueError(f"{did}: invalid derived_fields")
            derived_names: set[str] = set()
            for item in derived:
                name = item.get("name", "")
                if not re.fullmatch(r"[a-z][a-z0-9_]*", name) or name in fields | derived_names:
                    raise ValueError(f"{did}: invalid derived name {name!r}")
                if not _walk_expr(item.get("expr"), fields, path=f"{did}.derived.{name}"):
                    raise ValueError(f"{did}.{name}: derived expression uses no input")
                derived_names.add(name)
            if not isinstance(contract, dict) or len(contract.get("sections", [])) != 5:
                raise ValueError(f"{did}: invalid contract sections")
            if len(contract.get("citations", [])) != 2:
                raise ValueError(f"{did}: invalid contract citations")
            allowed_json = fields | derived_names
            if set(contract.get("json_fields", [])) != allowed_json:
                raise ValueError(f"{did}: json_fields must equal inputs plus derived fields")
            rendered_placeholders = set(re.findall(
                r"\{([a-z][a-z0-9_]*)\}", contract.get("render_template", "")
            ))
            if not allowed_json <= rendered_placeholders:
                raise ValueError(f"{did}: render_template omits fields {allowed_json - rendered_placeholders}")
    return domains


def _review_prompt(domain: dict[str, Any], author_hash: str) -> str:
    compact = json.dumps({"domain": domain}, ensure_ascii=False, separators=(",", ":"))
    return f"""You are the independent adversarial benchmark reviewer. The domain
author's locked specification hash is {author_hash}. You may not change its sources,
fields, rules, or contracts. Inspect this one domain for contradictions or shortcuts.
Then write six HELD-OUT prompt templates. These templates must be materially
different from all training templates, use every exact field placeholder once or
more, mention the exact fictional title, and reveal no rule, formula, expected
answer, or label. At least two per domain should be counterfactual/edge-oriented in
wording, without fixing concrete values. Never include sampled cases.

Return only JSON:
{{"author_spec_sha256":"{author_hash}","decision":"PASS" or "FAIL",
  "domain_id":"{domain['id']}","issues":[strings],
  "holdout_templates":[six strings]}}
Use FAIL for any source/oracle contradiction, invalid executable semantics, answer
leakage, or obvious majority shortcut. A FAIL will stop the experiment.

LOCKED SPECIFICATION:
{compact}
"""


def _validate_review(review: dict[str, Any], domain: dict[str, Any], author_hash: str) -> None:
    if review.get("author_spec_sha256") != author_hash:
        raise ValueError("reviewer did not bind its output to the author hash")
    if review.get("decision") != "PASS":
        raise ValueError(f"reviewer rejected author packet: {review.get('issues')}")
    if review.get("domain_id") != domain["id"]:
        raise ValueError("review domain id does not match author packet")
    candidate = dict(domain)
    candidate["holdout_templates"] = review.get("holdout_templates")
    _validate_templates(candidate, "holdout_templates")
    train = {re.sub(r"\s+", " ", x.lower()).strip() for x in domain["train_templates"]}
    held = {re.sub(r"\s+", " ", x.lower()).strip() for x in candidate["holdout_templates"]}
    if train & held:
        raise ValueError(f"{domain['id']}: train/holdout template collision")


def _sha(value: Any) -> str:
    data = json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sentinel = OUT / "LOCK.sha256"
    if sentinel.exists():
        raise SystemExit(f"Packet already frozen at {OUT}; refusing to overwrite")

    author_responses = []
    authored_domains = []
    for kind in ALLOWED_KINDS:
        response_path = OUT / f"author_response_{kind}.json"
        if response_path.exists():
            print(f"author reuse ({kind}): {response_path.name}", flush=True)
            response = json.loads(response_path.read_text())
        else:
            print(f"author call ({kind}): {AUTHOR_MODEL}", flush=True)
            response = _call(AUTHOR_MODEL, _author_prompt(kind))
            response_path.write_text(
                json.dumps(response, indent=2, ensure_ascii=False) + "\n"
            )
        author_responses.append(response)
        payload = _parse_json(response["content"])
        domain = payload.get("domain")
        if not isinstance(domain, dict) or domain.get("kind") != kind:
            raise ValueError(f"author response did not contain requested {kind} domain")
        authored_domains.append(domain)
    domains = validate_domains({"domains": authored_domains})
    author_spec = {"domains": domains}
    author_hash = _sha(author_spec)
    (OUT / "author_spec.json").write_text(
        json.dumps(author_spec, indent=2, ensure_ascii=False) + "\n"
    )

    reviewer_responses = []
    reviews = []
    for domain in domains:
        response_path = OUT / f"reviewer_response_{domain['id']}.json"
        if response_path.exists():
            print(f"reviewer reuse ({domain['id']}): {response_path.name}", flush=True)
            reviewer_response = json.loads(response_path.read_text())
        else:
            print(f"reviewer call ({domain['id']}): {REVIEWER_MODEL}", flush=True)
            reviewer_response = _call(
                REVIEWER_MODEL, _review_prompt(domain, author_hash), reasoning_effort="low"
            )
            response_path.write_text(
                json.dumps(reviewer_response, indent=2, ensure_ascii=False) + "\n"
            )
        reviewer_responses.append(reviewer_response)
        review = _parse_json(reviewer_response["content"])
        _validate_review(review, domain, author_hash)
        reviews.append(review)

    packet_domains = []
    for domain in domains:
        item = dict(domain)
        review = next(r for r in reviews if r["domain_id"] == domain["id"])
        item["holdout_templates"] = review["holdout_templates"]
        packet_domains.append(item)
    packet = {
        "protocol": "external_virgin_domains_v1",
        "created_before_local_model_load": True,
        "author_models": sorted({r["model_returned"] or AUTHOR_MODEL for r in author_responses}),
        "reviewer_models": sorted({r["model_returned"] or REVIEWER_MODEL
                                    for r in reviewer_responses}),
        "author_spec_sha256": author_hash,
        "review_issues": {r["domain_id"]: r.get("issues", []) for r in reviews},
        "domains": packet_domains,
    }
    packet_hash = _sha(packet)
    (OUT / "packet_locked.json").write_text(
        json.dumps(packet, indent=2, ensure_ascii=False) + "\n"
    )
    (OUT / "provenance.json").write_text(json.dumps({
        "author": [
            {"kind": kind, **{k: response.get(k) for k in
             ("model_requested", "model_returned", "usage", "latency_s")}}
            for kind, response in zip(ALLOWED_KINDS, author_responses)
        ],
        "reviewer": [
            {"domain_id": domain["id"], **{k: response.get(k) for k in
             ("model_requested", "model_returned", "usage", "latency_s")}}
            for domain, response in zip(domains, reviewer_responses)
        ],
        "author_spec_sha256": author_hash,
        "packet_sha256": packet_hash,
        "review_decision": {r["domain_id"]: r["decision"] for r in reviews},
        "review_issues": {r["domain_id"]: r.get("issues", []) for r in reviews},
    }, indent=2) + "\n")
    sentinel.write_text(packet_hash + "\n")
    print(json.dumps({
        "status": "frozen",
        "packet_sha256": packet_hash,
        "domain_ids": [d["id"] for d in packet_domains],
        "kinds": [d["kind"] for d in packet_domains],
        "author_models": packet["author_models"],
        "reviewer_models": packet["reviewer_models"],
    }, indent=2), flush=True)


if __name__ == "__main__":
    main()
