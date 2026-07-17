"""Verified, teachable scalar formula skills.

An LLM may *propose* a small JSON expression from owner material, but it never
executes code and it cannot deploy the proposal.  The deterministic verifier
checks the expression against every approved example first.  Accepted specs are
then evaluated by this bounded interpreter on new inputs.

This is deliberately domain-neutral: field names, constants, conditions, units,
and triggers live in the learned spec, never in production branches.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any, Callable, Sequence


ALLOWED_OPS = frozenset({
    "add", "sub", "mul", "div", "mod", "min", "max", "round", "abs",
    "and", "or", "not", "eq", "ne", "lt", "lte", "gt", "gte", "in",
    "is_prime", "if",
})
MAX_EXPRESSION_NODES = 96
MAX_EXPRESSION_DEPTH = 16


class FormulaSpecError(ValueError):
    """The proposed formula spec is invalid or fails its verification set."""


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) \
        and math.isfinite(float(value))


def _is_prime(value: Any) -> bool:
    if not isinstance(value, int) or isinstance(value, bool) or value < 2:
        return False
    return all(value % candidate for candidate in range(2, int(value ** 0.5) + 1))


def validate_expression(expr: Any, fields: set[str], *, depth: int = 0,
                        state: dict[str, int] | None = None) -> set[str]:
    """Validate the safe expression tree and return the input fields it uses."""
    state = state if state is not None else {"nodes": 0}
    state["nodes"] += 1
    if state["nodes"] > MAX_EXPRESSION_NODES:
        raise FormulaSpecError("formula expression is too large")
    if depth > MAX_EXPRESSION_DEPTH:
        raise FormulaSpecError("formula expression is too deeply nested")
    if isinstance(expr, (str, int, float, bool)) or expr is None:
        if isinstance(expr, float) and not math.isfinite(expr):
            raise FormulaSpecError("formula contains a non-finite number")
        return set()
    if isinstance(expr, list):
        used: set[str] = set()
        for child in expr:
            used |= validate_expression(child, fields, depth=depth + 1, state=state)
        return used
    if not isinstance(expr, dict):
        raise FormulaSpecError(f"invalid expression node {type(expr).__name__}")
    if set(expr) == {"field"}:
        name = expr["field"]
        if name not in fields:
            raise FormulaSpecError(f"formula references unknown field {name!r}")
        return {name}
    if set(expr) != {"op", "args"} or expr.get("op") not in ALLOWED_OPS:
        raise FormulaSpecError("expression objects must contain only allowed op and args")
    if not isinstance(expr["args"], list):
        raise FormulaSpecError("expression args must be a list")
    arity = {
        "not": (1, 1), "abs": (1, 1), "is_prime": (1, 1),
        "round": (2, 2), "if": (3, 3),
        "add": (2, MAX_EXPRESSION_NODES), "sub": (2, 2),
        "mul": (2, MAX_EXPRESSION_NODES), "div": (2, 2),
        "mod": (2, 2), "eq": (2, 2), "ne": (2, 2), "lt": (2, 2),
        "lte": (2, 2), "gt": (2, 2), "gte": (2, 2), "in": (2, 2),
        "min": (1, MAX_EXPRESSION_NODES), "max": (1, MAX_EXPRESSION_NODES),
        "and": (1, MAX_EXPRESSION_NODES), "or": (1, MAX_EXPRESSION_NODES),
    }
    low, high = arity[expr["op"]]
    if not low <= len(expr["args"]) <= high:
        raise FormulaSpecError(f"{expr['op']} has invalid arity")
    return validate_expression(expr["args"], fields, depth=depth + 1, state=state)


def evaluate_expression(expr: Any, inputs: dict[str, Any]) -> Any:
    """Evaluate a previously validated expression without Python eval/exec."""
    if isinstance(expr, (str, int, float, bool)) or expr is None:
        return expr
    if isinstance(expr, list):
        return [evaluate_expression(item, inputs) for item in expr]
    if set(expr) == {"field"}:
        return inputs[expr["field"]]
    op = expr["op"]
    raw = expr["args"]
    # Lazy conditionals are important: an inactive branch may contain a division
    # that is invalid for the current row but perfectly valid when selected.
    if op == "if":
        condition = evaluate_expression(raw[0], inputs)
        return evaluate_expression(raw[1] if bool(condition) else raw[2], inputs)
    if op == "and":
        return all(bool(evaluate_expression(item, inputs)) for item in raw)
    if op == "or":
        return any(bool(evaluate_expression(item, inputs)) for item in raw)
    args = [evaluate_expression(item, inputs) for item in raw]
    if op == "add":
        return sum(args)
    if op == "mul":
        return math.prod(args)
    binary: dict[str, Callable[[Any, Any], Any]] = {
        "sub": lambda a, b: a - b, "div": lambda a, b: a / b,
        "mod": lambda a, b: a % b, "eq": lambda a, b: a == b,
        "ne": lambda a, b: a != b, "lt": lambda a, b: a < b,
        "lte": lambda a, b: a <= b, "gt": lambda a, b: a > b,
        "gte": lambda a, b: a >= b, "in": lambda a, b: a in b,
    }
    if op in binary:
        return binary[op](*args)
    if op == "min":
        return min(args)
    if op == "max":
        return max(args)
    if op == "round":
        return round(args[0], int(args[1]))
    if op == "abs":
        return abs(args[0])
    if op == "not":
        return not bool(args[0])
    if op == "is_prime":
        return _is_prime(args[0])
    raise FormulaSpecError(f"unsupported expression op {op!r}")


def _infer_fields(examples: Sequence[dict[str, Any]], output_type: str) -> list[dict[str, Any]]:
    if not examples:
        raise FormulaSpecError("at least one verified example is required")
    first = examples[0].get("inputs")
    if not isinstance(first, dict) or not first:
        raise FormulaSpecError("each example needs a non-empty inputs object")
    names = list(first)
    for example in examples:
        values = example.get("inputs")
        if not isinstance(values, dict) or list(values) != names:
            raise FormulaSpecError("all examples must have the same ordered input fields")
        expected = example.get("expected")
        if output_type == "number" and not _is_number(expected):
            raise FormulaSpecError("numeric formula examples require finite expected values")
        if output_type == "text" and (not isinstance(expected, str)
                                      or not 0 < len(expected) <= 200):
            raise FormulaSpecError("text decision examples require short string expected values")
        if output_type == "bool" and not isinstance(expected, bool):
            raise FormulaSpecError("boolean decision examples require boolean expected values")
    fields = []
    for name in names:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            raise FormulaSpecError(f"invalid input field name {name!r}")
        values = [example["inputs"][name] for example in examples]
        if all(isinstance(value, bool) for value in values):
            kind = "bool"
        elif all(isinstance(value, int) and not isinstance(value, bool) for value in values):
            kind = "int"
        elif all(_is_number(value) for value in values):
            kind = "number"
        elif all(isinstance(value, str) and 0 < len(value) <= 80 for value in values):
            kind = "enum"
        else:
            raise FormulaSpecError(f"field {name!r} has unsupported mixed values")
        field: dict[str, Any] = {"name": name, "type": kind}
        if kind == "enum":
            field["values"] = sorted(set(values))
        fields.append(field)
    return fields


def validate_formula_spec(spec: dict[str, Any], *, require_all_fields: bool = True) -> dict[str, Any]:
    if not isinstance(spec, dict):
        raise FormulaSpecError("formula spec must be an object")
    fields = spec.get("fields")
    if not isinstance(fields, list) or not 1 <= len(fields) <= 24:
        raise FormulaSpecError("formula spec needs 1-24 fields")
    names: list[str] = []
    for field in fields:
        if not isinstance(field, dict) or not re.fullmatch(
                r"[a-z][a-z0-9_]*", field.get("name", "")):
            raise FormulaSpecError("invalid formula field")
        if field.get("type") not in {"bool", "int", "number", "enum"}:
            raise FormulaSpecError(f"invalid type for field {field['name']!r}")
        if field["type"] == "enum" and (not isinstance(field.get("values"), list)
                                          or not field["values"]):
            raise FormulaSpecError(f"enum field {field['name']!r} needs values")
        names.append(field["name"])
    if len(set(names)) != len(names):
        raise FormulaSpecError("duplicate formula fields")
    used = validate_expression(spec.get("expression"), set(names))
    if require_all_fields and used != set(names):
        raise FormulaSpecError(f"formula does not use all fields: {set(names) - used}")
    output_type = spec.get("output_type", "number")
    if output_type not in {"number", "text", "bool"}:
        raise FormulaSpecError("output_type must be number, text, or bool")
    tolerance = spec.get("tolerance", 1e-6)
    if not _is_number(tolerance) or not 0 < float(tolerance) <= 1:
        raise FormulaSpecError("formula tolerance must be in (0, 1]")
    clean = {
        "fields": fields,
        "expression": spec["expression"],
        "unit": str(spec.get("unit") or "").strip()[:40],
        "output_label": str(spec.get("output_label") or "result").strip()[:80] or "result",
        "tolerance": float(tolerance),
        "output_type": output_type,
    }
    return clean


def _coerce(value: Any, field: dict[str, Any]) -> Any:
    kind = field["type"]
    if kind == "bool":
        if isinstance(value, bool):
            return value
        token = re.match(r"[A-Za-z0-9_-]+", str(value).strip())
        low = token.group(0).lower() if token else ""
        if low in {"true", "yes", "1", "on"}:
            return True
        if low in {"false", "no", "0", "off"}:
            return False
        raise FormulaSpecError(f"could not parse boolean {field['name']}")
    if kind == "int":
        match = re.match(r"[-+]?\d+(?:[.,]\d+)?", str(value).strip())
        if not match:
            raise FormulaSpecError(f"could not parse integer {field['name']}")
        number = float(match.group(0).replace(",", "."))
        if not number.is_integer():
            raise FormulaSpecError(f"{field['name']} must be an integer")
        return int(number)
    if kind == "number":
        match = re.match(r"[-+]?\d+(?:[.,]\d+)?", str(value).strip())
        if not match:
            raise FormulaSpecError(f"could not parse number {field['name']}")
        number = float(match.group(0).replace(",", "."))
        if not math.isfinite(number):
            raise FormulaSpecError(f"{field['name']} must be finite")
        return number
    text = str(value).strip().strip('"\'')
    token = re.match(r"[^\s,;\]\)]+", text)
    text = (token.group(0) if token else text).rstrip(".!?")
    enum_value = next((item for item in field["values"]
                       if str(item).lower() == text.lower()), None)
    if enum_value is None:
        raise FormulaSpecError(f"{field['name']} is not an allowed value")
    return enum_value


def extract_inputs(question: str, fields: list[dict[str, Any]], generate_fn=None) -> dict[str, Any]:
    """Extract named values deterministically, with a validated JSON LLM fallback."""
    values: dict[str, Any] = {}
    for field in fields:
        name = field["name"]
        match = re.search(
            rf"(?<!\w){re.escape(name)}\s*(?:=|:|\bis\b|\bof\b|\bat\b|"
            r"\bset\s+to\b|\bstatus\s+of\b)\s*"
            r"(?:[\"']([^\"']+)[\"']|([^,;\]\)\n]+))",
            question, re.I,
        )
        if match:
            raw = (match.group(1) or match.group(2)).strip()
            # Stop a prose capture at the first common connector.
            raw = re.split(r"\s+(?:and|with)\s+", raw, maxsplit=1, flags=re.I)[0]
            try:
                values[name] = _coerce(raw, field)
            except (ValueError, FormulaSpecError):
                pass
    # Compact instrument logs often abbreviate field names (core_temp -> T or
    # CT). Derive aliases from the learned schema itself; admit only aliases that
    # identify exactly one field, and only in explicit alias:value syntax.
    alias_owners: dict[str, list[dict[str, Any]]] = {}
    for field in fields:
        parts = [part for part in field["name"].split("_") if part]
        aliases = set(parts + ["".join(part[0] for part in parts)])
        aliases.update(part[0] for part in parts)
        for alias in aliases:
            if alias and alias != field["name"]:
                alias_owners.setdefault(alias.casefold(), []).append(field)
    for alias, owners in alias_owners.items():
        if len(owners) != 1 or owners[0]["name"] in values:
            continue
        match = re.search(
            rf"(?<!\w){re.escape(alias)}\s*[:=]\s*"
            r"(?:[\"']([^\"']+)[\"']|([^,;\]\)\n\s]+))",
            question, re.I,
        )
        if match:
            raw = (match.group(1) or match.group(2)).strip()
            try:
                values[owners[0]["name"]] = _coerce(raw, owners[0])
            except (ValueError, FormulaSpecError):
                pass
    missing = [field for field in fields if field["name"] not in values]
    if missing and generate_fn is not None:
        field_contract = {field["name"]: field["type"] for field in fields}
        prompt = (
            "Extract the named input values from the question. Return ONLY one JSON object "
            f"with exactly these keys and compatible scalar types: {json.dumps(field_contract)}.\n"
            f"QUESTION:\n{question}"
        )
        try:
            text = generate_fn(prompt, max_new_tokens=240) or ""
        except TypeError:
            text = generate_fn(prompt) or ""
        candidate = _parse_json_object(text)
        if candidate:
            for field in missing:
                if field["name"] in candidate:
                    values[field["name"]] = _coerce(candidate[field["name"]], field)
    still_missing = [field["name"] for field in fields if field["name"] not in values]
    if still_missing:
        raise FormulaSpecError(f"missing formula inputs: {', '.join(still_missing)}")
    return values


def execute_formula_spec(spec: dict[str, Any], question: str, generate_fn=None) -> dict[str, Any]:
    try:
        clean = validate_formula_spec(spec)
        inputs = extract_inputs(question, clean["fields"], generate_fn)
        value = evaluate_expression(clean["expression"], inputs)
        if clean["output_type"] == "number" and not _is_number(value):
            raise FormulaSpecError("formula did not produce a finite number")
        if clean["output_type"] == "text" and (not isinstance(value, str)
                                                  or not 0 < len(value) <= 200):
            raise FormulaSpecError("decision expression did not produce short text")
        if clean["output_type"] == "bool" and not isinstance(value, bool):
            raise FormulaSpecError("decision expression did not produce a boolean")
        result_value = float(value) if clean["output_type"] == "number" else value
        return {"ok": True, "value": result_value, "inputs": inputs,
                "unit": clean["unit"], "output_label": clean["output_label"]}
    except (FormulaSpecError, ArithmeticError, OverflowError, ValueError) as exc:
        return {"ok": False, "error": str(exc)}


def _parse_json_object(text: str) -> dict[str, Any] | None:
    body = (text or "").strip()
    if body.startswith("```"):
        body = re.sub(r"^```(?:json)?\s*", "", body, count=1)
        body = re.sub(r"\s*```$", "", body, count=1)
    for candidate in (body, body[body.find("{"):body.rfind("}") + 1]
                      if "{" in body and "}" in body else ""):
        try:
            value = json.loads(candidate)
            if isinstance(value, dict):
                return value
        except (json.JSONDecodeError, TypeError):
            continue
    return None


def compile_formula_spec(source: str, examples: Sequence[dict[str, Any]], generate_fn,
                         *, unit: str = "", output_label: str = "result",
                         tolerance: float = 1e-6, output_type: str = "number",
                         retries: int = 2) -> dict[str, Any]:
    """Ask a model for an expression and admit it only after example verification."""
    if not isinstance(source, str) or len(source.strip()) < 20:
        raise FormulaSpecError("formula source is missing or too short")
    if output_type not in {"number", "text", "bool"}:
        raise FormulaSpecError("output_type must be number, text, or bool")
    fields = _infer_fields(examples, output_type)
    field_names = [field["name"] for field in fields]
    feedback = ""
    last_error = "no candidate"
    # A compact but diverse slice is sufficient for prompting; every example is
    # still used by the deterministic admission gate below.
    prompt_examples = list(examples[:24])
    for attempt in range(retries + 1):
        prompt = (
            "Compile the authoritative source into a small JSON expression. Do not answer "
            "the examples individually. Return ONLY JSON with key expression. Expression "
            "nodes are literals, {\"field\":\"name\"}, or {\"op\":\"OP\",\"args\":[...]}. "
            "Allowed OP values: add sub mul div mod min max round abs and or not eq ne lt "
            "lte gt gte in is_prime if. The if args are [condition, then, else]; round args "
            "are [value, digits]. Use all fields exactly as named. Keep the tree small and "
            "faithful to the source.\n\n"
            f"FIELDS:\n{json.dumps(fields)}\n\nSOURCE:\n{source}\n\n"
            f"OUTPUT TYPE: {output_type}\n"
            f"VERIFIED EXAMPLES:\n{json.dumps(prompt_examples, ensure_ascii=False)}"
            + (f"\n\nPREVIOUS CANDIDATE FAILED: {feedback}" if feedback else "")
        )
        try:
            text = generate_fn(prompt, max_new_tokens=1800)
        except TypeError:
            text = generate_fn(prompt)
        candidate = _parse_json_object(text or "")
        if not candidate or "expression" not in candidate:
            last_error = "compiler did not return a JSON expression"
            feedback = last_error
            continue
        proposed = {
            "fields": fields, "expression": candidate["expression"],
            "unit": unit, "output_label": output_label, "tolerance": tolerance,
            "output_type": output_type,
        }
        try:
            clean = validate_formula_spec(proposed)
            failures = []
            for index, example in enumerate(examples):
                actual = evaluate_expression(clean["expression"], example["inputs"])
                expected = example["expected"]
                passed = (
                    _is_number(actual) and abs(float(actual) - float(expected)) <= tolerance
                    if output_type == "number"
                    else type(actual) is type(expected) and actual == expected
                )
                if not passed:
                    failures.append({"index": index, "expected": example["expected"],
                                     "actual": actual})
                    if len(failures) >= 5:
                        break
            if failures:
                summary = "; ".join(
                    f"example {item['index'] + 1} expected {item['expected']}, got {item['actual']}"
                    for item in failures
                )
                raise FormulaSpecError(f"verification failed: {summary}")
            clean["verification"] = {"passed": len(examples), "total": len(examples)}
            return clean
        except (FormulaSpecError, ArithmeticError, OverflowError, ValueError) as exc:
            last_error = str(exc)
            feedback = last_error[:1000]
    raise FormulaSpecError(f"formula compiler rejected after {retries + 1} attempts: {last_error}")
