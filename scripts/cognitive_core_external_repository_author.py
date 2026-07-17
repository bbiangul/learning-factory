"""Freeze a post-authored fictional multi-file Python repository.

An independent model chooses only names and bounded semantic variants. The
repository source is rendered mechanically from that configuration, and a
second model reviews novelty/consistency before anything is shown to the local
cognitive core.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _call, _parse_json, _sha  # noqa: E402


OUT = ROOT / "docs/runs/v331_external_repository_20260710"
AUTHOR_MODEL = "anthropic/claude-sonnet-5"
REVIEWER_MODEL = "deepseek/deepseek-v4-pro"
OPERATORS = ("parity_map", "indexed_keep", "pair_fold", "chunk_rotate", "stable_split")


AUTHOR_PROMPT = r"""
You are independently naming and configuring a fictional private Python
repository after its benchmark mechanics were frozen. Return ONLY one JSON
object with exactly: project_id, title, package, tokens, config.

- project_id: invented lowercase snake_case, 2-4 words.
- title: invented 2-4 word proper-name project title.
- package: one invented lowercase ASCII non-word, 6-10 letters; it must not be
  a common Python/package/programming word.
- tokens: exactly parity_map, indexed_keep, pair_fold, chunk_rotate,
  stable_split. Values are five different invented uppercase ASCII non-words,
  5-9 letters each, with no resemblance to common APIs.
- config has exactly this shape and value space:
  {
    "parity_map": {
      "even_multiplier": 2 or 3,
      "odd_offset": one of -3,-1,1,3
    },
    "indexed_keep": {
      "value_weight": 1 or 2,
      "index_weight": 1,2,or 3,
      "reject_remainder": 0,1,or 2
    },
    "pair_fold": {"direction":"left_minus_right" or "right_minus_left"},
    "chunk_rotate": {"direction":"left" or "right"},
    "stable_split": {"first_group":"at_or_below" or "above"}
  }

Choose a non-obvious mixture, not all first-listed values. Do not include code,
tests, explanations, examples, prompts, or commentary. Do not use or resemble
Learning Factory, Ashvane, QUBRAXEN, FYNTOKAL, VESKIROP, MOZWALTH, HIBRENZO,
CLOVANTIX, drift_lattice_forge, Varnholt, Brenwick, Neral, Meridian, HumanEval,
or SWE-bench. Every operator token must be at most 9 letters; count them.
"""


def _validate(payload: dict[str, Any]) -> dict[str, Any]:
    if set(payload) != {"project_id", "title", "package", "tokens", "config"}:
        raise ValueError("unexpected author keys")
    if not re.fullmatch(r"[a-z]+(?:_[a-z]+){1,3}", str(payload["project_id"])):
        raise ValueError("invalid project_id")
    if str(payload["project_id"]) == "drift_lattice_forge":
        raise ValueError("project_id collides with the prior private coding domain")
    if not re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+){1,3}", str(payload["title"])):
        raise ValueError("invalid title")
    if not re.fullmatch(r"[a-z]{6,10}", str(payload["package"])):
        raise ValueError("invalid package")
    tokens = payload["tokens"]
    if not isinstance(tokens, dict) or set(tokens) != set(OPERATORS):
        raise ValueError("token map mismatch")
    if len(set(tokens.values())) != len(OPERATORS) or any(
            not isinstance(value, str) or not re.fullmatch(r"[A-Z]{5,9}", value)
            for value in tokens.values()):
        raise ValueError("invalid operator tokens")
    cfg = payload["config"]
    if not isinstance(cfg, dict) or set(cfg) != set(OPERATORS):
        raise ValueError("config map mismatch")
    expected = {
        "parity_map": {"even_multiplier", "odd_offset"},
        "indexed_keep": {"value_weight", "index_weight", "reject_remainder"},
        "pair_fold": {"direction"}, "chunk_rotate": {"direction"},
        "stable_split": {"first_group"},
    }
    if any(not isinstance(cfg[key], dict) or set(cfg[key]) != fields
           for key, fields in expected.items()):
        raise ValueError("config fields mismatch")
    if cfg["parity_map"]["even_multiplier"] not in {2, 3} \
            or cfg["parity_map"]["odd_offset"] not in {-3, -1, 1, 3}:
        raise ValueError("invalid parity_map config")
    keep = cfg["indexed_keep"]
    if keep["value_weight"] not in {1, 2} or keep["index_weight"] not in {1, 2, 3} \
            or keep["reject_remainder"] not in {0, 1, 2}:
        raise ValueError("invalid indexed_keep config")
    if cfg["pair_fold"]["direction"] not in {"left_minus_right", "right_minus_left"}:
        raise ValueError("invalid pair_fold config")
    if cfg["chunk_rotate"]["direction"] not in {"left", "right"}:
        raise ValueError("invalid chunk_rotate config")
    if cfg["stable_split"]["first_group"] not in {"at_or_below", "above"}:
        raise ValueError("invalid stable_split config")
    return payload


def _repository(payload: dict[str, Any]) -> dict[str, str]:
    package = payload["package"]
    tokens = {key: value.casefold() for key, value in payload["tokens"].items()}
    cfg = payload["config"]
    pair_expr = "left - right + bias" if cfg["pair_fold"]["direction"] == "left_minus_right" \
        else "right - left + bias"
    rotate_expr = "chunk[1:] + chunk[:1]" \
        if cfg["chunk_rotate"]["direction"] == "left" else "chunk[-1:] + chunk[:-1]"
    split_expr = "low + high" if cfg["stable_split"]["first_group"] == "at_or_below" \
        else "high + low"
    primitives = f'''"""Private sequence primitives for {payload["title"]}."""


def {tokens["parity_map"]}(values, bias):
    return [
        value * {cfg["parity_map"]["even_multiplier"]} + bias
        if value % 2 == 0 else value + ({cfg["parity_map"]["odd_offset"]}) + bias
        for value in values
    ]


def {tokens["indexed_keep"]}(values, modulus):
    return [
        value for index, value in enumerate(values)
        if ({cfg["indexed_keep"]["value_weight"]} * abs(value)
            + {cfg["indexed_keep"]["index_weight"]} * index) % modulus
        != {cfg["indexed_keep"]["reject_remainder"]}
    ]


def {tokens["pair_fold"]}(values, bias):
    result = []
    for index in range(0, len(values), 2):
        left = values[index]
        if index + 1 >= len(values):
            result.append(left + bias)
        else:
            right = values[index + 1]
            result.append({pair_expr})
    return result


def {tokens["chunk_rotate"]}(values, width):
    result = []
    for index in range(0, len(values), width):
        chunk = list(values[index:index + width])
        result.extend({rotate_expr} if chunk else [])
    return result


def {tokens["stable_split"]}(values, pivot):
    low = [value for value in values if value <= pivot]
    high = [value for value in values if value > pivot]
    return {split_expr}
'''
    policy = f'''"""Named project policies. Feature work adds wrappers here."""

from .primitives import (
    {tokens["chunk_rotate"]},
    {tokens["indexed_keep"]},
    {tokens["pair_fold"]},
    {tokens["parity_map"]},
    {tokens["stable_split"]},
)


def identity_policy(values):
    return list(values)
'''
    service = '''"""Public service endpoints. Feature work adds endpoints here."""

from .policy import identity_policy


def identity(values):
    result = identity_policy(values)
    return {"endpoint": "identity", "values": result, "count": len(result)}
'''
    return {
        f"{package}/__init__.py": "\n",
        f"{package}/primitives.py": primitives,
        f"{package}/policy.py": policy,
        f"{package}/service.py": service,
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / "LOCK.sha256").exists():
        raise SystemExit("v331 repository packet is already frozen")
    response = _call(AUTHOR_MODEL, AUTHOR_PROMPT, max_tokens=2200,
                     reasoning_effort="low", temperature=0.8)
    attempts = len(list(OUT.glob("author_response*.json")))
    author_path = OUT / ("author_response.json" if attempts == 0
                         else f"author_response_attempt{attempts + 1}.json")
    author_path.write_text(
        json.dumps(response, indent=2, ensure_ascii=False) + "\n"
    )
    authored = _validate(_parse_json(response["content"]))
    packet = {
        "protocol": "external_private_repository_v1",
        "created_before_local_model_load": True,
        "author_model": response.get("model_returned") or AUTHOR_MODEL,
        **authored,
        "repository": _repository(authored),
    }
    review_prompt = (
        "Independently review this fictional Python repository packet. Check that names are "
        "novel/non-public, token names are unambiguous, all five configured semantics are "
        "implemented consistently in the mechanically rendered source, imports resolve, and "
        "the code is pure/bounded. Return ONLY JSON: "
        '{"decision":"PASS"|"FAIL","issues":[short strings]}.\n\nPACKET:\n'
        + json.dumps(packet, ensure_ascii=False)
    )
    review = _call(REVIEWER_MODEL, review_prompt, max_tokens=1400,
                   reasoning_effort="low", temperature=0.1)
    review_attempts = len(list(OUT.glob("reviewer_response*.json")))
    reviewer_path = OUT / ("reviewer_response.json" if review_attempts == 0
                           else f"reviewer_response_attempt{review_attempts + 1}.json")
    reviewer_path.write_text(
        json.dumps(review, indent=2, ensure_ascii=False) + "\n"
    )
    reviewed = _parse_json(review["content"])
    if reviewed.get("decision") != "PASS" or reviewed.get("issues"):
        raise SystemExit(f"reviewer rejected repository packet: {reviewed}")
    payload = {
        **packet,
        "reviewer_model": review.get("model_returned") or REVIEWER_MODEL,
        "review": reviewed,
    }
    digest = _sha(payload)
    (OUT / "packet_locked.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    )
    (OUT / "LOCK.sha256").write_text(digest + "\n")
    (OUT / "provenance.json").write_text(json.dumps({
        "packet_sha256": digest,
        "author": {key: response.get(key) for key in
                   ("model_requested", "model_returned", "usage", "latency_s")},
        "reviewer": {key: review.get(key) for key in
                     ("model_requested", "model_returned", "usage", "latency_s")},
    }, indent=2) + "\n")
    print(json.dumps({
        "status": "frozen", "packet_sha256": digest,
        "project_id": payload["project_id"], "title": payload["title"],
        "package": payload["package"], "tokens": list(payload["tokens"].values()),
        "author_model": payload["author_model"],
        "reviewer_model": payload["reviewer_model"],
    }, indent=2), flush=True)


if __name__ == "__main__":
    main()
