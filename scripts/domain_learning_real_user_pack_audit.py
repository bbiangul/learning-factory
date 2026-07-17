"""Audit whether a domain pack is real/anonymized user-material ready."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


MANIFEST_NAME = "user_domain_manifest.json"
SUPPORTED_SOURCE_EXTENSIONS = {".md", ".pdf"}
SUPPORTED_REQUESTED_ARTIFACTS = {"docx", "html", "md", "pdf", "pptx", "xlsx"}
REAL_MATERIAL_STATUSES = {
    "real_anonymized",
    "real_user_authorized",
    "real_licensed_user_material",
}
ACCEPTED_SOURCE_ORIGINS = {
    "client_supplied",
    "customer_supplied",
    "domain_owner_supplied",
    "licensed_user_material",
    "user_supplied",
}
FORBIDDEN_IDENTITY_TOKENS = {
    "demo",
    "example",
    "fake",
    "placeholder",
    "replace",
    "sample",
    "synthetic",
    "test",
    "your",
}
ACTION_VERBS = re.compile(r"\b(prepare|create|write|draft|produce|build|return|include)\b", re.IGNORECASE)
PII_PATTERNS = {
    "email": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "credit_card_like": re.compile(r"\b(?:\d[ -]*?){13,16}\b"),
    "phone_like": re.compile(r"\b(?:\+?1[ .-]?)?(?:\(?\d{3}\)?[ .-]?)\d{3}[ .-]?\d{4}\b"),
    "br_cpf_like": re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"),
    "br_cnpj_like": re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b"),
}
PLACEHOLDER_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"\breplace with\b",
        r"\bplaceholder\b",
        r"\bdescribe how\b",
        r"<your_real_pack>",
        r"\byour_real_pack\b",
    ]
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def check(name: str, passed: bool, evidence: Any, caveat: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "passed": bool(passed),
        "evidence": evidence,
        "caveat": caveat,
    }


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def _text_files(pack_dir: Path, paths: list[Path]) -> list[tuple[str, str]]:
    texts: list[tuple[str, str]] = []
    for path in paths:
        if path.suffix.lower() in {".md", ".txt", ".json", ".jsonl", ".csv"}:
            texts.append((str(path.relative_to(pack_dir)), path.read_text(errors="ignore")))
    return texts


def _scan_pii(pack_dir: Path, paths: list[Path]) -> dict[str, list[str]]:
    findings: dict[str, list[str]] = {}
    for rel_path, text in _text_files(pack_dir, paths):
        names = [name for name, pattern in PII_PATTERNS.items() if pattern.search(text)]
        if names:
            findings[rel_path] = names
    return findings


def _scan_placeholders(pack_dir: Path, paths: list[Path]) -> list[str]:
    findings = []
    for rel_path, text in _text_files(pack_dir, paths):
        if any(pattern.search(text) for pattern in PLACEHOLDER_PATTERNS):
            findings.append(rel_path)
    return sorted(findings)


def _duplicate_values(values: list[str]) -> list[str]:
    return sorted({value for value in values if values.count(value) > 1})


def _words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9_'-]+", text or "")


def _content_tokens(text: str) -> set[str]:
    return {
        token.lower()
        for token in _words(text)
        if len(token) >= 3
        and token.lower()
        not in {
            "and",
            "are",
            "for",
            "from",
            "into",
            "not",
            "the",
            "this",
            "that",
            "with",
            "your",
        }
    }


def _identity_tokens(value: str) -> set[str]:
    return {token.lower() for token in re.findall(r"[a-z0-9]+", value or "")}


def _manifest_identity_issues(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    issues = []
    for field in ("domain_id", "user_role"):
        value = str(manifest.get(field, "")).strip()
        tokens = _identity_tokens(value)
        if not value:
            issues.append({"field": field, "issue": "missing"})
        elif tokens & FORBIDDEN_IDENTITY_TOKENS:
            issues.append({
                "field": field,
                "issue": "placeholder_or_demo_token",
                "tokens": sorted(tokens & FORBIDDEN_IDENTITY_TOKENS),
                "value": value,
            })
    return issues


def _source_content_issues(pack_dir: Path, sources: list[Path], *, min_source_words: int) -> list[dict[str, Any]]:
    issues = []
    for path in sources:
        if path.suffix.lower() not in {".md", ".txt", ".json", ".jsonl", ".csv"}:
            continue
        word_count = len(_words(path.read_text(errors="ignore")))
        if word_count < min_source_words:
            issues.append({
                "path": str(path.relative_to(pack_dir)),
                "issue": "source_too_short",
                "words": word_count,
                "minimum": min_source_words,
            })
    return issues


def _source_word_counts(sources: list[Path]) -> dict[str, int]:
    return {
        str(path): len(_words(path.read_text(errors="ignore")))
        for path in sources
        if path.suffix.lower() in {".md", ".txt", ".json", ".jsonl", ".csv"}
    }


def _source_diversity_issues(
    pack_dir: Path,
    sources: list[Path],
    *,
    max_source_similarity: float,
) -> list[dict[str, Any]]:
    text_sources = [
        path
        for path in sources
        if path.suffix.lower() in {".md", ".txt", ".json", ".jsonl", ".csv"}
    ]
    issues = []
    for index, left in enumerate(text_sources):
        left_text = left.read_text(errors="ignore")
        for right in text_sources[index + 1:]:
            score = _token_jaccard(left_text, right.read_text(errors="ignore"))
            if score >= max_source_similarity:
                issues.append({
                    "left": str(left.relative_to(pack_dir)),
                    "right": str(right.relative_to(pack_dir)),
                    "similarity": round(score, 3),
                    "maximum": max_source_similarity,
                })
    return issues


def _token_jaccard(left: str, right: str) -> float:
    left_tokens = _content_tokens(left)
    right_tokens = _content_tokens(right)
    if not left_tokens or not right_tokens:
        return 0.0
    return len(left_tokens & right_tokens) / len(left_tokens | right_tokens)


def _near_overlap_issues(
    training: list[dict[str, Any]],
    tasks: list[dict[str, Any]],
    *,
    threshold: float,
) -> list[dict[str, Any]]:
    issues = []
    for row in training:
        training_texts = {
            "training_input": str(row.get("input", "")),
            "training_output": str(row.get("ideal_output", "")),
        }
        for task in tasks:
            heldout_texts = {
                "heldout_prompt": str(task.get("prompt", "")),
                "heldout_title": str(task.get("title", "")),
            }
            for training_field, training_text in training_texts.items():
                for heldout_field, heldout_text in heldout_texts.items():
                    score = _token_jaccard(training_text, heldout_text)
                    if score >= threshold:
                        issues.append({
                            "training_id": str(row.get("id", "")),
                            "heldout_id": str(task.get("id", "")),
                            "training_field": training_field,
                            "heldout_field": heldout_field,
                            "similarity": round(score, 3),
                            "threshold": threshold,
                        })
    return issues


def _required_task_field_issues(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    required_fields = {"id", "title", "prompt", "rubric", "requested_artifacts"}
    issues = []
    for task in tasks:
        missing = sorted(required_fields - set(task))
        if missing:
            issues.append({"id": task.get("id", ""), "missing": missing})
    return issues


def _gdp_style_task_issues(
    tasks: list[dict[str, Any]],
    *,
    min_prompt_words: int,
    min_rubric_items: int,
) -> list[dict[str, Any]]:
    issues = []
    for task in tasks:
        task_issues = []
        prompt = str(task.get("prompt", ""))
        prompt_words = len(_words(prompt))
        requested_artifacts = task.get("requested_artifacts") or []
        unsupported_artifacts = sorted(
            str(kind).lower()
            for kind in requested_artifacts
            if str(kind).lower() not in SUPPORTED_REQUESTED_ARTIFACTS
        )
        rubric = task.get("rubric") or []
        if prompt_words < min_prompt_words:
            task_issues.append({
                "issue": "prompt_too_short",
                "prompt_words": prompt_words,
                "minimum": min_prompt_words,
            })
        if not ACTION_VERBS.search(prompt):
            task_issues.append({"issue": "missing_action_verb"})
        if not requested_artifacts:
            task_issues.append({"issue": "missing_requested_artifacts"})
        if unsupported_artifacts:
            task_issues.append({
                "issue": "unsupported_requested_artifacts",
                "artifacts": unsupported_artifacts,
                "supported": sorted(SUPPORTED_REQUESTED_ARTIFACTS),
            })
        if len(rubric) < min_rubric_items:
            task_issues.append({
                "issue": "rubric_too_shallow",
                "rubric_items": len(rubric),
                "minimum": min_rubric_items,
            })
        if task_issues:
            issues.append({"id": task.get("id", ""), "title": task.get("title", ""), "issues": task_issues})
    return issues


def _required_training_field_issues(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    required_fields = {"id", "input", "ideal_output"}
    issues = []
    for row in rows:
        missing = sorted(required_fields - set(row))
        if missing:
            issues.append({"id": row.get("id", ""), "missing": missing})
    return issues


def _overlap_issues(training: list[dict[str, Any]], tasks: list[dict[str, Any]]) -> list[dict[str, str]]:
    training_inputs = {str(row.get("input", "")).strip().lower(): str(row.get("id", "")) for row in training}
    training_outputs = {str(row.get("ideal_output", "")).strip().lower(): str(row.get("id", "")) for row in training}
    issues = []
    for task in tasks:
        prompt = str(task.get("prompt", "")).strip().lower()
        title = str(task.get("title", "")).strip().lower()
        if prompt and prompt in training_inputs:
            issues.append({"heldout_id": str(task.get("id", "")), "training_id": training_inputs[prompt], "field": "prompt"})
        if title and title in training_inputs:
            issues.append({"heldout_id": str(task.get("id", "")), "training_id": training_inputs[title], "field": "title"})
        if prompt and prompt in training_outputs:
            issues.append({"heldout_id": str(task.get("id", "")), "training_id": training_outputs[prompt], "field": "prompt_vs_output"})
    return issues


def audit_real_user_pack(
    pack_dir: Path,
    *,
    min_training_examples: int = 8,
    min_heldout_tasks: int = 16,
    min_source_files: int = 2,
    min_source_words: int = 40,
    min_total_source_words: int = 100,
    min_prompt_words: int = 8,
    min_rubric_items: int = 2,
    near_overlap_threshold: float = 0.82,
    max_source_similarity: float = 0.92,
) -> dict[str, Any]:
    manifest_path = pack_dir / MANIFEST_NAME
    training_path = pack_dir / "training_examples.jsonl"
    heldout_path = pack_dir / "heldout_tasks.json"
    source_dir = pack_dir / "source"
    required_files = {
        MANIFEST_NAME: manifest_path.exists(),
        "training_examples.jsonl": training_path.exists(),
        "heldout_tasks.json": heldout_path.exists(),
        "source/": source_dir.exists() and source_dir.is_dir(),
    }
    checks = [check("required_files_present", all(required_files.values()), required_files)]
    if not all(required_files.values()):
        return {
            "status": "real_user_pack_not_ready",
            "passed": False,
            "goal_requirement_satisfied": False,
            "pack_dir": str(pack_dir),
            "checks": checks,
            "next_action": "Create a real/anonymized user-domain pack with manifest, sources, training examples, and frozen held-out tasks.",
        }

    manifest = _read_json(manifest_path)
    training = load_jsonl(training_path)
    heldout = _read_json(heldout_path)
    tasks = heldout.get("tasks", [])
    source_files = sorted(path for path in source_dir.iterdir() if path.is_file())
    supported_sources = [path for path in source_files if path.suffix.lower() in SUPPORTED_SOURCE_EXTENSIONS]
    all_text_paths = [manifest_path, training_path, heldout_path, *source_files]

    material_status = str(manifest.get("material_status", ""))
    source_origin = str(manifest.get("source_origin", ""))
    anonymization = manifest.get("anonymization", {})
    consent = manifest.get("consent", {})
    split_policy = str(manifest.get("split_policy", "")).lower()

    training_ids = [str(row.get("id", "")) for row in training]
    task_ids = [str(task.get("id", "")) for task in tasks]
    manifest_identity_issues = _manifest_identity_issues(manifest)
    source_content_issues = _source_content_issues(
        pack_dir,
        supported_sources,
        min_source_words=min_source_words,
    )
    source_word_counts = _source_word_counts(supported_sources)
    total_source_words = sum(source_word_counts.values())
    source_diversity_issues = _source_diversity_issues(
        pack_dir,
        supported_sources,
        max_source_similarity=max_source_similarity,
    )
    pii_findings = _scan_pii(pack_dir, all_text_paths)
    placeholder_findings = _scan_placeholders(pack_dir, all_text_paths)
    overlap_issues = _overlap_issues(training, tasks)
    near_overlap_issues = _near_overlap_issues(
        training,
        tasks,
        threshold=near_overlap_threshold,
    )
    gdp_style_task_issues = _gdp_style_task_issues(
        tasks,
        min_prompt_words=min_prompt_words,
        min_rubric_items=min_rubric_items,
    )

    checks.extend([
        check(
            "manifest_declares_real_or_anonymized_user_material",
            material_status in REAL_MATERIAL_STATUSES,
            {
                "material_status": material_status,
                "accepted": sorted(REAL_MATERIAL_STATUSES),
            },
        ),
        check(
            "manifest_identity_is_specific_and_non_demo",
            not manifest_identity_issues,
            {
                "domain_id": manifest.get("domain_id", ""),
                "user_role": manifest.get("user_role", ""),
                "issues": manifest_identity_issues,
                "forbidden_tokens": sorted(FORBIDDEN_IDENTITY_TOKENS),
            },
            "This rejects template/demo/synthetic identities; it still relies on the user's attestation for truthfulness.",
        ),
        check(
            "source_origin_attested",
            source_origin in ACCEPTED_SOURCE_ORIGINS,
            {
                "source_origin": source_origin,
                "accepted": sorted(ACCEPTED_SOURCE_ORIGINS),
            },
        ),
        check(
            "anonymization_attested",
            bool(anonymization.get("attestation")),
            {
                "attestation": anonymization.get("attestation"),
                "method": anonymization.get("method", ""),
                "removed_identifiers": anonymization.get("removed_identifiers", []),
            },
        ),
        check(
            "eval_consent_attested",
            bool(consent.get("permission_to_use_for_eval")),
            {"permission_to_use_for_eval": consent.get("permission_to_use_for_eval")},
        ),
        check(
            "frozen_split_policy_declared",
            all(token in split_policy for token in ["heldout", "training"])
            and any(token in split_policy for token in ["frozen", "excluded", "not used"]),
            {"split_policy": manifest.get("split_policy", "")},
        ),
        check(
            "source_files_supported_and_sufficient",
            len(supported_sources) >= min_source_files,
            {
                "supported_source_files": [str(path.relative_to(pack_dir)) for path in supported_sources],
                "all_source_files": [str(path.relative_to(pack_dir)) for path in source_files],
                "minimum": min_source_files,
                "supported_extensions": sorted(SUPPORTED_SOURCE_EXTENSIONS),
            },
            "Current domain trial loader directly supports markdown and PDF sources.",
        ),
        check(
            "source_files_are_substantive_not_stubs",
            not source_content_issues and total_source_words >= min_total_source_words,
            {
                "issues": source_content_issues,
                "minimum_words_per_text_source": min_source_words,
                "total_text_source_words": total_source_words,
                "minimum_total_text_source_words": min_total_source_words,
                "text_source_word_counts": {
                    str(Path(path).relative_to(pack_dir)): count
                    for path, count in source_word_counts.items()
                },
            },
            "This prevents tiny note files from satisfying the real-user material gate.",
        ),
        check(
            "source_files_are_not_near_duplicates",
            not source_diversity_issues,
            {
                "issues": source_diversity_issues,
                "max_source_similarity": max_source_similarity,
            },
            "This prevents duplicated source files from inflating the apparent depth of user material.",
        ),
        check(
            "training_examples_sufficient",
            len(training) >= min_training_examples,
            {"training_examples": len(training), "minimum": min_training_examples},
        ),
        check(
            "heldout_tasks_sufficient_for_goal_proof",
            len(tasks) >= min_heldout_tasks,
            {"heldout_tasks": len(tasks), "minimum": min_heldout_tasks},
            "A smaller pack can be useful for pilot work, but not enough for the external-validity goal proof.",
        ),
        check(
            "training_schema_complete",
            not _required_training_field_issues(training),
            {"issues": _required_training_field_issues(training)},
        ),
        check(
            "heldout_schema_complete",
            not _required_task_field_issues(tasks),
            {"issues": _required_task_field_issues(tasks)},
        ),
        check(
            "heldout_tasks_are_gdp_style_work_samples",
            not gdp_style_task_issues and bool(tasks),
            {
                "issues": gdp_style_task_issues[:20],
                "heldout_tasks": len(tasks),
                "criteria": {
                    "min_prompt_words": min_prompt_words,
                    "min_rubric_items": min_rubric_items,
                    "supported_requested_artifacts": sorted(SUPPORTED_REQUESTED_ARTIFACTS),
                },
            },
            "This is a pre-proof task-quality gate; final GDP-style proof still depends on generated artifacts and validators.",
        ),
        check(
            "unique_training_and_heldout_ids",
            not _duplicate_values(training_ids) and not _duplicate_values(task_ids) and not (set(training_ids) & set(task_ids)),
            {
                "duplicate_training_ids": _duplicate_values(training_ids),
                "duplicate_heldout_ids": _duplicate_values(task_ids),
                "cross_split_id_overlap": sorted(set(training_ids) & set(task_ids)),
            },
        ),
        check(
            "no_exact_prompt_or_title_overlap",
            not overlap_issues,
            {"overlap_issues": overlap_issues},
        ),
        check(
            "no_near_duplicate_training_heldout_overlap",
            not near_overlap_issues,
            {
                "near_overlap_issues": near_overlap_issues[:20],
                "threshold": near_overlap_threshold,
            },
            "Token-overlap screening reduces leakage risk but does not prove semantic independence.",
        ),
        check(
            "no_obvious_raw_pii_patterns",
            not pii_findings,
            {"pii_findings": pii_findings},
            "Regex scan is not a privacy guarantee; it only catches obvious raw identifiers.",
        ),
        check(
            "no_template_placeholders",
            not placeholder_findings,
            {"placeholder_files": placeholder_findings},
        ),
    ])

    passed = all(item["passed"] for item in checks)
    return {
        "status": "real_user_pack_ready" if passed else "real_user_pack_not_ready",
        "passed": passed,
        "goal_requirement_satisfied": passed,
        "pack_dir": str(pack_dir),
        "criteria": {
            "min_training_examples": min_training_examples,
            "min_heldout_tasks": min_heldout_tasks,
            "min_source_files": min_source_files,
            "min_source_words": min_source_words,
            "min_total_source_words": min_total_source_words,
            "min_prompt_words": min_prompt_words,
            "min_rubric_items": min_rubric_items,
            "near_overlap_threshold": near_overlap_threshold,
            "max_source_similarity": max_source_similarity,
        },
        "summary": {
            "material_status": material_status,
            "source_origin": source_origin,
            "source_files": len(source_files),
            "supported_source_files": len(supported_sources),
            "total_text_source_words": total_source_words,
            "training_examples": len(training),
            "heldout_tasks": len(tasks),
            "gdp_style_ready_heldout_tasks": len(tasks) - len(gdp_style_task_issues),
        },
        "checks": checks,
        "next_action": (
            "Run this pack through the proof matrix, provenance audit, layer-isolation audit, and claim-boundary audit."
            if passed
            else "Provide a real/anonymized user-domain pack that satisfies every intake check before claiming external-validity evidence."
        ),
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# Real User Domain Pack Intake Audit",
        "",
        f"- Status: `{payload['status']}`",
        f"- Passed: `{payload['passed']}`",
        f"- Goal requirement satisfied: `{payload['goal_requirement_satisfied']}`",
        f"- Pack: `{payload['pack_dir']}`",
        f"- Next action: {payload['next_action']}",
        "",
    ]
    if "summary" in payload:
        lines.extend([
            "## Summary",
            "",
            f"- Material status: `{payload['summary']['material_status']}`",
            f"- Source origin: `{payload['summary'].get('source_origin')}`",
            f"- Source files: {payload['summary']['source_files']}",
            f"- Supported source files: {payload['summary']['supported_source_files']}",
            f"- Total text source words: {payload['summary'].get('total_text_source_words')}",
            f"- Training examples: {payload['summary']['training_examples']}",
            f"- Held-out tasks: {payload['summary']['heldout_tasks']}",
            f"- GDP-style ready held-out tasks: {payload['summary'].get('gdp_style_ready_heldout_tasks')}",
            "",
        ])
    lines.extend([
        "## Checks",
        "",
        "| check | passed | evidence | caveat |",
        "|---|---|---|---|",
    ])
    for item in payload["checks"]:
        evidence = json.dumps(item["evidence"], sort_keys=True)
        if len(evidence) > 260:
            evidence = evidence[:257] + "..."
        lines.append(f"| `{item['name']}` | `{item['passed']}` | `{evidence}` | {item.get('caveat') or ''} |")
    path.write_text("\n".join(lines).rstrip() + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack-dir", required=True)
    ap.add_argument("--min-training-examples", type=int, default=8)
    ap.add_argument("--min-heldout-tasks", type=int, default=16)
    ap.add_argument("--min-source-files", type=int, default=2)
    ap.add_argument("--min-source-words", type=int, default=40)
    ap.add_argument("--min-total-source-words", type=int, default=100)
    ap.add_argument("--min-prompt-words", type=int, default=8)
    ap.add_argument("--min-rubric-items", type=int, default=2)
    ap.add_argument("--near-overlap-threshold", type=float, default=0.82)
    ap.add_argument("--max-source-similarity", type=float, default=0.92)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    payload = audit_real_user_pack(
        Path(args.pack_dir),
        min_training_examples=args.min_training_examples,
        min_heldout_tasks=args.min_heldout_tasks,
        min_source_files=args.min_source_files,
        min_source_words=args.min_source_words,
        min_total_source_words=args.min_total_source_words,
        min_prompt_words=args.min_prompt_words,
        min_rubric_items=args.min_rubric_items,
        near_overlap_threshold=args.near_overlap_threshold,
        max_source_similarity=args.max_source_similarity,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    write_markdown(payload, out.with_suffix(".md"))
    print(f"wrote {out}")
    print(f"wrote {out.with_suffix('.md')}")
    print(json.dumps({"status": payload["status"], "passed": payload["passed"]}, indent=2))


if __name__ == "__main__":
    main()
