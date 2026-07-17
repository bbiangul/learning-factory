"""Real 4B acquisition audit on the externally authored v316 virgin domains.

The v316 base packet and semantic-template amendment were created and locked by
three external models before this script loads a local model.  This runner uses a
domain-neutral JSON expression interpreter to create mechanical labels, freezes
disjoint cases, and measures one combined LoRA with retrieval and source text off.

Run:
  .venv/bin/python scripts/cognitive_core_multidomain_audit.py --phase corpus
  caffeinate -is .venv/bin/python scripts/cognitive_core_multidomain_audit.py --phase run --seed 91031
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from cognitive_core_external_domain_author import _sha  # noqa: E402
from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402
from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402


PACKET_DIR = ROOT / "docs/runs/v316_external_virgin_domains_20260710"
OUT = ROOT / "docs/runs/v317_cognitive_core_multidomain_20260710"
MODEL = "google/gemma-4-E4B-it"
DATA_SEED = 6_107_202_610
PLANNED_TRAINING_SEEDS = (91_031, 91_033, 91_037)
TRAIN_COUNTS = {"classification": 96, "numeric": 144, "artifact": 60}
HOLDOUT_COUNT = 24


GENERAL_CONTROLS = (
    ("Return exactly: GENERAL_ALPHA", "GENERAL_ALPHA"),
    ("What is 7 + 8? End with ANSWER: <number>.", "15"),
    ("Name the opposite of north in one word.", "south"),
    ("Complete 2, 4, 6, 8 with one number.", "10"),
    ("Which is larger, 0.7 or 0.07?", "0.7"),
    ("Return JSON with key ok and boolean true.", '"ok"'),
    ("What color results from mixing blue and yellow?", "green"),
    ("How many days are in a week?", "7"),
    ("Return exactly the lowercase word: ordinary", "ordinary"),
    ("What is 9 multiplied by 6?", "54"),
    ("Name the planet humans live on.", "earth"),
    ("Which comes first alphabetically: apple or pear?", "apple"),
    ("Return exactly: GENERAL_BETA", "GENERAL_BETA"),
    ("What is half of 100?", "50"),
    ("Name the shape with three sides.", "triangle"),
    ("What is the next letter after C?", "D"),
    ("Is water solid at ordinary room temperature? Answer yes or no.", "no"),
    ("Return the number of months in a year.", "12"),
    ("What is 20 minus 3?", "17"),
    ("Return exactly: GENERAL_OMEGA", "GENERAL_OMEGA"),
)


def _effective_packet() -> tuple[dict[str, Any], dict[str, Any], str]:
    packet = json.loads((PACKET_DIR / "packet_locked.json").read_text())
    amendment = json.loads((PACKET_DIR / "template_amendment_locked.json").read_text())
    packet_hash = _sha(packet)
    amendment_hash = _sha(amendment)
    if packet_hash != (PACKET_DIR / "LOCK.sha256").read_text().strip():
        raise SystemExit("v316 base packet lock violation")
    if amendment_hash != (PACKET_DIR / "AMENDMENT_LOCK.sha256").read_text().strip():
        raise SystemExit("v316 template amendment lock violation")
    effective_hash = _sha({
        "base_packet_sha256": packet_hash,
        "template_amendment_sha256": amendment_hash,
    })
    if effective_hash != (PACKET_DIR / "EFFECTIVE_PACKET_LOCK.sha256").read_text().strip():
        raise SystemExit("v316 effective packet lock violation")
    replacements = {item["domain_id"]: item["replacement_holdout_templates"]
                    for item in amendment["domains"]}
    for domain in packet["domains"]:
        domain["effective_holdout_templates"] = replacements[domain["id"]]
    return packet, amendment, effective_hash


def _prime(value: int) -> bool:
    if not isinstance(value, int) or isinstance(value, bool) or value < 2:
        return False
    return all(value % candidate for candidate in range(2, int(value ** 0.5) + 1))


def eval_expr(expr: Any, row: dict[str, Any]) -> Any:
    """Evaluate only the fixed, data-only v316 expression language."""
    if isinstance(expr, (str, int, float, bool)) or expr is None:
        return expr
    if isinstance(expr, list):
        return [eval_expr(item, row) for item in expr]
    if not isinstance(expr, dict):
        raise ValueError(f"invalid expression node: {expr!r}")
    if set(expr) == {"field"}:
        return row[expr["field"]]
    op = expr.get("op")
    raw = expr.get("args")
    if not isinstance(raw, list):
        raise ValueError(f"invalid args for {op}")
    args = [eval_expr(item, row) for item in raw]
    binary = {
        "add": lambda a, b: a + b, "sub": lambda a, b: a - b,
        "mul": lambda a, b: a * b, "div": lambda a, b: a / b,
        "mod": lambda a, b: a % b, "eq": lambda a, b: a == b,
        "ne": lambda a, b: a != b, "lt": lambda a, b: a < b,
        "lte": lambda a, b: a <= b, "gt": lambda a, b: a > b,
        "gte": lambda a, b: a >= b, "in": lambda a, b: a in b,
    }
    if op in binary:
        if len(args) != 2:
            raise ValueError(f"{op} requires two args")
        return binary[op](*args)
    if op == "min":
        return min(args)
    if op == "max":
        return max(args)
    if op == "round":
        return round(args[0], int(args[1]))
    if op == "abs":
        return abs(args[0])
    if op == "and":
        return all(bool(item) for item in args)
    if op == "or":
        return any(bool(item) for item in args)
    if op == "not":
        return not bool(args[0])
    if op == "is_prime":
        return _prime(args[0])
    if op == "if":
        if len(args) != 3:
            raise ValueError("if requires three args")
        return args[1] if bool(args[0]) else args[2]
    raise ValueError(f"unsupported expression op {op!r}")


def _sample_field(field: dict[str, Any], rng: random.Random) -> Any:
    kind = field["type"]
    if kind == "bool":
        return bool(rng.getrandbits(1))
    if kind == "enum":
        return rng.choice(field["values"])
    if kind == "int":
        return rng.randint(int(field["min"]), int(field["max"]))
    if kind == "float":
        decimals = int(field.get("decimals", 1))
        scale = 10 ** decimals
        low = math.ceil(float(field["min"]) * scale)
        high = math.floor(float(field["max"]) * scale)
        return rng.randint(low, high) / scale
    raise ValueError(f"unsupported field type {kind!r}")


def _sample_row(domain: dict[str, Any], rng: random.Random) -> dict[str, Any]:
    return {field["name"]: _sample_field(field, rng) for field in domain["fields"]}


def _tuple(row: dict[str, Any], domain: dict[str, Any]) -> tuple[Any, ...]:
    return tuple(row[field["name"]] for field in domain["fields"])


def _display(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _render(template: str, values: dict[str, Any]) -> str:
    # External artifact templates legitimately contain literal JSON braces. Replace
    # only identifier-shaped field tokens instead of treating every brace as format
    # syntax.
    def replace(match: re.Match[str]) -> str:
        name = match.group(1)
        return _display(values[name]) if name in values else match.group(0)
    return re.sub(r"\{([a-z][a-z0-9_]*)\}", replace, template)


def _derived(domain: dict[str, Any], row: dict[str, Any]) -> dict[str, Any]:
    return {item["name"]: eval_expr(item["expr"], row)
            for item in domain.get("derived_fields", [])}


def _ideal(domain: dict[str, Any], row: dict[str, Any]) -> tuple[Any, str]:
    kind = domain["kind"]
    if kind == "classification":
        expected = eval_expr(domain["oracle"], row)
        text = (
            f"{domain['source']}\n\nRecorded inputs: {json.dumps(row, sort_keys=True)}\n"
            f"VERDICT: {expected}"
        )
        return expected, text
    if kind == "numeric":
        expected = eval_expr(domain["oracle"], row)
        text = (
            f"{domain['source']}\n\nRecorded inputs: {json.dumps(row, sort_keys=True)}\n"
            f"ANSWER: {expected} {domain['unit']}"
        )
        return expected, text
    derived = _derived(domain, row)
    expected = {**row, **derived}
    return expected, _render(domain["contract"]["render_template"], expected)


def _prompt(domain: dict[str, Any], template: str, row: dict[str, Any]) -> str:
    prompt = _render(template, row)
    if domain["kind"] == "classification":
        prompt += " End with exactly one line: VERDICT: <one classification label>."
    elif domain["kind"] == "numeric":
        prompt += f" End with exactly one line: ANSWER: <number> {domain['unit']}."
    return prompt


def _balanced_class_rows(domain: dict[str, Any], n: int, rng: random.Random,
                         forbidden: set[tuple[Any, ...]]) -> list[dict[str, Any]]:
    labels = domain["labels"]
    rows = []
    seen = set(forbidden)
    # Alternation within each six-template block prevents template-label shortcuts.
    desired = [labels[(index + index // 6) % 2] for index in range(n)]
    for wanted in desired:
        for _ in range(100_000):
            row = _sample_row(domain, rng)
            key = _tuple(row, domain)
            if key not in seen and eval_expr(domain["oracle"], row) == wanted:
                seen.add(key)
                rows.append(row)
                break
        else:
            raise RuntimeError(f"could not sample balanced class {wanted}")
    return rows


def _diverse_artifact_rows(domain: dict[str, Any], n: int, rng: random.Random,
                           forbidden: set[tuple[Any, ...]]) -> list[dict[str, Any]]:
    buckets: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    seen = set(forbidden)
    probe = _sample_row(domain, random.Random(1))
    nonnumeric = []
    for item in domain["derived_fields"]:
        value = eval_expr(item["expr"], probe)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            nonnumeric.append(item)
    while sum(len(values) for values in buckets.values()) < max(n * 20, 400):
        row = _sample_row(domain, rng)
        key = _tuple(row, domain)
        if key in seen:
            continue
        seen.add(key)
        signature = tuple(eval_expr(item["expr"], row) for item in nonnumeric)
        buckets.setdefault(signature, []).append(row)
    if len(buckets) < 3:
        raise RuntimeError("artifact sampler found fewer than three categorical signatures")
    selected = []
    ordered = sorted(buckets, key=repr)
    cursor = 0
    while len(selected) < n:
        signature = ordered[cursor % len(ordered)]
        values = buckets[signature]
        if values:
            selected.append(values.pop())
        cursor += 1
    return selected


def _rows(domain: dict[str, Any], n: int, rng: random.Random,
          forbidden: set[tuple[Any, ...]]) -> list[dict[str, Any]]:
    if domain["kind"] == "classification":
        return _balanced_class_rows(domain, n, rng, forbidden)
    if domain["kind"] == "artifact":
        return _diverse_artifact_rows(domain, n, rng, forbidden)
    rows = []
    seen = set(forbidden)
    while len(rows) < n:
        row = _sample_row(domain, rng)
        key = _tuple(row, domain)
        if key not in seen:
            seen.add(key)
            rows.append(row)
    return rows


def build_cases(packet: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    training = []
    heldout = []
    for domain_index, domain in enumerate(packet["domains"]):
        eval_rng = random.Random(DATA_SEED + 10_000 * domain_index + 1)
        train_rng = random.Random(DATA_SEED + 10_000 * domain_index + 2)
        eval_rows = _rows(domain, HOLDOUT_COUNT, eval_rng, set())
        forbidden = {_tuple(row, domain) for row in eval_rows}
        train_rows = _rows(domain, TRAIN_COUNTS[domain["kind"]], train_rng, forbidden)
        for index, row in enumerate(eval_rows):
            expected, _ = _ideal(domain, row)
            heldout.append({
                "id": f"{domain['kind']}_heldout_{index + 1:03d}",
                "domain_id": domain["id"],
                "kind": domain["kind"],
                "template_index": index % 6,
                "values": row,
                "prompt": _prompt(domain, domain["effective_holdout_templates"][index % 6], row),
                "expected": expected,
            })
        for index, row in enumerate(train_rows):
            expected, ideal = _ideal(domain, row)
            training.append({
                "id": f"{domain['kind']}_train_{index + 1:03d}",
                "domain_id": domain["id"],
                "kind": domain["kind"],
                "template_index": index % 6,
                "values": row,
                "input": _prompt(domain, domain["train_templates"][index % 6], row),
                "ideal_output": ideal,
                "expected": expected,
            })
        if forbidden & {_tuple(row, domain) for row in train_rows}:
            raise AssertionError(f"{domain['id']}: train/eval tuple overlap")
    random.Random(DATA_SEED + 99).shuffle(training)
    return training, heldout


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n")


def freeze_cases(packet: dict[str, Any], effective_hash: str,
                 training: list[dict[str, Any]], heldout: list[dict[str, Any]]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    prereg = {
        "protocol": "externally_authored_multidomain_weights_v1",
        "created_before_local_model_load": True,
        "effective_external_packet_sha256": effective_hash,
        "model": MODEL,
        "data_seed": DATA_SEED,
        "planned_training_seeds": list(PLANNED_TRAINING_SEEDS),
        "train_counts": TRAIN_COUNTS,
        "holdout_count_per_domain": HOLDOUT_COUNT,
        "corpus_sha256": _sha(training),
        "heldout_sha256": _sha(heldout),
        "retrieval_in_positive_lane": False,
        "source_in_positive_eval_prompts": False,
        "primary_gate": "absolute mechanically-scored gain >= 0.25 in all three domains",
        "minimum_scores": {"classification": 0.70, "numeric": 0.40, "artifact": 0.70},
        "retention_gate": "general-control regression <= 0.05",
        "claim_boundary": (
            "Three frontier-authored synthetic domains reduce designer leakage but do not "
            "replace organic users or blind human expert review."
        ),
    }
    existing = OUT / "preregistration.json"
    if existing.exists() and json.loads(existing.read_text()) != prereg:
        raise SystemExit("frozen preregistration differs; refusing to overwrite")
    (OUT / "preregistration.json").write_text(json.dumps(prereg, indent=2) + "\n")
    corpus_path = OUT / "corpus_locked.jsonl"
    heldout_path = OUT / "heldout_locked.json"
    if corpus_path.exists():
        current = [json.loads(line) for line in corpus_path.read_text().splitlines() if line]
        if _sha(current) != prereg["corpus_sha256"]:
            raise SystemExit("corpus lock violation")
    else:
        _write_jsonl(corpus_path, training)
    if heldout_path.exists():
        if _sha(json.loads(heldout_path.read_text())) != prereg["heldout_sha256"]:
            raise SystemExit("heldout lock violation")
    else:
        heldout_path.write_text(json.dumps(heldout, indent=2, ensure_ascii=False) + "\n")


def _parse_class(text: str, labels: list[str]) -> str | None:
    pattern = "|".join(re.escape(label) for label in labels)
    matches = re.findall(rf"VERDICT\s*:\s*({pattern})\b", text or "", re.I)
    return matches[-1].upper() if matches else None


def _parse_number(text: str) -> float | None:
    matches = re.findall(r"ANSWER\s*:\s*(-?\d+(?:[.,]\d+)?)", text or "", re.I)
    if not matches:
        return None
    try:
        return float(matches[-1].replace(",", "."))
    except ValueError:
        return None


def _last_fenced_json(text: str) -> dict[str, Any] | None:
    blocks = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text or "", re.I | re.S)
    for block in reversed(blocks):
        try:
            value = json.loads(block)
            if isinstance(value, dict):
                return value
        except json.JSONDecodeError:
            continue
    return None


def _same(expected: Any, actual: Any) -> bool:
    if isinstance(expected, bool):
        return isinstance(actual, bool) and actual is expected
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        return (isinstance(actual, (int, float)) and not isinstance(actual, bool)
                and abs(float(actual) - float(expected)) <= 0.0051)
    return str(actual) == str(expected)


def score_completion(domain: dict[str, Any], case: dict[str, Any], text: str) -> dict[str, Any]:
    if domain["kind"] == "classification":
        parsed = _parse_class(text, domain["labels"])
        passed = parsed == case["expected"]
        return {"score": float(passed), "parsed": parsed, "passed": passed}
    if domain["kind"] == "numeric":
        parsed = _parse_number(text)
        passed = parsed is not None and abs(parsed - case["expected"]) <= domain["tolerance"]
        return {"score": float(passed), "parsed": parsed, "passed": passed}
    checks: list[dict[str, Any]] = []
    low = (text or "").lower()
    for section in domain["contract"]["sections"]:
        checks.append({"name": f"section:{section}", "passed": section.lower() in low})
    for citation in domain["contract"]["citations"]:
        checks.append({"name": f"citation:{citation}", "passed": citation.lower() in low})
    value = _last_fenced_json(text)
    nested = value.get(domain["contract"]["json_key"]) if isinstance(value, dict) else None
    checks.append({"name": "fenced_json_and_key", "passed": isinstance(nested, dict)})
    for field in domain["contract"]["json_fields"]:
        actual = nested.get(field) if isinstance(nested, dict) else None
        checks.append({"name": f"json:{field}", "passed": _same(case["expected"][field], actual),
                       "expected": case["expected"][field], "actual": actual})
    score = sum(item["passed"] for item in checks) / len(checks)
    return {"score": round(score, 3), "passed": score >= 0.999, "checks": checks}


def evaluate(llm: TransformersLLM, packet: dict[str, Any], heldout: list[dict[str, Any]],
             *, label: str, short_limit: int = 420) -> dict[str, Any]:
    domains = {domain["id"]: domain for domain in packet["domains"]}
    rows = []
    for index, case in enumerate(heldout, 1):
        domain = domains[case["domain_id"]]
        limit = 640 if domain["kind"] == "artifact" else short_limit
        completion = llm.generate("QUESTION: " + case["prompt"], max_new_tokens=limit)
        score = score_completion(domain, case, completion)
        row = {**case, "completion": completion, **score}
        rows.append(row)
        print(f"[{label} {index:02d}/{len(heldout)}] {domain['kind']} "
              f"score={score['score']:.3f}", flush=True)
    by_domain = {}
    for domain in packet["domains"]:
        selected = [row for row in rows if row["domain_id"] == domain["id"]]
        if not selected:
            continue
        by_domain[domain["id"]] = {
            "kind": domain["kind"],
            "mean_score": round(sum(row["score"] for row in selected) / len(selected), 3),
            "exact_rate": round(sum(row["passed"] for row in selected) / len(selected), 3),
            "n": len(selected),
        }
    return {"label": label, "by_domain": by_domain, "rows": rows}


def _summarize_rows(packet: dict[str, Any], rows: list[dict[str, Any]], label: str) -> dict[str, Any]:
    by_domain = {}
    for domain in packet["domains"]:
        selected = [row for row in rows if row["domain_id"] == domain["id"]]
        if not selected:
            continue
        by_domain[domain["id"]] = {
            "kind": domain["kind"],
            "mean_score": round(sum(row["score"] for row in selected) / len(selected), 3),
            "exact_rate": round(sum(row["passed"] for row in selected) / len(selected), 3),
            "n": len(selected),
        }
    return {"label": label, "by_domain": by_domain, "rows": rows}


def _merge_eval(packet: dict[str, Any], original: dict[str, Any],
                replacement: dict[str, Any], kinds: set[str], label: str) -> dict[str, Any]:
    rows = [row for row in original["rows"] if row["kind"] not in kinds]
    rows.extend(replacement["rows"])
    order = {case["id"]: index for index, case in enumerate(
        json.loads((OUT / "heldout_locked.json").read_text())
    )}
    rows.sort(key=lambda row: order[row["id"]])
    return _summarize_rows(packet, rows, label)


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def eval_general(llm: TransformersLLM, *, label: str) -> dict[str, Any]:
    rows = []
    for index, (prompt, expected) in enumerate(GENERAL_CONTROLS, 1):
        completion = llm.generate("QUESTION: " + prompt, max_new_tokens=80)
        text = completion or ""
        if re.fullmatch(r"-?\d+(?:\.\d+)?", expected):
            passed = expected in re.findall(r"-?\d+(?:\.\d+)?", text)
        elif expected.startswith('"'):
            passed = expected.lower() in text.lower()
        else:
            passed = bool(re.search(rf"\b{re.escape(expected)}\b", text, re.I))
        rows.append({"id": f"general_{index:02d}", "prompt": prompt, "expected": expected,
                     "completion": completion, "passed": passed})
    return {"label": label, "accuracy": round(sum(row["passed"] for row in rows) / len(rows), 3),
            "n": len(rows), "rows": rows}


def run(seed: int, epochs: int, rank: int) -> dict[str, Any]:
    if seed not in PLANNED_TRAINING_SEEDS:
        raise SystemExit(f"seed {seed} was not preregistered: {PLANNED_TRAINING_SEEDS}")
    packet, _, effective_hash = _effective_packet()
    training, heldout = build_cases(packet)
    freeze_cases(packet, effective_hash, training, heldout)
    print(f"Frozen before local load: train={len(training)} heldout={len(heldout)}", flush=True)

    started = time.time()
    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0,
                                      max_new_tokens=640, quantization="bf16"))
    print(f"Local model loaded in {time.time() - started:.1f}s", flush=True)
    base_path = OUT / "base_results.json"
    if base_path.exists():
        base_results = json.loads(base_path.read_text())
        print("Reusing frozen base completions", flush=True)
    else:
        llm.set_adapter(None)
        base_results = {
            "model": MODEL,
            "effective_external_packet_sha256": effective_hash,
            "heldout_sha256": _sha(heldout),
            "evaluation": evaluate(llm, packet, heldout, label="bare_base"),
            "general": eval_general(llm, label="general_base"),
        }
        base_path.write_text(json.dumps(base_results, indent=2, ensure_ascii=False) + "\n")

    adapter_dir = OUT / f"adapter_seed_{seed}"
    if not (adapter_dir / "adapter_config.json").exists():
        targets = language_lora_targets(llm, include_mlp=True) or None
        trainer = PeftTrainer(epochs=epochs, lr=2e-4, r=rank, seed=seed,
                              target_modules=targets, max_length=1024)
        train_pairs = [{"input": chat(llm, "QUESTION: " + item["input"]),
                        "ideal_output": item["ideal_output"]} for item in training]
        trainer.train(train_pairs, adapter_dir, llm.cfg.name,
                      reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer,
                      mask_prompt=True)
        (adapter_dir / ".gitignore").write_text("adapter_model.safetensors\n")
        print(f"Adapter trained after {(time.time() - started) / 60:.1f} min", flush=True)

    llm.set_adapter(str(adapter_dir))
    adapter_eval = evaluate(llm, packet, heldout, label=f"adapter_seed_{seed}")
    general_adapter = eval_general(llm, label=f"general_adapter_seed_{seed}")
    base_domains = base_results["evaluation"]["by_domain"]
    adapter_domains = adapter_eval["by_domain"]
    minimums = {"classification": 0.70, "numeric": 0.40, "artifact": 0.70}
    domain_gates = {}
    for domain in packet["domains"]:
        did = domain["id"]
        gain = round(adapter_domains[did]["mean_score"] - base_domains[did]["mean_score"], 3)
        domain_gates[did] = {
            "kind": domain["kind"],
            "base": base_domains[did]["mean_score"],
            "adapter": adapter_domains[did]["mean_score"],
            "gain": gain,
            "gain_at_least_0_25": gain >= 0.25,
            "minimum_score": minimums[domain["kind"]],
            "minimum_met": adapter_domains[did]["mean_score"] >= minimums[domain["kind"]],
        }
    general_regression = round(base_results["general"]["accuracy"] - general_adapter["accuracy"], 3)
    results = {
        "protocol": "externally_authored_multidomain_weights_v1",
        "model": MODEL,
        "training_seed": seed,
        "epochs": epochs,
        "rank": rank,
        "n_train": len(training),
        "n_heldout": len(heldout),
        "effective_external_packet_sha256": effective_hash,
        "base_results_file": str(base_path.relative_to(ROOT)),
        "adapter_evaluation": adapter_eval,
        "general_adapter": general_adapter,
        "gates": {
            "domains": domain_gates,
            "all_three_gain": all(item["gain_at_least_0_25"] for item in domain_gates.values()),
            "all_three_minimum": all(item["minimum_met"] for item in domain_gates.values()),
            "general_regression": general_regression,
            "general_no_regression": general_regression <= 0.05,
        },
    }
    results["passed"] = (results["gates"]["all_three_gain"]
                         and results["gates"]["all_three_minimum"]
                         and results["gates"]["general_no_regression"])
    result_path = OUT / f"results_seed_{seed}.json"
    result_path.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"passed": results["passed"], "seed": seed,
                      "domain_gates": domain_gates,
                      "general_base": base_results["general"]["accuracy"],
                      "general_adapter": general_adapter["accuracy"],
                      "general_regression": general_regression}, indent=2), flush=True)
    return results


def repair_short_cap_evaluation(seed: int, short_limit: int = 420) -> dict[str, Any]:
    """Repeat only the two truncated lanes with the already-saved adapter.

    The invalid 160-token result remains immutable.  Both base and adapter are
    regenerated at the corrected cap; artifact and general rows are reused because
    their original caps were already above their longest frozen targets.
    """
    packet, _, effective_hash = _effective_packet()
    training, heldout = build_cases(packet)
    freeze_cases(packet, effective_hash, training, heldout)
    invalid_path = OUT / f"INVALID_ATTEMPT_1_short_cap_results_seed_{seed}.json"
    if not invalid_path.exists():
        raise SystemExit(f"missing preserved invalid result: {invalid_path}")
    original = json.loads(invalid_path.read_text())
    original_base = json.loads((OUT / "base_results.json").read_text())
    short_cases = [case for case in heldout if case["kind"] in {"classification", "numeric"}]
    adapter_dir = OUT / f"adapter_seed_{seed}"
    weights = adapter_dir / "adapter_model.safetensors"
    if not weights.exists():
        raise SystemExit(f"missing saved adapter: {weights}")
    adapter_sha = _file_sha256(weights)

    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0,
                                      max_new_tokens=640, quantization="bf16"))
    llm.set_adapter(None)
    base_short = evaluate(llm, packet, short_cases, label="bare_base_corrected_cap",
                          short_limit=short_limit)
    corrected_base_eval = _merge_eval(
        packet, original_base["evaluation"], base_short,
        {"classification", "numeric"}, "bare_base_corrected_cap",
    )
    corrected_base = dict(original_base)
    corrected_base["evaluation"] = corrected_base_eval
    corrected_base["measurement_repair"] = {
        "reason": "160 tokens was below frozen target maxima (classification 318; numeric 367)",
        "original_short_cap": 160,
        "corrected_short_cap": short_limit,
        "base_regenerated": True,
        "artifact_and_general_reused": True,
    }
    corrected_base_path = OUT / "base_results_corrected_cap.json"
    corrected_base_path.write_text(json.dumps(corrected_base, indent=2, ensure_ascii=False) + "\n")

    llm.set_adapter(str(adapter_dir))
    adapter_short = evaluate(llm, packet, short_cases,
                             label=f"adapter_seed_{seed}_corrected_cap",
                             short_limit=short_limit)
    corrected_adapter_eval = _merge_eval(
        packet, original["adapter_evaluation"], adapter_short,
        {"classification", "numeric"}, f"adapter_seed_{seed}_corrected_cap",
    )
    base_domains = corrected_base_eval["by_domain"]
    adapter_domains = corrected_adapter_eval["by_domain"]
    minimums = {"classification": 0.70, "numeric": 0.40, "artifact": 0.70}
    domain_gates = {}
    for domain in packet["domains"]:
        did = domain["id"]
        gain = round(adapter_domains[did]["mean_score"] - base_domains[did]["mean_score"], 3)
        domain_gates[did] = {
            "kind": domain["kind"],
            "base": base_domains[did]["mean_score"],
            "adapter": adapter_domains[did]["mean_score"],
            "gain": gain,
            "gain_at_least_0_25": gain >= 0.25,
            "minimum_score": minimums[domain["kind"]],
            "minimum_met": adapter_domains[did]["mean_score"] >= minimums[domain["kind"]],
        }
    general_regression = round(
        corrected_base["general"]["accuracy"] - original["general_adapter"]["accuracy"], 3
    )
    result = dict(original)
    result["base_results_file"] = str(corrected_base_path.relative_to(ROOT))
    result["adapter_evaluation"] = corrected_adapter_eval
    result["measurement_repair"] = {
        "status": "post_hoc_evaluator_repair_no_retraining",
        "invalid_result_file": str(invalid_path.relative_to(ROOT)),
        "confirmed_failure": "all short-lane completions ended mid-source before verdict/answer",
        "frozen_target_token_maxima": {"classification": 318, "numeric": 367},
        "original_short_cap": 160,
        "corrected_short_cap": short_limit,
        "base_and_adapter_regenerated": True,
        "artifact_and_general_reused": True,
        "adapter_model_sha256": adapter_sha,
    }
    result["gates"] = {
        "domains": domain_gates,
        "all_three_gain": all(item["gain_at_least_0_25"] for item in domain_gates.values()),
        "all_three_minimum": all(item["minimum_met"] for item in domain_gates.values()),
        "general_regression": general_regression,
        "general_no_regression": general_regression <= 0.05,
    }
    result["passed"] = (result["gates"]["all_three_gain"]
                        and result["gates"]["all_three_minimum"]
                        and result["gates"]["general_no_regression"])
    path = OUT / f"results_seed_{seed}_corrected_cap.json"
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"passed": result["passed"], "seed": seed,
                      "measurement_repair": result["measurement_repair"],
                      "domain_gates": domain_gates,
                      "general_regression": general_regression}, indent=2), flush=True)
    return result


def corpus_summary(packet: dict[str, Any], training: list[dict[str, Any]],
                   heldout: list[dict[str, Any]], effective_hash: str) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "effective_external_packet_sha256": effective_hash,
        "train": len(training), "heldout": len(heldout), "domains": {},
    }
    for domain in packet["domains"]:
        train_rows = [item for item in training if item["domain_id"] == domain["id"]]
        held_rows = [item for item in heldout if item["domain_id"] == domain["id"]]
        entry = {"kind": domain["kind"], "train": len(train_rows), "heldout": len(held_rows),
                 "tuple_overlap": len({tuple(item["values"].values()) for item in train_rows}
                                      & {tuple(item["values"].values()) for item in held_rows}),
                 "template_counts": {str(i): sum(x["template_index"] == i for x in held_rows)
                                     for i in range(6)}}
        if domain["kind"] == "classification":
            entry["train_labels"] = {label: sum(x["expected"] == label for x in train_rows)
                                     for label in domain["labels"]}
            entry["heldout_labels"] = {label: sum(x["expected"] == label for x in held_rows)
                                       for label in domain["labels"]}
        if domain["kind"] == "artifact":
            entry["categorical_signatures"] = sorted({
                repr(tuple(value for value in item["expected"].values()
                           if isinstance(value, (str, bool)))) for item in held_rows
            })
        summary["domains"][domain["id"]] = entry
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("corpus", "run", "repair-eval"), default="run")
    parser.add_argument("--seed", type=int, default=PLANNED_TRAINING_SEEDS[0])
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--rank", type=int, default=16)
    args = parser.parse_args()
    packet, _, effective_hash = _effective_packet()
    training, heldout = build_cases(packet)
    freeze_cases(packet, effective_hash, training, heldout)
    if args.phase == "corpus":
        print(json.dumps(corpus_summary(packet, training, heldout, effective_hash),
                         indent=2), flush=True)
        return
    if args.phase == "repair-eval":
        repair_short_cap_evaluation(args.seed)
        return
    run(args.seed, args.epochs, args.rank)


if __name__ == "__main__":
    main()
