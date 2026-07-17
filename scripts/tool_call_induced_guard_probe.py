"""Induce tool-input numeric guards from training examples only.

This is a stricter follow-up to the hand-written numeric guard. The factory sees
training prompts paired with opaque tool-input JSON, learns local lexical cues
for each field, and applies those cues to held-out prompts. The tool still only
executes JSON plans; this layer rewrites numeric inputs only after the model has
emitted the right tool name.
"""
from __future__ import annotations

import argparse
import itertools
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.tool_call_lora_probe import (
    CONTRACTS,
    expected_result,
    make_case,
    parse_plan,
    validate,
)
from scripts.tool_call_lora_probe_aggregate import aggregate_runs, write_markdown


INDUCED_GUARD_LANES = {
    "source_tool_induced_guard": "source_tool",
    "adapter_source_tool_induced_guard": "adapter_source_tool",
}
NUMBER_RE = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")
TOKEN_RE = re.compile(r"[A-Za-z]+|\d+(?:,\d{3})*(?:\.\d+)?")
STOP_WORDS = {
    "a",
    "across",
    "an",
    "and",
    "are",
    "at",
    "bay",
    "be",
    "block",
    "by",
    "carries",
    "cell",
    "clear",
    "done",
    "during",
    "finish",
    "for",
    "has",
    "have",
    "in",
    "inside",
    "is",
    "it",
    "lane",
    "load",
    "must",
    "need",
    "needs",
    "of",
    "on",
    "over",
    "pod",
    "queue",
    "rack",
    "shelf",
    "show",
    "shows",
    "sprint",
    "the",
    "to",
    "watch",
    "window",
    "with",
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def normalize_number(raw: str) -> int | float:
    compact = raw.replace(",", "")
    return float(compact) if "." in compact else int(compact)


def tokenize(text: str) -> list[dict[str, Any]]:
    tokens = []
    for match in TOKEN_RE.finditer(text):
        raw = match.group(0)
        is_number = bool(NUMBER_RE.fullmatch(raw))
        tokens.append({
            "kind": "num" if is_number else "word",
            "value": normalize_number(raw) if is_number else raw.lower(),
            "text": raw.lower(),
            "start": match.start(),
            "end": match.end(),
        })
    return tokens


def segment_bounds(text: str, pos: int) -> tuple[int, int]:
    left = max(text.rfind(".", 0, pos), text.rfind(";", 0, pos), text.rfind(",", 0, pos))
    right_candidates = [
        idx
        for idx in (text.find(".", pos), text.find(";", pos), text.find(",", pos))
        if idx != -1
    ]
    return left + 1, min(right_candidates) if right_candidates else len(text)


def ngrams(words: list[str], max_n: int) -> list[str]:
    useful = [word for word in words if word not in STOP_WORDS]
    grams: list[str] = []
    for n in range(1, max_n + 1):
        grams.extend(" ".join(useful[idx : idx + n]) for idx in range(0, len(useful) - n + 1))
    return grams


def number_features(text: str, tokens: list[dict[str, Any]], number_idx: int) -> list[str]:
    left_bound, right_bound = segment_bounds(text, tokens[number_idx]["start"])
    segment_indices = [
        idx
        for idx, token in enumerate(tokens)
        if left_bound <= token["start"] < right_bound
    ]
    position = segment_indices.index(number_idx)
    left_words = [
        tokens[idx]["text"]
        for idx in segment_indices[:position]
        if tokens[idx]["kind"] == "word"
    ][-5:]
    right_words = [
        tokens[idx]["text"]
        for idx in segment_indices[position + 1 :]
        if tokens[idx]["kind"] == "word"
    ][:5]

    features: list[str] = []
    features.extend(["L:" + gram for gram in ngrams(left_words, 3)] * 3)
    features.extend(["R:" + gram for gram in ngrams(right_words, 3)] * 3)
    features.extend(["C_L:" + word for word in left_words[-3:] if word not in STOP_WORDS] * 4)
    features.extend(["C_R:" + word for word in right_words[:3] if word not in STOP_WORDS] * 4)
    features.extend(["N:" + gram for gram in ngrams(left_words + right_words, 2)])
    return features


def train_cases_for_contract(contract_id: str) -> list[dict[str, Any]]:
    return [
        make_case(contract_id, "train", raw)
        for raw in CONTRACTS[contract_id]["train_cases"]
    ]


def train_induced_guard(contract_id: str) -> dict[str, Any]:
    field_counts: dict[str, Counter[str]] = defaultdict(Counter)
    global_counts: Counter[str] = Counter()
    learned_examples = 0

    for case in train_cases_for_contract(contract_id):
        tokens = tokenize(case["prompt"])
        value_to_fields: dict[float, list[str]] = defaultdict(list)
        for field, value in case["input"].items():
            value_to_fields[float(value)].append(field)
        for idx, token in enumerate(tokens):
            if token["kind"] != "num":
                continue
            fields = value_to_fields.get(float(token["value"]), [])
            if len(fields) != 1:
                continue
            field = fields[0]
            features = number_features(case["prompt"], tokens, idx)
            field_counts[field].update(features)
            global_counts.update(set(features))
            learned_examples += 1

    return {
        "contract_id": contract_id,
        "field_counts": {field: dict(counts) for field, counts in field_counts.items()},
        "global_counts": dict(global_counts),
        "learned_examples": learned_examples,
    }


def score_fields(features: list[str], spec: dict[str, Any], fields: list[str]) -> dict[str, float]:
    field_counts = spec["field_counts"]
    global_counts = spec["global_counts"]
    scores = {}
    for field in fields:
        counts = field_counts.get(field, {})
        score = 0.0
        for feature in features:
            if feature in counts:
                score += counts[feature] / max(1, global_counts.get(feature, 1))
        scores[field] = round(score, 6)
    return scores


def induced_numeric_inputs(case: dict[str, Any], spec: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    contract = CONTRACTS[case["contract_id"]]
    fields = list(contract["schema"])
    tokens = tokenize(case["prompt"])
    number_rows = []
    for idx, token in enumerate(tokens):
        if token["kind"] != "num":
            continue
        features = number_features(case["prompt"], tokens, idx)
        number_rows.append({
            "token_index": idx,
            "value": token["value"],
            "scores": score_fields(features, spec, fields),
        })

    best: tuple[float, tuple[int, ...], tuple[str, ...]] | None = None
    choose = min(len(fields), len(number_rows))
    for chosen in itertools.combinations(range(len(number_rows)), choose):
        for permutation in itertools.permutations(fields, choose):
            total = sum(number_rows[row_idx]["scores"][field] for row_idx, field in zip(chosen, permutation))
            if best is None or total > best[0]:
                best = (total, chosen, permutation)

    extracted: dict[str, Any] = {}
    if best is not None:
        _, chosen, permutation = best
        for row_idx, field in zip(chosen, permutation):
            if number_rows[row_idx]["scores"][field] > 0:
                extracted[field] = number_rows[row_idx]["value"]

    return extracted, {
        "learned_examples": spec["learned_examples"],
        "number_scores": number_rows,
        "assignment_score": round(best[0], 6) if best is not None else 0.0,
    }


def induced_guard_output(case: dict[str, Any], output: str, spec: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    contract = CONTRACTS[case["contract_id"]]
    plan = parse_plan(output, contract, repair_schema=True)
    extracted, meta = induced_numeric_inputs(case, spec)
    complete = set(extracted) == set(contract["schema"])
    if not isinstance(plan, dict) or plan.get("tool") != contract["tool"] or not complete:
        return output, {
            "induced_guard_applied": False,
            "reason": "missing_plan_or_incomplete_induced_extraction",
            "extracted_input": extracted,
            **meta,
        }
    guarded = {"tool": plan["tool"], "input": extracted}
    return json.dumps(guarded, separators=(",", ":")), {
        "induced_guard_applied": True,
        "extracted_input": extracted,
        "source_plan": plan,
        **meta,
    }


def induced_guard_lane(case: dict[str, Any], source_rec: dict[str, Any], spec: dict[str, Any]) -> dict[str, Any]:
    output, meta = induced_guard_output(case, source_rec["output"], spec)
    return {
        "prompt": source_rec["prompt"],
        "output": output,
        "domain_validation": validate(case, output),
        "induced_guard": meta,
        "guarded_from": source_rec.get("lane"),
    }


def case_from_record(rec: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": rec["task_id"],
        "contract_id": rec["contract_id"],
        "prompt": rec["prompt"],
        "input": rec["expected_input"],
    }


def apply_induced_guards(records: list[dict[str, Any]], specs: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    guarded = []
    for rec in records:
        next_rec = json.loads(json.dumps(rec))
        case = case_from_record(next_rec)
        spec = specs[case["contract_id"]]
        for guard_lane, source_lane in INDUCED_GUARD_LANES.items():
            if source_lane not in next_rec["lanes"]:
                continue
            lane_rec = dict(next_rec["lanes"][source_lane])
            lane_rec["lane"] = source_lane
            next_rec["lanes"][guard_lane] = induced_guard_lane(case, lane_rec, spec)
            next_rec["lanes"][guard_lane]["guarded_from"] = source_lane
        next_rec["expected_result"] = expected_result(case)
        guarded.append(next_rec)
    return guarded


def write_records(records: list[dict[str, Any]], path: Path) -> None:
    path.write_text("\n".join(json.dumps(rec) for rec in records) + "\n")


def write_summary(out_dir: Path) -> None:
    summary = aggregate_runs([out_dir])
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    write_markdown(summary, out_dir / "summary.md")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    run_dir = Path(args.run_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    records = load_jsonl(run_dir / "records.jsonl")
    contract_ids = sorted({record["contract_id"] for record in records})
    specs = {contract_id: train_induced_guard(contract_id) for contract_id in contract_ids}
    guarded = apply_induced_guards(records, specs)
    write_records(guarded, out_dir / "records.jsonl")

    config = {}
    config_path = run_dir / "probe_config.json"
    if config_path.exists():
        config = json.loads(config_path.read_text())
    lanes = list(dict.fromkeys([*config.get("lanes", []), *INDUCED_GUARD_LANES]))
    config.update({
        "induced_guard_from_train_examples": True,
        "induced_guard_lanes": list(INDUCED_GUARD_LANES),
        "induced_guard_specs": specs,
        "lanes": lanes,
    })
    (out_dir / "probe_config.json").write_text(json.dumps(config, indent=2) + "\n")
    write_summary(out_dir)
    print(json.dumps({
        "out_dir": str(out_dir),
        "records": len(guarded),
        "induced_guard_lanes": list(INDUCED_GUARD_LANES),
    }, indent=2))


if __name__ == "__main__":
    main()
