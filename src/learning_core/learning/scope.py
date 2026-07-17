"""Domain-neutral epistemic scope guard for explicitly named policies/formulas.

Small adapters can learn a decision policy while over-applying it to similarly
shaped requests.  The controller therefore checks a narrow, auditable case:
when a request explicitly names a proper-noun rule/policy/procedure/formula, that name
must occur in learned material or be defined inline.  This guard knows no
domain names and supplies no answer; it only refuses an absent definition.
"""
from __future__ import annotations

import re
from collections.abc import Iterable


_NAMED_POLICY = re.compile(
    r"\b([A-Z][A-Za-z0-9_-]{2,40})\s+"
    r"(?:rule|policy|procedure|standard|playbook|formula|index|calculation)\b"
)
_KIND = r"(?:rule|policy|procedure|standard|playbook|formula|index|calculation)"
_INLINE_DEFINITION_SIGNALS = re.compile(
    r"\b(?:compute|means|defined|definition\s*:|replaces?|requires?|equals?|if\b|when\b)",
    re.I,
)


def named_policy_references(text: str) -> tuple[str, ...]:
    """Return unique proper-noun policy names explicitly referenced in text.

    Proper-noun casing keeps ordinary phrases such as "return policy" or
    "company standard" out of this high-precision safety path.
    """
    out, seen = [], set()
    for match in _NAMED_POLICY.finditer(text or ""):
        name = match.group(1)
        key = name.casefold()
        if key not in seen:
            seen.add(key)
            out.append(name)
    return tuple(out)


def _defined_inline(text: str, name: str) -> bool:
    for match in re.finditer(
        rf"\b{re.escape(name)}\s+{_KIND}\b",
        text or "",
        re.I,
    ):
        tail = (text or "")[match.end(): match.end() + 320]
        # "definition has not been supplied" is explicitly non-defining.
        if re.search(r"definition\s+(?:has\s+)?not\s+been\s+supplied|undefined", tail, re.I):
            continue
        if ":" in tail[:80] or _INLINE_DEFINITION_SIGNALS.search(tail):
            return True
    return False


def _known_in_material(name: str, materials: Iterable[str]) -> bool:
    pattern = re.compile(
        rf"\b{re.escape(name)}\s+{_KIND}\b",
        re.I,
    )
    return any(pattern.search(str(material or "")) for material in materials)


def assess_named_policy_scope(question: str, learned_materials: Iterable[str]) -> dict:
    """Classify explicitly named policies as known, inline-defined, or unknown."""
    references = named_policy_references(question)
    materials = tuple(str(item) for item in learned_materials)
    known, inline, unknown = [], [], []
    for name in references:
        if _defined_inline(question, name):
            inline.append(name)
        elif _known_in_material(name, materials):
            known.append(name)
        else:
            unknown.append(name)
    return {
        "references": list(references),
        "known": known,
        "inline_defined": inline,
        "unknown": unknown,
        "passed": not unknown,
    }


def scope_refusal(scope: dict) -> str:
    names = ", ".join(scope.get("unknown") or ["that named policy"])
    return (
        f"I do not have an authoritative definition for {names}. Please teach or attach the "
        "definition before I apply it.\nVERDICT: UNKNOWN"
    )
