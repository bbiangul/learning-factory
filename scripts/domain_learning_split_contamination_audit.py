"""Audit train/held-out contamination risk for the proof matrix."""
from __future__ import annotations

import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from scripts.tool_call_lora_probe import CONTRACTS
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from tool_call_lora_probe import CONTRACTS  # type: ignore


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "has",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "to",
    "with",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def norm(text: Any) -> str:
    return re.sub(r"\s+", " ", str(text).lower()).strip()


def tokens(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-z0-9]+", text.lower())
        if len(token) > 1 and token not in STOPWORDS
    }


def token_jaccard(a: str, b: str) -> float:
    ta = tokens(a)
    tb = tokens(b)
    if not ta or not tb:
        return 0.0
    return round(len(ta & tb) / len(ta | tb), 3)


def seq_ratio(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    return round(SequenceMatcher(None, norm(a), norm(b)).ratio(), 3)


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _training_text(row: dict[str, Any]) -> str:
    return "\n".join(str(row.get(field, "")) for field in ["id", "input", "ideal_output"])


def _heldout_prompt_text(task: dict[str, Any]) -> str:
    return "\n".join(
        str(part)
        for part in [
            task.get("id", ""),
            task.get("title", ""),
            task.get("prompt", ""),
            " ".join(str(item) for item in task.get("rubric", [])),
        ]
        if str(part).strip()
    )


def _answer_probes(task: dict[str, Any]) -> list[dict[str, str]]:
    probes: list[dict[str, str]] = []
    for row in (task.get("decision_validation") or {}).get("required_rows", []):
        probes.append({"kind": "decision_required_row", "value": json.dumps(row, sort_keys=True)})
        for key in ("claim_id", "workstream", "case_id", "batch_id"):
            if row.get(key):
                probes.append({"kind": f"decision_{key}", "value": str(row[key])})
    for check_row in (task.get("sql_validation") or {}).get("checks", []):
        for row in check_row.get("required_rows", []):
            probes.append({"kind": "sql_required_row", "value": json.dumps(row, sort_keys=True)})
    for fact in task.get("expected_facts", []) or []:
        for value in fact.get("accepted_any", []):
            value_text = str(value)
            if len(value_text) >= 5:
                probes.append({"kind": "expected_fact", "value": value_text})
    return probes


def _record_integrity(run_dir: Path, tasks: list[dict[str, Any]], records: list[dict[str, Any]]) -> dict[str, Any]:
    heldout_ids = {task["id"] for task in tasks}
    record_ids = [rec["task_id"] for rec in records]
    return {
        "unknown_record_tasks": sorted(set(record_ids) - heldout_ids),
        "missing_record_tasks": sorted(heldout_ids - set(record_ids)),
        "duplicate_record_tasks": sorted({task_id for task_id in record_ids if record_ids.count(task_id) > 1}),
        "record_count": len(record_ids),
        "heldout_count": len(heldout_ids),
    }


def audit_pack_run(
    run: dict[str, Any],
    *,
    near_jaccard_threshold: float,
    near_sequence_threshold: float,
) -> dict[str, Any]:
    run_dir = Path(run["run_dir"])
    manifest = load_json(run_dir / "manifest_snapshot.json")
    pack_dir = Path(manifest["pack"])
    training = load_jsonl(pack_dir / "training_examples.jsonl")
    tasks = load_json(pack_dir / "heldout_tasks.json")["tasks"]
    records = load_jsonl(run_dir / "records.jsonl")
    integrity = _record_integrity(run_dir, tasks, records)
    train_texts = [{"id": str(row.get("id", "")), "text": _training_text(row), "input": str(row.get("input", ""))} for row in training]
    train_all = norm("\n".join(item["text"] for item in train_texts))

    training_ids = {str(row.get("id", "")) for row in training}
    heldout_ids = {task["id"] for task in tasks}
    id_overlap = sorted(training_ids & heldout_ids)
    exact_leaks = []
    near_duplicates = []
    answer_leaks = []

    for task in tasks:
        for field in ("id", "title", "prompt"):
            value = str(task.get(field, "")).strip()
            if value and norm(value) in train_all:
                exact_leaks.append({"task_id": task["id"], "field": field, "value": value[:180]})
        held_text = _heldout_prompt_text(task)
        for train in train_texts:
            tj = token_jaccard(held_text, train["input"])
            sr = seq_ratio(held_text, train["input"])
            if tj >= near_jaccard_threshold or sr >= near_sequence_threshold:
                near_duplicates.append({
                    "heldout_id": task["id"],
                    "training_id": train["id"],
                    "token_jaccard": tj,
                    "sequence_ratio": sr,
                })
        for probe in _answer_probes(task):
            value = norm(probe["value"])
            if value and len(value) >= 3 and value in train_all:
                answer_leaks.append({
                    "task_id": task["id"],
                    "kind": probe["kind"],
                    "value": probe["value"][:180],
                })

    passed = (
        not id_overlap
        and not exact_leaks
        and not near_duplicates
        and not answer_leaks
        and not integrity["unknown_record_tasks"]
        and not integrity["missing_record_tasks"]
        and not integrity["duplicate_record_tasks"]
    )
    return {
        "domain": run["domain"],
        "run_dir": str(run_dir),
        "pack_dir": str(pack_dir),
        "kind": "domain_pack",
        "training_examples": len(training),
        "heldout_tasks": len(tasks),
        "record_integrity": integrity,
        "train_heldout_id_overlap": id_overlap,
        "exact_leaks": exact_leaks,
        "near_duplicates": near_duplicates,
        "answer_leaks": answer_leaks,
        "passed": passed,
    }


def _contract_cases(contract_id: str, split: str) -> list[dict[str, Any]]:
    key = "train_cases" if split == "train" else "heldout_cases"
    return [
        {
            "id": f"{contract_id}_{case_id}",
            "contract_id": contract_id,
            "prompt": prompt,
            "input": inputs,
        }
        for case_id, prompt, inputs in CONTRACTS[contract_id][key]
    ]


def _input_signature(case: dict[str, Any]) -> str:
    return json.dumps(case.get("input", {}), sort_keys=True, separators=(",", ":"))


def audit_tool_contract_run(
    run: dict[str, Any],
    *,
    near_jaccard_threshold: float,
    near_sequence_threshold: float,
) -> dict[str, Any]:
    run_dir = Path(run["run_dir"])
    config = load_json(run_dir / "probe_config.json")
    records = load_jsonl(run_dir / "records.jsonl")
    contract_ids = config.get("contracts", [])
    train_cases = [case for contract_id in contract_ids for case in _contract_cases(contract_id, "train")]
    heldout_cases = [case for contract_id in contract_ids for case in _contract_cases(contract_id, "heldout")]
    train_ids = {case["id"] for case in train_cases}
    heldout_ids = {case["id"] for case in heldout_cases}
    record_ids = [rec["task_id"] for rec in records]
    train_inputs = {_input_signature(case): case["id"] for case in train_cases}
    input_overlap = [
        {"heldout_id": case["id"], "training_id": train_inputs[_input_signature(case)], "input": case["input"]}
        for case in heldout_cases
        if _input_signature(case) in train_inputs
    ]
    prompt_overlap = []
    near_duplicates = []
    for heldout in heldout_cases:
        for train in train_cases:
            if norm(heldout["prompt"]) == norm(train["prompt"]):
                prompt_overlap.append({"heldout_id": heldout["id"], "training_id": train["id"]})
            tj = token_jaccard(heldout["prompt"], train["prompt"])
            sr = seq_ratio(heldout["prompt"], train["prompt"])
            if tj >= near_jaccard_threshold and sr >= near_sequence_threshold:
                near_duplicates.append({
                    "heldout_id": heldout["id"],
                    "training_id": train["id"],
                    "token_jaccard": tj,
                    "sequence_ratio": sr,
                })
    integrity = {
        "unknown_record_tasks": sorted(set(record_ids) - heldout_ids),
        "missing_record_tasks": sorted(heldout_ids - set(record_ids)),
        "duplicate_record_tasks": sorted({task_id for task_id in record_ids if record_ids.count(task_id) > 1}),
        "record_count": len(record_ids),
        "heldout_count": len(heldout_ids),
    }
    id_overlap = sorted(train_ids & heldout_ids)
    config_overlap = sorted(set(config.get("train_ids", [])) & set(config.get("heldout_ids", [])))
    passed = (
        not id_overlap
        and not config_overlap
        and not input_overlap
        and not prompt_overlap
        and not near_duplicates
        and not integrity["unknown_record_tasks"]
        and not integrity["missing_record_tasks"]
        and not integrity["duplicate_record_tasks"]
    )
    return {
        "domain": run["domain"],
        "run_dir": str(run_dir),
        "kind": "tool_contract",
        "contracts": contract_ids,
        "training_examples": len(train_cases),
        "heldout_tasks": len(heldout_cases),
        "record_integrity": integrity,
        "train_heldout_id_overlap": id_overlap,
        "config_train_heldout_overlap": config_overlap,
        "input_tuple_overlap": input_overlap,
        "prompt_overlap": prompt_overlap,
        "near_duplicates": near_duplicates,
        "answer_leaks": [],
        "passed": passed,
    }


def audit_matrix(
    matrix: dict[str, Any],
    *,
    near_jaccard_threshold: float = 0.88,
    near_sequence_threshold: float = 0.92,
) -> dict[str, Any]:
    runs = []
    for run in matrix["runs"]:
        run_dir = Path(run["run_dir"])
        records = load_jsonl(run_dir / "records.jsonl")
        if records and "base_tool" in records[0].get("lanes", {}):
            runs.append(
                audit_tool_contract_run(
                    run,
                    near_jaccard_threshold=near_jaccard_threshold,
                    near_sequence_threshold=near_sequence_threshold,
                )
            )
        else:
            runs.append(
                audit_pack_run(
                    run,
                    near_jaccard_threshold=near_jaccard_threshold,
                    near_sequence_threshold=near_sequence_threshold,
                )
            )

    def count(key: str) -> int:
        return sum(len(run.get(key, [])) for run in runs)

    integrity_failures = [
        {
            "domain": run["domain"],
            "record_integrity": run["record_integrity"],
        }
        for run in runs
        if run["record_integrity"]["unknown_record_tasks"]
        or run["record_integrity"]["missing_record_tasks"]
        or run["record_integrity"]["duplicate_record_tasks"]
    ]
    checks = [
        check(
            "record_split_integrity",
            not integrity_failures,
            integrity_failures,
        ),
        check(
            "no_train_heldout_id_overlap",
            count("train_heldout_id_overlap") == 0
            and count("config_train_heldout_overlap") == 0,
            {
                "id_overlap": count("train_heldout_id_overlap"),
                "tool_config_overlap": count("config_train_heldout_overlap"),
            },
        ),
        check(
            "no_exact_prompt_title_or_prompt_overlap",
            count("exact_leaks") == 0 and count("prompt_overlap") == 0,
            {"exact_pack_leaks": count("exact_leaks"), "tool_prompt_overlap": count("prompt_overlap")},
        ),
        check(
            "no_high_similarity_train_heldout_prompts",
            count("near_duplicates") == 0,
            {
                "near_duplicate_count": count("near_duplicates"),
                "token_jaccard_threshold": near_jaccard_threshold,
                "sequence_threshold": near_sequence_threshold,
            },
            "This is lexical near-duplicate screening, not a proof of all semantic independence.",
        ),
        check(
            "no_hidden_answer_row_leaks",
            count("answer_leaks") == 0,
            {"answer_leak_count": count("answer_leaks")},
            "Checks exact required rows, claim/workstream IDs, and expected fact strings against training examples.",
        ),
        check(
            "tool_contract_inputs_disjoint",
            count("input_tuple_overlap") == 0,
            {"input_tuple_overlap": count("input_tuple_overlap")},
        ),
    ]
    passed = all(item["passed"] for item in checks)
    return {
        "status": "split_contamination_audit_passed" if passed else "split_contamination_audit_failed",
        "passed": passed,
        "criteria": {
            "near_jaccard_threshold": near_jaccard_threshold,
            "near_sequence_threshold": near_sequence_threshold,
        },
        "aggregate": {
            "runs": len(runs),
            "domain_pack_runs": sum(run["kind"] == "domain_pack" for run in runs),
            "tool_contract_runs": sum(run["kind"] == "tool_contract" for run in runs),
            "training_examples": sum(run["training_examples"] for run in runs),
            "heldout_tasks": sum(run["heldout_tasks"] for run in runs),
            "record_tasks": sum(run["record_integrity"]["record_count"] for run in runs),
            "near_duplicate_count": count("near_duplicates"),
            "answer_leak_count": count("answer_leaks"),
            "exact_leak_count": count("exact_leaks") + count("prompt_overlap"),
            "input_tuple_overlap_count": count("input_tuple_overlap"),
        },
        "checks": checks,
        "runs": runs,
        "caveat": (
            "This strengthens split hygiene beyond exact prompt/title checks. "
            "It remains a lexical and exact-answer audit, not a complete semantic no-overfit proof."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    agg = payload["aggregate"]
    lines = [
        "# Split Contamination Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Runs: `{agg['runs']}`",
        f"- Record tasks: `{agg['record_tasks']}`",
        f"- Training examples inspected: `{agg['training_examples']}`",
        f"- Held-out tasks inspected: `{agg['heldout_tasks']}`",
        f"- Near duplicates: `{agg['near_duplicate_count']}`",
        f"- Exact leaks: `{agg['exact_leak_count']}`",
        f"- Answer leaks: `{agg['answer_leak_count']}`",
        f"- Tool input overlaps: `{agg['input_tuple_overlap_count']}`",
        f"- Caveat: {payload['caveat']}",
        "",
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ]
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")

    lines.extend([
        "",
        "## Runs",
        "",
        "| domain | kind | training | held-out | records | exact leaks | near duplicates | answer leaks | input overlaps | passed |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ])
    for run in payload["runs"]:
        lines.append(
            f"| `{run['domain']}` | `{run['kind']}` | {run['training_examples']} | {run['heldout_tasks']} | "
            f"{run['record_integrity']['record_count']} | "
            f"{len(run.get('exact_leaks', [])) + len(run.get('prompt_overlap', []))} | "
            f"{len(run.get('near_duplicates', []))} | {len(run.get('answer_leaks', []))} | "
            f"{len(run.get('input_tuple_overlap', []))} | `{run['passed']}` |"
        )
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", default="docs/runs/v69_domain_learning_proof_matrix_20260630.json")
    ap.add_argument("--near-jaccard-threshold", type=float, default=0.88)
    ap.add_argument("--near-sequence-threshold", type=float, default=0.92)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    payload = audit_matrix(
        load_json(Path(args.matrix)),
        near_jaccard_threshold=args.near_jaccard_threshold,
        near_sequence_threshold=args.near_sequence_threshold,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"passed": payload["passed"], "status": payload["status"]}, indent=2))


if __name__ == "__main__":
    main()
