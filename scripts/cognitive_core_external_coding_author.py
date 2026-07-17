"""Freeze an externally configured, post-authored private coding domain.

The benchmark structure and allowed configuration ranges are fixed in this
script.  An independent frontier author chooses fictional names and semantic
variants; production code never sees those names.  The authoritative handbook
is rendered mechanically from the chosen configuration so prose/oracle drift is
impossible.  A second model reviews novelty and ambiguity before hash locking.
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


OUT = ROOT / "docs/runs/v323_external_coding_domain_20260710"
AUTHOR_MODEL = "anthropic/claude-sonnet-5"
REVIEWER_MODEL = "deepseek/deepseek-v4-pro"
PRIMITIVES = (
    "parity_shift", "indexed_filter", "chunk_rotate",
    "neighbor_delta", "stable_weave", "window_fold",
)


AUTHOR_PROMPT = r"""
You are an independent benchmark author configuring a fictional private Python
SDK after the evaluator has frozen its benchmark structure. Return ONLY one JSON
object with exactly these keys: domain_id, title, tokens, config.

- domain_id: invented lowercase snake_case, 2-4 words.
- title: invented proper-name SDK title, 2-4 words.
- tokens: an object with exactly these six keys:
  parity_shift, indexed_filter, chunk_rotate, neighbor_delta, stable_weave,
  window_fold. Each value is a different invented uppercase non-word of 5-9
  ASCII letters. Tokens must not resemble common programming/library terms.
- config: exactly this shape and allowed values:
  {
    "parity_shift": {
      "even_divisor": 2 or 3,
      "even_offset": one of -3,-1,1,3,
      "odd_multiplier": 2 or 3,
      "odd_offset": one of -3,-1,1,3
    },
    "indexed_filter": {
      "value_weight": 1 or 2,
      "index_weight": 1,2,or 3,
      "reject_remainder": 0,1,or 2
    },
    "chunk_rotate": {"direction":"left" or "right"},
    "neighbor_delta": {
      "direction":"current_minus_previous" or "previous_minus_current",
      "first_scale": -1 or 1
    },
    "stable_weave": {"first_group":"at_or_below" or "above"},
    "window_fold": {
      "mode":"sum" or "alternating_sum",
      "include_partial": true or false
    }
  }

Choose a non-obvious mixture rather than all first-listed values. Do not include
descriptions, Python, examples, prompts, tests, or commentary. Do not use any
name from Learning Factory, HumanEval, Varnholt, Brenwick, Quenlith, Neral,
Calyx, Zorren, Tovan, or Meridian.
"""


def _validate(authored: dict[str, Any]) -> dict[str, Any]:
    if set(authored) != {"domain_id", "title", "tokens", "config"}:
        raise ValueError("author object has unexpected keys")
    domain_id = authored["domain_id"]
    title = authored["title"]
    if not isinstance(domain_id, str) or not re.fullmatch(r"[a-z]+(?:_[a-z]+){1,3}", domain_id):
        raise ValueError("invalid fictional domain_id")
    if not isinstance(title, str) or not re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+){1,3}", title):
        raise ValueError("invalid fictional title")
    tokens = authored["tokens"]
    if not isinstance(tokens, dict) or set(tokens) != set(PRIMITIVES):
        raise ValueError("token map must cover every primitive exactly")
    if any(not isinstance(value, str) or not re.fullmatch(r"[A-Z]{5,9}", value)
           for value in tokens.values()):
        raise ValueError("operator tokens must be 5-9 uppercase letters")
    if len(set(tokens.values())) != len(tokens):
        raise ValueError("operator tokens must be unique")

    cfg = authored["config"]
    if not isinstance(cfg, dict) or set(cfg) != set(PRIMITIVES):
        raise ValueError("config must cover every primitive exactly")
    expected_keys = {
        "parity_shift": {"even_divisor", "even_offset", "odd_multiplier", "odd_offset"},
        "indexed_filter": {"value_weight", "index_weight", "reject_remainder"},
        "chunk_rotate": {"direction"},
        "neighbor_delta": {"direction", "first_scale"},
        "stable_weave": {"first_group"},
        "window_fold": {"mode", "include_partial"},
    }
    for key, fields in expected_keys.items():
        if not isinstance(cfg[key], dict) or set(cfg[key]) != fields:
            raise ValueError(f"invalid {key} config fields")
    p = cfg["parity_shift"]
    if p["even_divisor"] not in {2, 3} or p["odd_multiplier"] not in {2, 3}:
        raise ValueError("invalid parity multiplier/divisor")
    if p["even_offset"] not in {-3, -1, 1, 3} or p["odd_offset"] not in {-3, -1, 1, 3}:
        raise ValueError("invalid parity offsets")
    f = cfg["indexed_filter"]
    if f["value_weight"] not in {1, 2} or f["index_weight"] not in {1, 2, 3} \
            or f["reject_remainder"] not in {0, 1, 2}:
        raise ValueError("invalid indexed-filter config")
    if cfg["chunk_rotate"]["direction"] not in {"left", "right"}:
        raise ValueError("invalid rotation direction")
    d = cfg["neighbor_delta"]
    if d["direction"] not in {"current_minus_previous", "previous_minus_current"} \
            or d["first_scale"] not in {-1, 1}:
        raise ValueError("invalid delta config")
    if cfg["stable_weave"]["first_group"] not in {"at_or_below", "above"}:
        raise ValueError("invalid weave config")
    w = cfg["window_fold"]
    if w["mode"] not in {"sum", "alternating_sum"} or not isinstance(
            w["include_partial"], bool):
        raise ValueError("invalid window config")
    return authored


def _handbook(authored: dict[str, Any]) -> str:
    t = authored["tokens"]
    c = authored["config"]
    p, f, d, w = (c["parity_shift"], c["indexed_filter"],
                  c["neighbor_delta"], c["window_fold"])
    rotate = c["chunk_rotate"]["direction"]
    delta = ("current minus the immediately previous input value"
             if d["direction"] == "current_minus_previous"
             else "the immediately previous input value minus current")
    first = ("the at-or-below group" if c["stable_weave"]["first_group"] == "at_or_below"
             else "the above group")
    fold = ("ordinary sum" if w["mode"] == "sum"
            else "alternating sum beginning with plus, so [a,b,c] becomes a-b+c")
    partial = ("Emit a final result for every start position, including shorter trailing windows."
               if w["include_partial"] else
               "Emit full windows only; if the sequence is shorter than width, emit an empty list.")
    return (
        f"{authored['title']} Private Sequence SDK, revision 1. Operators run left to right "
        "on a fresh list of signed integers; every operator receives the output of the prior "
        "operator. Input lists are never mutated. Indexes are zero-based and Python integer "
        "floor division is used for negative values.\n\n"
        f"{t['parity_shift']}(boost): map every value independently. For even x return "
        f"x // {p['even_divisor']} + ({p['even_offset']}) + boost. For odd x return "
        f"x * {p['odd_multiplier']} + ({p['odd_offset']}) + boost.\n\n"
        f"{t['indexed_filter']}(modulus): inspect the current sequence before filtering. "
        f"Keep x at index i exactly when ({f['value_weight']}*abs(x) + "
        f"{f['index_weight']}*i) % modulus is not {f['reject_remainder']}.\n\n"
        f"{t['chunk_rotate']}(width): split into consecutive chunks of at most width and "
        f"rotate every non-empty chunk one place to the {rotate}; the short final chunk is "
        "rotated by the same rule and a one-item chunk is unchanged.\n\n"
        f"{t['neighbor_delta']}(bias): preserve length. The first result is "
        f"{d['first_scale']} times the first input plus bias. Every later result is {delta} "
        "plus bias. An empty input remains empty.\n\n"
        f"{t['stable_weave']}(pivot): form two stable queues, values at or below pivot and "
        f"values above pivot. Alternate one item from each queue beginning with {first}; when "
        "one queue empties, append the other queue in its original order.\n\n"
        f"{t['window_fold']}(width): use sliding windows beginning at successive indexes. "
        f"Each result is the {fold} of that window. {partial}\n\n"
        "A requested pipeline must be implemented as a standalone Python function named "
        "transform(values). Only Python built-ins are permitted."
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / "LOCK.sha256").exists():
        raise SystemExit("v323 coding packet is already frozen")
    response = _call(AUTHOR_MODEL, AUTHOR_PROMPT, max_tokens=2500,
                     reasoning_effort="low", temperature=0.8)
    (OUT / "author_response.json").write_text(
        json.dumps(response, indent=2, ensure_ascii=False) + "\n"
    )
    authored = _validate(_parse_json(response["content"]))
    packet = {
        "protocol": "external_private_coding_domain_v1",
        "created_before_local_model_load": True,
        "author_model": response.get("model_returned") or AUTHOR_MODEL,
        **authored,
        "handbook": _handbook(authored),
    }
    review_prompt = (
        "You are an independent benchmark reviewer. Inspect this fictional private-SDK "
        "packet for public/name collisions, ambiguous invented tokens, or a configuration "
        "that is malformed relative to the rendered handbook. The handbook was generated "
        "mechanically, so do not rewrite it. Return ONLY JSON: "
        '{"decision":"PASS"|"FAIL","issues":[short strings]}.\n\nPACKET:\n'
        + json.dumps(packet, ensure_ascii=False)
    )
    review = _call(REVIEWER_MODEL, review_prompt, max_tokens=1200,
                   reasoning_effort="low", temperature=0.1)
    (OUT / "reviewer_response.json").write_text(
        json.dumps(review, indent=2, ensure_ascii=False) + "\n"
    )
    reviewed = _parse_json(review["content"])
    if reviewed.get("decision") != "PASS" or reviewed.get("issues"):
        raise SystemExit(f"reviewer rejected coding domain: {reviewed}")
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
        "domain_id": payload["domain_id"], "title": payload["title"],
        "tokens": list(payload["tokens"].values()),
        "author_model": payload["author_model"],
        "reviewer_model": payload["reviewer_model"],
    }, indent=2), flush=True)


if __name__ == "__main__":
    main()
