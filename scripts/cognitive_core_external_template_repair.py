"""Pre-model semantic repair of v316 held-out prompt templates.

The first external reviewer checked the JSON schema but missed narrative claims
that can contradict arbitrary sampled values (for example, saying a sensor is at
a threshold or that a logged flag should be inverted).  Preserve that packet and
its lock; use a third model to replace *all* held-out templates under a stricter
no-extra-facts contract.  No local model is imported or run here.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import (  # noqa: E402
    OUT, _call, _parse_json, _sha, _validate_templates,
)


AUDITOR_MODEL = "google/gemini-2.5-pro"
BASE_PACKET = OUT / "packet_locked.json"
BASE_LOCK = OUT / "LOCK.sha256"
AMENDMENT = OUT / "template_amendment_locked.json"
AMENDMENT_LOCK = OUT / "AMENDMENT_LOCK.sha256"
EFFECTIVE_LOCK = OUT / "EFFECTIVE_PACKET_LOCK.sha256"

# These phrases are not intrinsically bad English.  They are forbidden in this
# generator because a template is paired with arbitrary values; they can assert a
# relation that the sampled values do not actually satisfy.
BANNED_FACTUAL_FRAGMENTS = (
    "exactly at", "just above", "just below", "near the", "at the boundary",
    "at the operational", "at extreme", "at the lower", "at the upper",
    "opposite position", "actually stuck", "understatement", "overstatement",
    "true core", "corrected value", "all but one", "safe, but", "would be stable",
    "dominant concern", "alert level", "caution point", "structural minimum",
    "verge of", "aging out",
)


def _verify_base() -> tuple[dict[str, Any], str]:
    packet = json.loads(BASE_PACKET.read_text())
    digest = _sha(packet)
    expected = BASE_LOCK.read_text().strip()
    if digest != expected:
        raise SystemExit(f"base packet lock violation: {digest} != {expected}")
    if not packet.get("created_before_local_model_load"):
        raise SystemExit("base packet lacks pre-model provenance")
    return packet, digest


def _prompt(domain: dict[str, Any], base_hash: str) -> str:
    fields = [item["name"] for item in domain["fields"]]
    return f"""You are a third independent benchmark auditor repairing prompt-only
measurement noise before any evaluated model is loaded. The immutable base packet
hash is {base_hash}. Review the old held-out templates below, then replace ALL six.

Rules for each replacement:
- mention the exact title {domain['title']!r};
- contain every exact placeholder {fields!r} at least once, unchanged;
- contain no concrete sampled values;
- state only that the listed placeholders are the recorded input values and ask for
  the {domain['kind']} deliverable;
- do not claim any value is high/low/safe/risky/borderline/near a threshold, do not
  invert or correct a value, and do not add a hypothetical fact;
- do not reveal or paraphrase a rule, formula, label, derived value, required
  section, citation, or answer format;
- differ materially in wording and layout from the training and old templates.

Return only JSON:
{{"base_packet_sha256":"{base_hash}","domain_id":"{domain['id']}",
  "decision":"PASS","issues_found":[strings],
  "replacement_holdout_templates":[six strings]}}
Use decision FAIL if clean replacements cannot be written.

DOMAIN KIND: {domain['kind']}
TRAIN TEMPLATES:
{json.dumps(domain['train_templates'], ensure_ascii=False)}
OLD HELD-OUT TEMPLATES:
{json.dumps(domain['holdout_templates'], ensure_ascii=False)}
"""


def _validate(result: dict[str, Any], domain: dict[str, Any], base_hash: str) -> list[str]:
    if result.get("base_packet_sha256") != base_hash:
        raise ValueError("auditor did not bind response to base packet")
    if result.get("domain_id") != domain["id"]:
        raise ValueError("auditor returned the wrong domain id")
    if result.get("decision") != "PASS":
        raise ValueError(f"auditor rejected repair: {result.get('issues_found')}")
    candidate = dict(domain)
    candidate["replacement_holdout_templates"] = result.get("replacement_holdout_templates")
    _validate_templates(candidate, "replacement_holdout_templates")
    train = {re.sub(r"\s+", " ", value.lower()).strip()
             for value in domain["train_templates"]}
    replacements = candidate["replacement_holdout_templates"]
    normalized = {re.sub(r"\s+", " ", value.lower()).strip() for value in replacements}
    if train & normalized:
        raise ValueError(f"{domain['id']}: replacement collides with training template")
    for index, template in enumerate(replacements):
        low = template.lower()
        bad = [phrase for phrase in BANNED_FACTUAL_FRAGMENTS if phrase in low]
        if bad:
            raise ValueError(f"{domain['id']} replacement {index} has semantic claim {bad}")
    return replacements


def main() -> None:
    if AMENDMENT_LOCK.exists():
        raise SystemExit(f"Template amendment already frozen at {AMENDMENT}")
    packet, base_hash = _verify_base()
    results = []
    responses = []
    for domain in packet["domains"]:
        path = OUT / f"semantic_auditor_response_{domain['id']}.json"
        if path.exists():
            print(f"auditor reuse ({domain['id']}): {path.name}", flush=True)
            response = json.loads(path.read_text())
        else:
            print(f"auditor call ({domain['id']}): {AUDITOR_MODEL}", flush=True)
            response = _call(AUDITOR_MODEL, _prompt(domain, base_hash),
                             max_tokens=5_000, reasoning_effort="low")
            path.write_text(json.dumps(response, indent=2, ensure_ascii=False) + "\n")
        parsed = _parse_json(response["content"])
        replacements = _validate(parsed, domain, base_hash)
        responses.append(response)
        results.append({
            "domain_id": domain["id"],
            "issues_found": parsed.get("issues_found", []),
            "replacement_holdout_templates": replacements,
        })

    amendment = {
        "protocol": "external_virgin_template_semantic_repair_v1",
        "created_before_local_model_load": True,
        "base_packet_sha256": base_hash,
        "reason": (
            "The first reviewer allowed narrative threshold/correction claims that could "
            "contradict arbitrary sampled field values; replace all held-out templates."
        ),
        "supersedes": "domains[].holdout_templates",
        "auditor_models": sorted({r.get("model_returned") or AUDITOR_MODEL for r in responses}),
        "domains": results,
        "provenance": [
            {"domain_id": domain["id"], **{key: response.get(key) for key in
             ("model_requested", "model_returned", "usage", "latency_s")}}
            for domain, response in zip(packet["domains"], responses)
        ],
    }
    amendment_hash = _sha(amendment)
    effective_hash = _sha({
        "base_packet_sha256": base_hash,
        "template_amendment_sha256": amendment_hash,
    })
    AMENDMENT.write_text(json.dumps(amendment, indent=2, ensure_ascii=False) + "\n")
    AMENDMENT_LOCK.write_text(amendment_hash + "\n")
    EFFECTIVE_LOCK.write_text(effective_hash + "\n")
    print(json.dumps({
        "status": "frozen",
        "base_packet_sha256": base_hash,
        "template_amendment_sha256": amendment_hash,
        "effective_eval_packet_sha256": effective_hash,
        "domain_ids": [item["domain_id"] for item in results],
        "auditor_models": amendment["auditor_models"],
    }, indent=2), flush=True)


if __name__ == "__main__":
    main()
