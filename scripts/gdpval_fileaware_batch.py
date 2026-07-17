"""Clean file-aware GDPval batch for the learning-factory proof.

This extends the proof beyond the exhausted text-only task tail. The base lane
gets only the task prompt. The factory lane gets extracted context from the
GDPval reference files plus the artifact/document tools.

The point is not weights-only learning; it is whole-system factory capability:
using local tools to read attachments, ground the response, and emit requested
files while preserving a frozen held-out manifest.

Recommended flow:

  PYTHONPATH=src .venv/bin/python scripts/gdpval_fileaware_batch.py \
    --make-manifest \
    --manifest docs/runs/gdpval_fileaware_manifest_20260627.json

  PYTHONPATH=src .venv/bin/python scripts/gdpval_fileaware_batch.py \
    --manifest docs/runs/gdpval_fileaware_manifest_20260627.json \
    --out-dir docs/runs/gdpval_fileaware_gemma4_20260627 \
    --stage generate

  LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src \
    .venv/bin/python scripts/gdpval_fileaware_batch.py \
    --manifest docs/runs/gdpval_fileaware_manifest_20260627.json \
    --out-dir docs/runs/gdpval_fileaware_gemma4_20260627 \
    --stage judge
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import random
import re
import statistics
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import unquote

from huggingface_hub import hf_hub_download  # noqa: E402

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.gdpval import _extract_text, judge_rubric  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gdpval_factory_batch import (  # noqa: E402
    artifact_file_count_labels,
    clean_artifact_markdown,
    create_artifacts,
    ensure_source_urls,
    repair_artifact_markdown,
    requested_artifacts,
    slug,
    stable_hash,
    validate_artifact_output,
)
from gdpval_factory_proof import chat, skill_text, structural_score  # noqa: E402


DEFAULT_MODEL = "google/gemma-4-E4B-it"
DEFAULT_JUDGE = os.environ.get("LC_JUDGE", "unsloth/gemma-3-12b-it")
DEFAULT_MANIFEST = "docs/runs/gdpval_fileaware_manifest_20260627.json"
DEFAULT_OUT_DIR = "docs/runs/gdpval_fileaware_gemma4_20260627"
CONTROL_LANES = [
    "base",
    "attachment_only",
    "attachment_artifact",
    "full_fileaware",
    "memory_fileaware",
    "selective_memory_fileaware",
]
UNSUPPORTED_OUTPUT_ARTIFACTS = {"audio", "mp4", "png", "zip"}
UNSUPPORTED_REFERENCE_EXTENSIONS = {
    ".gif",
    ".heic",
    ".iges",
    ".igs",
    ".jpeg",
    ".jpg",
    ".m4a",
    ".mov",
    ".mp3",
    ".mp4",
    ".png",
    ".stl",
    ".step",
    ".stp",
    ".wav",
    ".webp",
    ".zip",
}

# Handpicked before running the model: one-reference-file GDPval tasks with
# diverse occupations and requested artifact formats. These are fresh task IDs
# relative to the text-only proof manifests.
DEFAULT_TASK_IDS = [
    "1e5a1d7f-12c1-48c6-afd9-82257b3f2409",  # DOCX schedule from PDF
    "d4525420-a427-4ef2-b4e9-2dcc2d31b3b6",  # DOCX recommendation from XLSX
    "b39a5aa7-cd1b-47ad-b249-90afd22f8f21",  # XLSX model from XLSX
    "0ed38524-a4ad-405f-9dee-7b2252659aad",  # PDF+XLSX report from XLSX
    "4c4dc603-c21c-4284-8fb1-1b827c1fddf4",  # PDF summary from PDF
    "fd6129bd-f095-429b-873c-dcc3137be2c3",  # DOCX SOP from DOCX
    "8c8fc328-69fc-4559-a13f-82087baef0a1",  # DOCX script from DOCX
    "6436ff9e-c5f2-47ba-9aaa-49d89b0594ab",  # DOCX form redesign from DOCX
]


def load_tasks() -> list[dict[str, Any]]:
    from datasets import load_dataset

    return [dict(t) for t in load_dataset("openai/gdpval", split="train")]


def fileaware_tasks() -> list[dict[str, Any]]:
    return [task for task in load_tasks() if task.get("reference_files")]


def task_index() -> dict[str, dict[str, Any]]:
    return {task["task_id"]: task for task in load_tasks()}


def task_rubric(task: dict[str, Any]) -> list[dict[str, Any]]:
    try:
        return json.loads(task.get("rubric_json") or "[]")
    except json.JSONDecodeError:
        return []


def artifact_signature(task: dict[str, Any]) -> str:
    return "+".join(requested_artifacts(task["prompt"], task_rubric(task)))


def reference_file_extensions(task: dict[str, Any]) -> set[str]:
    return {
        Path(name).suffix.lower()
        for name in (task.get("reference_files") or [])
        if Path(name).suffix
    }


def unsupported_task_reasons(task: dict[str, Any]) -> list[str]:
    """Return reasons this task is outside the current clean factory scope.

    The factory can currently extract text from office/PDF-style attachments and
    can emit document/spreadsheet/deck artifacts. It does not yet handle media
    editing, image understanding, CAD/STEP geometry, or live web procurement.
    """
    reasons = []
    for kind in sorted(set(requested_artifacts(task["prompt"], task_rubric(task))) & UNSUPPORTED_OUTPUT_ARTIFACTS):
        reasons.append(f"unsupported_output:{kind}")
    for ext in sorted(reference_file_extensions(task) & UNSUPPORTED_REFERENCE_EXTENSIONS):
        reasons.append(f"unsupported_reference:{ext}")

    prompt = task.get("prompt", "")
    rubric_text = task.get("rubric_pretty") or task.get("rubric_json") or ""
    combined = f"{prompt}\n{rubric_text}".lower()
    live_web_patterns = [
        r"\buse a site such as\b",
        r"\bmlsli\.com\b",
        r"\bstock footage\b",
        r"\bpublicly available online\b",
        r"\bfind royalty-free\b",
        r"\bdrugs\.com\b",
        r"\bpage link for purchase\b",
        r"\bpurchase (?:url|link)s?\b",
        r"\buse any tool available on the internet\b",
        r"\bconduct seo research\b",
        r"\bnews articles?\b.{0,100}\b(?:link|links|linked|url|urls)\b",
        r"\bpeer-reviewed (?:journal )?articles?\b",
        r"\bpublished within the last \d+ years\b",
        r"\bpaywall\b",
        r"\bsave each article as a pdf\b",
    ]
    if any(re.search(pattern, combined) for pattern in live_web_patterns):
        reasons.append("requires_external_web")
    return reasons


def prior_manifest_task_ids(globs: list[str]) -> set[str]:
    ids: set[str] = set()
    for pattern in globs:
        for path in Path().glob(pattern):
            try:
                manifest = json.loads(path.read_text())
            except Exception:
                continue
            for case in manifest.get("cases", []):
                task_id = case.get("held_out_task_id")
                if task_id:
                    ids.add(task_id)
    return ids


def select_stratified_random_tasks(
    tasks: list[dict[str, Any]],
    *,
    n: int,
    seed: int,
    exclude_task_ids: set[str] | None = None,
    exclude_artifact_kinds: set[str] | None = None,
    exclude_unsupported_tasks: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Select a locked file-aware manifest with artifact-signature coverage.

    The first pass takes one task from each artifact signature, then fills the
    remaining slots randomly from the unused pool. This prevents another
    handpicked easy-lane proof while still making rare artifact formats visible.
    """
    exclude_task_ids = exclude_task_ids or set()
    exclude_artifact_kinds = exclude_artifact_kinds or set()
    unsupported_reason_counts: Counter[str] = Counter()
    candidates = []
    for task in tasks:
        if not task.get("reference_files") or task["task_id"] in exclude_task_ids:
            continue
        if set(requested_artifacts(task["prompt"], task_rubric(task))) & exclude_artifact_kinds:
            continue
        reasons = unsupported_task_reasons(task)
        if exclude_unsupported_tasks and reasons:
            unsupported_reason_counts.update(reasons)
            continue
        candidates.append(task)
    if len(candidates) < n:
        raise RuntimeError(f"only {len(candidates)} unused file-aware tasks available; requested {n}")

    rng = random.Random(seed)
    by_sig: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for task in candidates:
        by_sig[artifact_signature(task)].append(task)
    for sig_tasks in by_sig.values():
        sig_tasks.sort(key=lambda t: t["task_id"])
        rng.shuffle(sig_tasks)

    selected: list[dict[str, Any]] = []
    selected_ids: set[str] = set()
    signatures = sorted(by_sig, key=lambda sig: (len(by_sig[sig]), sig))
    if n >= len(signatures):
        for sig in signatures:
            task = by_sig[sig][0]
            selected.append(task)
            selected_ids.add(task["task_id"])

    remaining_pool = [task for task in candidates if task["task_id"] not in selected_ids]
    rng.shuffle(remaining_pool)
    selected.extend(remaining_pool[: max(0, n - len(selected))])

    metadata = {
        "selection_mode": "stratified_random",
        "seed": seed,
        "requested_n": n,
        "candidate_count": len(candidates),
        "excluded_count": len(exclude_task_ids),
        "excluded_artifact_kinds": sorted(exclude_artifact_kinds),
        "excluded_unsupported_tasks": exclude_unsupported_tasks,
        "unsupported_reason_counts": dict(sorted(unsupported_reason_counts.items())),
        "artifact_signature_counts": dict(sorted(Counter(artifact_signature(t) for t in candidates).items())),
        "selected_artifact_signature_counts": dict(sorted(Counter(artifact_signature(t) for t in selected).items())),
        "selected_occupation_counts": dict(sorted(Counter(t["occupation"] for t in selected).items())),
    }
    return selected, metadata


def hf_uri_to_path(uri: str) -> Path | None:
    match = re.match(r"hf://datasets/([^@]+)@\w+/(.+)", uri)
    if not match:
        return None
    try:
        return Path(hf_hub_download(
            repo_id=match.group(1),
            repo_type="dataset",
            filename=unquote(match.group(2)),
        ))
    except Exception as exc:
        print(f"[warn] failed to download {uri}: {exc}", flush=True)
        return None


def reference_context(task: dict[str, Any], *, per_file_chars: int, total_chars: int) -> tuple[str, list[dict[str, Any]]]:
    parts = []
    files = []
    for name, uri in zip(task.get("reference_files") or [], task.get("reference_file_hf_uris") or []):
        path = hf_uri_to_path(uri)
        text = _extract_text(str(path), max_chars=per_file_chars) if path else ""
        files.append({
            "name": name,
            "hf_uri": uri,
            "local_path": str(path) if path else "",
            "chars_extracted": len(text),
            "sha16": stable_hash(text) if text else "",
        })
        if text:
            parts.append(f"### {Path(name).name}\n{text[:per_file_chars]}")
        else:
            parts.append(f"### {Path(name).name}\n[No text extracted from this attachment.]")
        if sum(len(p) for p in parts) >= total_chars:
            break
    context = "\n\n".join(parts)[:total_chars]
    return context, files


def make_manifest(args: argparse.Namespace) -> None:
    by_id = task_index()
    selection_metadata: dict[str, Any] = {}
    if args.task_ids:
        selected_tasks = [by_id[task_id] for task_id in args.task_ids]
        selection_rule = "Explicit task IDs provided by the operator before generation."
        selection_metadata = {"selection_mode": "explicit_task_ids", "requested_n": len(selected_tasks)}
    elif args.selection_mode == "stratified_random":
        exclude_globs = [] if args.include_used_fileaware else args.exclude_manifest_globs
        exclude_ids = prior_manifest_task_ids(exclude_globs)
        exclude_ids.update(args.exclude_task_ids or [])
        selected_tasks, selection_metadata = select_stratified_random_tasks(
            fileaware_tasks(),
            n=args.manifest_size,
            seed=args.manifest_seed,
            exclude_task_ids=exclude_ids,
            exclude_artifact_kinds=set(args.exclude_artifact_kinds or []),
            exclude_unsupported_tasks=args.exclude_unsupported_tasks,
        )
        selection_rule = (
            "Pre-registered stratified-random selection from unused attached-file GDPval tasks. "
            "One case per artifact signature is selected first where capacity allows, then the "
            "remaining slots are filled by seeded random sampling from the unused attached-file pool."
        )
    else:
        selected_tasks = [by_id[task_id] for task_id in DEFAULT_TASK_IDS]
        selection_rule = (
            "Legacy preselected fresh GDPval tasks with reference files, one attachment "
            "where possible, diverse occupations, and requested DOCX/PDF/XLSX artifacts. "
            "Use --selection-mode stratified_random for reviewer-grade manifests."
        )

    cases = []
    for task in selected_tasks:
        rubric = task_rubric(task)
        ref_context, ref_files = reference_context(
            task,
            per_file_chars=args.per_file_chars,
            total_chars=args.total_context_chars,
        )
        cases.append({
            "occupation": task["occupation"],
            "held_out_task_id": task["task_id"],
            "held_out_prompt_hash": stable_hash(task["prompt"]),
            "held_out_rubric_hash": stable_hash(task["rubric_json"] or ""),
            "reference_file_names": task.get("reference_files") or [],
            "reference_file_hf_uris": task.get("reference_file_hf_uris") or [],
            "reference_context_hash": stable_hash(ref_context),
            "reference_files_extracted": ref_files,
            "requested_artifacts": requested_artifacts(task["prompt"], rubric),
        })

    manifest = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "dataset": "openai/gdpval",
        "split": "train",
        "text_only": False,
        "manifest_size": len(cases),
        "selection_rule": selection_rule,
        "selection_metadata": selection_metadata,
        "lanes": CONTROL_LANES,
        "lane_definitions": {
            "base": "prompt only; no attachment extracts; no artifact tools",
            "attachment_only": "prompt plus extracted attachment context; no artifact tools",
            "attachment_artifact": "prompt plus extracted attachment context plus minimal artifact wrapper/tools",
            "full_fileaware": "prompt plus extracted attachment context plus generic document skill plus artifact tools",
            "memory_fileaware": (
                "full_fileaware plus a general learning-factory memory file distilled "
                "from prior failure classes; no task-specific prior answers"
            ),
            "selective_memory_fileaware": (
                "full_fileaware plus only task-relevant lessons retrieved from the "
                "general learning-factory memory file; no task-specific prior answers"
            ),
        },
        "leakage_policy": {
            "held_out_prompt_used_for": ["all lane generation", "grading"],
            "reference_files_used_for": [
                "attachment_only generation",
                "attachment_artifact generation",
                "full_fileaware generation",
                "memory_fileaware generation",
                "selective_memory_fileaware generation",
            ],
            "memory_file_used_for": ["memory_fileaware generation", "selective_memory_fileaware generation"],
            "adapter_training": "none",
            "per_case_prompt_repairs_after_viewing_outputs": False,
        },
        "cases": cases,
    }
    path = Path(args.manifest)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2))
    print(f"wrote manifest: {path} ({len(cases)} file-aware cases)")


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def unload_model(llm: TransformersLLM) -> None:
    try:
        llm.set_adapter(None)
    except Exception:
        pass
    del llm
    gc.collect()
    try:
        import torch

        if hasattr(torch, "mps") and torch.backends.mps.is_available():
            torch.mps.empty_cache()
    except Exception:
        pass


def attachment_prompt(task: dict[str, Any], ref_context: str) -> str:
    return (
        task["prompt"]
        + "\n\nATTACHED FILE EXTRACTS (use these as the source of truth for the attached files):\n"
        + ref_context
    )


def artifact_contract(prompt: str = "", rubric: list[dict[str, Any]] | None = None) -> str:
    lines = [
        "\n\nDELIVERABLE CONTRACT:\n"
        "- Write the final deliverable content directly.",
        "- The system will convert your answer into the requested external file format.",
        "- If multiple separate files are requested, write each as a separate section beginning "
        "`## Deliverable N: <file name or role>`.",
    ]
    role_labels = artifact_file_count_labels(prompt, rubric)
    if role_labels:
        role_text = "; ".join(
            f"{kind.upper()} roles: {', '.join(labels)}"
            for kind, labels in sorted(role_labels.items())
        )
        lines.append(f"- Separate-file roles required: {role_text}.")
        lines.append(
            "- For every separate-file role, write a complete standalone section with substantive "
            "body content; do not leave any required file as only a title or placeholder."
        )
    lines.extend([
        "- Do not say you cannot create, upload, attach, or provide files.",
        "- Do not include meta commentary about the environment.",
    ])
    return "\n".join(lines) + "\n"


def attachment_artifact_prompt(
    task: dict[str, Any],
    ref_context: str,
    rubric: list[dict[str, Any]] | None = None,
) -> str:
    return attachment_prompt(task, ref_context) + artifact_contract(task["prompt"], rubric)


def full_prompt(
    task: dict[str, Any],
    ref_context: str,
    skill: str,
    rubric: list[dict[str, Any]] | None = None,
) -> str:
    return attachment_prompt(task, ref_context) + skill + artifact_contract(task["prompt"], rubric)


def read_memory(path: str) -> str:
    if not path:
        return ""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"memory file not found: {path}")
    return p.read_text()


def memory_prompt(
    task: dict[str, Any],
    ref_context: str,
    skill: str,
    memory: str,
    rubric: list[dict[str, Any]] | None = None,
) -> str:
    memory_block = (
        "\n\nLEARNING FACTORY MEMORY (general lessons from previous failures; "
        "apply only when relevant, do not copy prior task content):\n"
        + memory.strip()
        + "\n"
        if memory.strip() else ""
    )
    return attachment_prompt(task, ref_context) + skill + memory_block + artifact_contract(task["prompt"], rubric)


def memory_sections(memory: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current = "General"
    for raw_line in memory.splitlines():
        line = raw_line.rstrip()
        if line.startswith("## "):
            current = line[3:].strip()
            sections.setdefault(current, [])
            continue
        if line.startswith("- "):
            sections.setdefault(current, []).append(line)
    return sections


def _add_memory_bullets(
    selected: list[str],
    sections: dict[str, list[str]],
    section: str,
    *,
    include: str | re.Pattern[str] | None = None,
    exclude: str | re.Pattern[str] | None = None,
) -> None:
    for bullet in sections.get(section, []):
        if include:
            match = re.search(include, bullet, re.I) if isinstance(include, str) else include.search(bullet)
            if not match:
                continue
        if exclude:
            match = re.search(exclude, bullet, re.I) if isinstance(exclude, str) else exclude.search(bullet)
            if match:
                continue
        if bullet not in selected:
            selected.append(bullet)


def retrieved_memory(memory: str, prompt: str, rubric: list[dict[str, Any]] | None = None) -> str:
    sections = memory_sections(memory)
    if not sections:
        return memory.strip()
    requested = set(requested_artifacts(prompt, rubric))
    criteria = " ".join(c.get("criterion", "") for c in (rubric or []) if isinstance(c, dict))
    text = f"{prompt}\n{criteria}".lower()
    count_sensitive = bool(
        re.search(
            r"\b(exactly|between|at most|no more than|less than|under|slides?|pages?|separate files?)\b",
            text,
        )
    )

    selected: list[str] = []
    _add_memory_bullets(selected, sections, "Artifact Contract First", include=r"Identify every requested output format")
    if count_sensitive:
        _add_memory_bullets(selected, sections, "Artifact Contract First", include=r"exact slide count|page range|separate files|named file roles")
        _add_memory_bullets(selected, sections, "Artifact Contract First", include=r"wrapper headings")
    if len(requested) > 1:
        _add_memory_bullets(selected, sections, "Artifact Contract First", include=r"multiple same-format|clearly different role")

    _add_memory_bullets(selected, sections, "Attachment Grounding", include=r"source of truth|Preserve exact")
    if "xlsx" in requested:
        _add_memory_bullets(selected, sections, "Spreadsheet Fidelity")
        _add_memory_bullets(selected, sections, "Loss-Case Lessons", include=r"Dense spreadsheet")
    if requested.intersection({"docx", "pdf", "pptx"}):
        _add_memory_bullets(selected, sections, "Semantic Planning", include=r"required sections|direct fulfillment|meta language|over-expand")
    if count_sensitive:
        _add_memory_bullets(selected, sections, "Loss-Case Lessons", include=r"Exact-count")
    _add_memory_bullets(selected, sections, "Loss-Case Lessons", include=r"valid file is not enough")

    return "\n".join(selected[:12]).strip()


def selective_memory_prompt(
    task: dict[str, Any],
    ref_context: str,
    skill: str,
    memory: str,
    rubric: list[dict[str, Any]] | None = None,
) -> str:
    selected_memory = retrieved_memory(memory, task["prompt"], rubric)
    memory_block = (
        "\n\nRETRIEVED LEARNING FACTORY MEMORY (task-relevant general lessons only; "
        "apply when relevant, do not copy prior task content):\n"
        + selected_memory
        + "\n"
        if selected_memory else ""
    )
    return attachment_prompt(task, ref_context) + skill + memory_block + artifact_contract(task["prompt"], rubric)


def lane_creates_artifacts(lane: str) -> bool:
    return lane in {"attachment_artifact", "full_fileaware", "memory_fileaware", "selective_memory_fileaware"}


def lane_prompt(
    task: dict[str, Any],
    ref_context: str,
    skill: str,
    lane: str,
    rubric: list[dict[str, Any]] | None = None,
    memory: str = "",
) -> str:
    if lane == "base":
        return task["prompt"]
    if lane == "attachment_only":
        return attachment_prompt(task, ref_context)
    if lane == "attachment_artifact":
        return attachment_artifact_prompt(task, ref_context, rubric)
    if lane == "full_fileaware":
        return full_prompt(task, ref_context, skill, rubric)
    if lane == "memory_fileaware":
        return memory_prompt(task, ref_context, skill, memory, rubric)
    if lane == "selective_memory_fileaware":
        return selective_memory_prompt(task, ref_context, skill, memory, rubric)
    raise ValueError(f"unknown file-aware lane: {lane}")


def score_lane(text: str, artifacts: dict[str, str], rubric: list[dict[str, Any]]) -> dict[str, Any]:
    return structural_score(
        text,
        has_docx="docx" in artifacts,
        has_pdf="pdf" in artifacts,
        has_xlsx="xlsx" in artifacts,
        has_pptx="pptx" in artifacts,
        has_png="png" in artifacts,
        rubric=rubric,
    )


def should_attempt_artifact_repair(validation: dict[str, Any] | None) -> bool:
    if not validation or validation.get("passed"):
        return False
    repairable = (
        "_artifact_missing_distinct_role_content",
        "_artifact_too_thin",
        "_artifact_duplicate_content",
        "_artifact_count",
    )
    return any(any(marker in issue for marker in repairable) for issue in validation.get("issues", []))


def artifact_repair_prompt(
    task: dict[str, Any],
    ref_context: str,
    skill: str,
    lane: str,
    rubric: list[dict[str, Any]],
    memory: str,
    previous_text: str,
    validation: dict[str, Any],
) -> str:
    role_labels = artifact_file_count_labels(task["prompt"], rubric)
    role_text = "; ".join(
        f"{kind.upper()} roles: {', '.join(labels)}"
        for kind, labels in sorted(role_labels.items())
    )
    instructions = [
        "\n\nARTIFACT REPAIR REQUEST:",
        f"The previous answer failed artifact validation with issues: {', '.join(validation.get('issues', []))}.",
        "Rewrite the complete final answer from scratch.",
        "Use separate top-level sections exactly like `## Deliverable 1: <role>` and `## Deliverable 2: <role>` for every required file.",
        "Every deliverable section must contain a substantive standalone body, not just a title.",
        "Do not include repair commentary, apologies, or meta discussion.",
    ]
    if role_text:
        instructions.append(f"Required separate-file roles: {role_text}.")
    instructions.append("\nPREVIOUS FAILED ANSWER:\n" + previous_text[:6000])
    return lane_prompt(task, ref_context, skill, lane, rubric, memory) + "\n".join(instructions)


def role_artifact_prompt(
    task: dict[str, Any],
    ref_context: str,
    skill: str,
    lane: str,
    rubric: list[dict[str, Any]],
    memory: str,
    *,
    kind: str,
    index: int,
    label: str,
) -> str:
    return (
        lane_prompt(task, ref_context, skill, lane, rubric, memory)
        + "\n\nROLE-SPECIFIC ARTIFACT REPAIR:\n"
        + f"Write only the substantive body for `{kind}` deliverable {index}: `{label}`.\n"
        + "This content will become its own standalone file. Do not write any other deliverable.\n"
        + "Include a clear title and enough body content for the target audience to use the file independently.\n"
        + "Do not include meta commentary, apologies, or instructions to the user.\n"
    )


def attempt_role_artifact_repair(
    llm: TransformersLLM,
    *,
    task: dict[str, Any],
    ref_context: str,
    skill: str,
    lane: str,
    rubric: list[dict[str, Any]],
    memory: str,
    out_dir: Path,
    stem: str,
    max_new_tokens: int,
    deep_artifact_validation: bool,
) -> tuple[str, dict[str, str], dict[str, Any]] | None:
    role_labels = artifact_file_count_labels(task["prompt"], rubric)
    if not role_labels:
        return None
    sections = []
    for kind, labels in sorted(role_labels.items()):
        for index, label in enumerate(labels, 1):
            role_text = llm.generate(
                chat(
                    llm,
                    role_artifact_prompt(
                        task,
                        ref_context,
                        skill,
                        lane,
                        rubric,
                        memory,
                        kind=kind,
                        index=index,
                        label=label,
                    ),
                ),
                max_new_tokens=max_new_tokens,
            )
            role_text = clean_artifact_markdown(role_text)
            sections.append(f"## Deliverable {index}: {label}\n\n{role_text}")
    combined = "\n\n".join(sections)
    combined = ensure_source_urls(combined, task["prompt"], [])
    combined = repair_artifact_markdown(combined, task["prompt"], rubric)
    artifacts = create_artifacts(combined, task["prompt"], out_dir, stem, rubric=rubric)
    validation = validate_artifact_output(
        task["prompt"],
        combined,
        artifacts,
        deep=deep_artifact_validation,
        rubric=rubric,
    )
    return combined, artifacts, validation


def generate(args: argparse.Namespace) -> None:
    manifest = json.loads(Path(args.manifest).read_text())
    if args.lanes:
        manifest = dict(manifest)
        manifest["lanes"] = args.lanes
    lanes = manifest.get("lanes") or ["base", "full_fileaware"]
    by_id = task_index()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "manifest_snapshot.json").write_text(json.dumps(manifest, indent=2))
    records_path = out_dir / "records.jsonl"
    existing = load_jsonl(records_path) if args.resume else []
    done = {row["held_out_task_id"] for row in existing}
    pending = [case for case in manifest["cases"] if case["held_out_task_id"] not in done]
    if args.case_limit:
        pending = pending[:args.case_limit]
    if not pending:
        aggregate_generation(existing, out_dir, manifest)
        print("no pending generations")
        return

    print(f"loading generator {manifest['model']}", flush=True)
    t0 = time.time()
    llm = TransformersLLM(ModelConfig(name=manifest["model"], device="auto", temperature=0.0,
                                      max_new_tokens=args.max_new_tokens))
    print(f"generator loaded on {llm.device} in {time.time() - t0:.1f}s", flush=True)

    uses_memory = bool({"memory_fileaware", "selective_memory_fileaware"}.intersection(lanes))
    memory = read_memory(args.memory_file) if uses_memory else ""
    records = list(existing)
    for idx, case in enumerate(pending, 1):
        task = by_id[case["held_out_task_id"]]
        rubric = task_rubric(task)
        ref_context, ref_files = reference_context(
            task,
            per_file_chars=args.per_file_chars,
            total_chars=args.total_context_chars,
        )
        print(f"\n[case {idx}/{len(pending)}] {task['occupation']} {task['task_id'][:8]}", flush=True)
        print(f"  reference context chars={len(ref_context)}", flush=True)

        lane_records = {}
        for lane in lanes:
            text = llm.generate(
                chat(llm, lane_prompt(task, ref_context, skill_text(args.skill), lane, rubric, memory)),
                max_new_tokens=args.max_new_tokens,
            )
            artifacts = {}
            validation = None
            repair_history = []
            if lane_creates_artifacts(lane):
                text = clean_artifact_markdown(text)
                text = ensure_source_urls(text, task["prompt"], [])
                text = repair_artifact_markdown(text, task["prompt"], rubric)
                artifacts = create_artifacts(
                    text,
                    task["prompt"],
                    out_dir,
                    f"{slug(task['occupation'])}_{task['task_id'][:8]}_{lane}",
                    rubric=rubric,
                )
                validation = validate_artifact_output(
                    task["prompt"],
                    text,
                    artifacts,
                    deep=args.deep_artifact_validation,
                    rubric=rubric,
                )
                for repair_index in range(1, args.artifact_repair_attempts + 1):
                    if not should_attempt_artifact_repair(validation):
                        break
                    repair_history.append({
                        "attempt": repair_index,
                        "issues_before": validation.get("issues", []),
                    })
                    repaired_text = llm.generate(
                        chat(
                            llm,
                            artifact_repair_prompt(
                                task,
                                ref_context,
                                skill_text(args.skill),
                                lane,
                                rubric,
                                memory,
                                text,
                                validation,
                            ),
                        ),
                        max_new_tokens=args.max_new_tokens,
                    )
                    repaired_text = clean_artifact_markdown(repaired_text)
                    repaired_text = ensure_source_urls(repaired_text, task["prompt"], [])
                    repaired_text = repair_artifact_markdown(repaired_text, task["prompt"], rubric)
                    repaired_artifacts = create_artifacts(
                        repaired_text,
                        task["prompt"],
                        out_dir,
                        f"{slug(task['occupation'])}_{task['task_id'][:8]}_{lane}",
                        rubric=rubric,
                    )
                    repaired_validation = validate_artifact_output(
                        task["prompt"],
                        repaired_text,
                        repaired_artifacts,
                        deep=args.deep_artifact_validation,
                        rubric=rubric,
                    )
                    repair_history[-1]["issues_after"] = repaired_validation.get("issues", [])
                    if repaired_validation.get("passed") or len(repaired_validation.get("issues", [])) < len(validation.get("issues", [])):
                        text = repaired_text
                        artifacts = repaired_artifacts
                        validation = repaired_validation
                if args.role_artifact_repair and should_attempt_artifact_repair(validation):
                    repair_history.append({
                        "attempt": "role_artifact_repair",
                        "issues_before": validation.get("issues", []),
                    })
                    role_repair = attempt_role_artifact_repair(
                        llm,
                        task=task,
                        ref_context=ref_context,
                        skill=skill_text(args.skill),
                        lane=lane,
                        rubric=rubric,
                        memory=memory,
                        out_dir=out_dir,
                        stem=f"{slug(task['occupation'])}_{task['task_id'][:8]}_{lane}",
                        max_new_tokens=args.max_new_tokens,
                        deep_artifact_validation=args.deep_artifact_validation,
                    )
                    if role_repair:
                        role_text, role_artifacts, role_validation = role_repair
                        repair_history[-1]["issues_after"] = role_validation.get("issues", [])
                        if role_validation.get("passed") or len(role_validation.get("issues", [])) < len(validation.get("issues", [])):
                            text = role_text
                            artifacts = role_artifacts
                            validation = role_validation
            lane_records[lane] = {
                "deliverable": text,
                "artifacts": artifacts,
                "artifact_validation": validation,
                "score": score_lane(text, artifacts, rubric),
            }
            if validation and repair_history:
                lane_records[lane]["artifact_repair_history"] = repair_history

        rec = {
            "model": manifest["model"],
            "occupation": task["occupation"],
            "held_out_task_id": task["task_id"],
            "held_out_prompt_hash": stable_hash(task["prompt"]),
            "held_out_rubric_hash": stable_hash(task["rubric_json"] or ""),
            "prompt": task["prompt"],
            "rubric": rubric,
            "reference_files": ref_files,
            "reference_context_hash": stable_hash(ref_context),
            "reference_context_chars": len(ref_context),
            "requested_artifacts": requested_artifacts(task["prompt"], rubric),
            "lanes": lane_records,
        }
        with records_path.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        records.append(rec)
        aggregate_generation(records, out_dir, manifest)
        full_lane = "full_fileaware" if "full_fileaware" in rec["lanes"] else lanes[-1]
        full_s = rec["lanes"][full_lane]["score"]["structural_score"]
        validation = rec["lanes"][full_lane]["artifact_validation"]
        artifact_ok = validation["passed"] if validation else None
        if "base" in rec["lanes"]:
            base_s = rec["lanes"]["base"]["score"]["structural_score"]
            print(f"  structural base={base_s:.3f} {full_lane}={full_s:.3f} artifact_ok={artifact_ok}", flush=True)
        else:
            print(f"  structural {full_lane}={full_s:.3f} artifact_ok={artifact_ok}", flush=True)

    aggregate_generation(records, out_dir, manifest)
    unload_model(llm)
    print(f"\nwrote {out_dir / 'summary.md'}")


def aggregate_generation(records: list[dict[str, Any]], out_dir: Path, manifest: dict[str, Any]) -> None:
    lanes = manifest.get("lanes") or sorted({lane for rec in records for lane in rec.get("lanes", {})})
    lane_scores = {
        lane: [rec["lanes"][lane]["score"]["structural_score"] for rec in records if lane in rec.get("lanes", {})]
        for lane in lanes
    }
    base_scores = lane_scores.get("base", [])
    artifact_failures_by_lane = {}
    for lane in lanes:
        failures = [
            rec for rec in records
            if lane in rec.get("lanes", {})
            and rec["lanes"][lane].get("artifact_validation")
            and rec["lanes"][lane]["artifact_validation"].get("passed") is False
        ]
        artifact_failures_by_lane[lane] = len(failures)

    summary = {
        "manifest": str(out_dir / "manifest_snapshot.json"),
        "model": manifest["model"],
        "lanes": lanes,
        "n_cases_run": len(records),
        "n_cases_manifest": len(manifest["cases"]),
        "lane_structural_means": {
            lane: round(sum(scores) / len(scores), 3) if scores else None
            for lane, scores in lane_scores.items()
        },
        "structural_deltas_vs_base": {
            lane: round(
                (sum(scores) / len(scores)) - (sum(base_scores) / len(base_scores)), 3
            )
            if scores and base_scores else None
            for lane, scores in lane_scores.items()
            if lane != "base"
        },
        "artifact_failures_by_lane": artifact_failures_by_lane,
        "artifact_gate_passed_by_lane": {
            lane: artifact_failures_by_lane[lane] == 0 and len(records) == len(manifest["cases"])
            for lane in lanes
            if lane_creates_artifacts(lane)
        },
        "cases": [
            {
                "occupation": rec["occupation"],
                "held_out_task_id": rec["held_out_task_id"],
                "requested_artifacts": rec["requested_artifacts"],
                "lane_structural": {
                    lane: rec["lanes"][lane]["score"]["structural_score"]
                    for lane in lanes
                    if lane in rec.get("lanes", {})
                },
                "artifact_validation": {
                    lane: rec["lanes"][lane].get("artifact_validation")
                    for lane in lanes
                    if lane in rec.get("lanes", {}) and rec["lanes"][lane].get("artifact_validation")
                },
            }
            for rec in records
        ],
    }
    if "full_fileaware" in summary["lane_structural_means"]:
        summary["base_structural_mean"] = summary["lane_structural_means"].get("base")
        summary["full_structural_mean"] = summary["lane_structural_means"].get("full_fileaware")
        summary["structural_delta"] = summary["structural_deltas_vs_base"].get("full_fileaware")
        summary["artifact_failures"] = artifact_failures_by_lane.get("full_fileaware", 0)
        summary["artifact_gate_passed"] = summary["artifact_gate_passed_by_lane"].get("full_fileaware")
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    lines = [
        "# GDPval File-Aware Batch",
        "",
        f"Model: `{manifest['model']}`",
        f"Cases run: `{len(records)}` of `{len(manifest['cases'])}`",
        "",
        "| lane | structural mean | delta vs base | artifact failures |",
        "|---|---:|---:|---:|",
    ]
    for lane in lanes:
        mean = summary["lane_structural_means"].get(lane)
        delta = summary["structural_deltas_vs_base"].get(lane)
        mean_text = f"{mean:.3f}" if mean is not None else "n/a"
        delta_text = "-" if lane == "base" or delta is None else f"{delta:+.3f}"
        lines.append(f"| `{lane}` | {mean_text} | {delta_text} | {artifact_failures_by_lane.get(lane, 0)} |")
    lines.extend([
        "",
        "| task | occupation | requested | " + " | ".join(f"{lane} structural" for lane in lanes)
        + " | artifact issues |",
        "|---|---|---|" + "|".join("---:" for _ in lanes) + "|---|",
    ])
    for rec in records:
        issue_parts = []
        for lane in lanes:
            validation = rec["lanes"].get(lane, {}).get("artifact_validation")
            if validation and validation.get("issues"):
                issue_parts.append(f"{lane}: {', '.join(validation['issues'])}")
        lines.append(
            f"| `{rec['held_out_task_id']}` | {rec['occupation']} | "
            f"{', '.join(rec['requested_artifacts'])} | "
            + " | ".join(
                f"{rec['lanes'][lane]['score']['structural_score']:.3f}"
                if lane in rec.get("lanes", {}) else "n/a"
                for lane in lanes
            )
            + f" | {'; '.join(issue_parts)} |"
        )
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n")


def deliverable_with_note(lane: dict[str, Any]) -> str:
    artifacts = lane.get("artifacts") or {}
    if not artifacts:
        note = "FILE DELIVERY: No external file artifact was produced; this is plain text only."
    else:
        parts = [f"{kind.upper()}={path}" for kind, path in sorted(artifacts.items())]
        note = "FILE DELIVERY: Real file artifact(s) were produced: " + "; ".join(parts)
    return note + "\n\n" + lane.get("deliverable", "")


def judge(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    records = load_jsonl(out_dir / "records.jsonl")
    judge_path = out_dir / "judge.jsonl"
    existing = load_jsonl(judge_path) if args.resume else []
    done = {row["held_out_task_id"] for row in existing}
    pending = [rec for rec in records if rec["held_out_task_id"] not in done]
    if args.case_limit:
        pending = pending[:args.case_limit]
    if not pending:
        aggregate_judge(existing, out_dir, args)
        print("no pending judgements")
        return

    print(f"loading judge {args.judge_model}", flush=True)
    llm = TransformersLLM(ModelConfig(name=args.judge_model, device="auto", temperature=0.0,
                                      max_new_tokens=args.judge_max_new_tokens))
    print(f"judge loaded on {llm.device}", flush=True)

    def gen(prompt: str) -> str:
        return llm.generate(chat(llm, prompt), max_new_tokens=args.judge_max_new_tokens)

    rows = list(existing)
    for idx, rec in enumerate(pending, 1):
        print(f"[{idx}/{len(pending)}] judge {rec['held_out_task_id'][:8]}", flush=True)
        lane_judgements = {}
        scores = {}
        artifact_validations = {}
        lane_names = args.lanes or list(rec["lanes"])
        for lane in lane_names:
            if lane not in rec["lanes"]:
                continue
            lane_record = rec["lanes"][lane]
            judgement = judge_rubric(deliverable_with_note(lane_record), rec["rubric"], gen)
            lane_judgements[lane] = judgement
            scores[lane] = judgement["score"]
            if lane_record.get("artifacts"):
                artifact_validations[lane] = validate_artifact_output(
                    rec["prompt"],
                    lane_record["deliverable"],
                    lane_record.get("artifacts") or {},
                    deep=args.deep_artifact_validation,
                    rubric=rec.get("rubric"),
                )
        base_score = scores.get("base", 0.0)
        row = {
            "model": rec["model"],
            "judge": args.judge_model,
            "occupation": rec["occupation"],
            "held_out_task_id": rec["held_out_task_id"],
            "scores": scores,
            "deltas_vs_base": {
                lane: round(score - base_score, 3)
                for lane, score in scores.items()
                if lane != "base"
            },
            "artifact_validations": artifact_validations,
            "judgements": lane_judgements,
        }
        if "base" in scores:
            row["base"] = scores["base"]
            row["base_judgement"] = lane_judgements["base"]
        if "full_fileaware" in scores:
            row["full_fileaware"] = scores["full_fileaware"]
            row["delta"] = row["deltas_vs_base"]["full_fileaware"]
            row["artifact_validation"] = artifact_validations.get("full_fileaware")
            row["full_judgement"] = lane_judgements["full_fileaware"]
        with judge_path.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        rows.append(row)
        aggregate_judge(rows, out_dir, args)
        full_lane = "full_fileaware" if "full_fileaware" in scores else next(iter(scores))
        full_score = scores[full_lane]
        delta = row["deltas_vs_base"].get(full_lane, 0.0)
        print(f"  base={base_score:.3f} {full_lane}={full_score:.3f} delta={delta:+.3f}", flush=True)

    aggregate_judge(rows, out_dir, args)
    unload_model(llm)
    print(f"\nwrote {out_dir / 'judge_summary.md'}")


def judge_row_scores(row: dict[str, Any]) -> dict[str, float]:
    if isinstance(row.get("scores"), dict):
        return {lane: float(score) for lane, score in row["scores"].items()}
    scores = {}
    for lane in ["base", "attachment_only", "attachment_artifact", "full_fileaware"]:
        if isinstance(row.get(lane), (int, float)):
            scores[lane] = float(row[lane])
    return scores


def judge_row_artifact_validations(row: dict[str, Any]) -> dict[str, dict[str, Any]]:
    if isinstance(row.get("artifact_validations"), dict):
        return row["artifact_validations"]
    if row.get("artifact_validation") is not None:
        return {"full_fileaware": row["artifact_validation"]}
    return {}


def aggregate_judge(rows: list[dict[str, Any]], out_dir: Path, args: argparse.Namespace) -> None:
    if not rows:
        return
    lanes = sorted({lane for row in rows for lane in judge_row_scores(row)})
    if "base" in lanes:
        lanes = ["base"] + [lane for lane in lanes if lane != "base"]
    lane_scores = {
        lane: [judge_row_scores(row)[lane] for row in rows if lane in judge_row_scores(row)]
        for lane in lanes
    }
    base_scores = lane_scores.get("base", [])
    lane_summaries = {}
    for lane in lanes:
        scores = lane_scores[lane]
        if lane == "base":
            lane_summaries[lane] = {
                "mean": round(sum(scores) / len(scores), 3) if scores else None,
                "n": len(scores),
            }
            continue
        deltas = [
            judge_row_scores(row)[lane] - judge_row_scores(row)["base"]
            for row in rows
            if lane in judge_row_scores(row) and "base" in judge_row_scores(row)
        ]
        wins = sum(d > args.eps for d in deltas)
        losses = sum(d < -args.eps for d in deltas)
        ties = len(deltas) - wins - losses
        artifact_failures = sum(
            judge_row_artifact_validations(row).get(lane, {}).get("passed") is False
            for row in rows
        )
        mean_delta = round(sum(deltas) / len(deltas), 3) if deltas else None
        median_delta = round(statistics.median(deltas), 3) if deltas else None
        loss_fraction = round(losses / len(deltas), 3) if deltas else None
        content_gate = (
            mean_delta is not None
            and median_delta is not None
            and mean_delta > 0
            and median_delta > 0
            and loss_fraction <= args.max_loss_fraction
        )
        has_artifact_validation = any(lane in judge_row_artifact_validations(row) for row in rows)
        artifact_gate = (artifact_failures == 0) if has_artifact_validation else None
        lane_summaries[lane] = {
            "n": len(deltas),
            "mean": round(sum(scores) / len(scores), 3) if scores else None,
            "mean_delta": mean_delta,
            "median_delta": median_delta,
            "wins": wins,
            "losses": losses,
            "ties": ties,
            "eps": args.eps,
            "loss_fraction": loss_fraction,
            "max_loss_fraction": args.max_loss_fraction,
            "artifact_failures": artifact_failures,
            "content_gate_passed": content_gate,
            "artifact_gate_passed": artifact_gate,
            "promotion_gate_passed": content_gate and (artifact_gate is not False),
        }
    summary = {
        "run_dir": str(out_dir),
        "judge": args.judge_model,
        "n": len(rows),
        "lanes": lane_summaries,
        "base_mean": round(sum(base_scores) / len(base_scores), 3) if base_scores else None,
        "claim_scope": (
            "pre-registered file-aware GDPval batch with fair control lanes; "
            "base prompt-only vs attachment-only vs attachment-artifact vs full factory"
        ),
    }
    if "full_fileaware" in lane_summaries:
        full = lane_summaries["full_fileaware"]
        summary.update({
            "full_fileaware_mean": full["mean"],
            "mean_delta": full["mean_delta"],
            "median_delta": full["median_delta"],
            "wins": full["wins"],
            "losses": full["losses"],
            "ties": full["ties"],
            "eps": args.eps,
            "loss_fraction": full["loss_fraction"],
            "max_loss_fraction": args.max_loss_fraction,
            "artifact_failures": full["artifact_failures"],
            "content_gate_passed": full["content_gate_passed"],
            "artifact_gate_passed": full["artifact_gate_passed"],
            "promotion_gate_passed": full["promotion_gate_passed"],
        })
    (out_dir / "judge_summary.json").write_text(json.dumps(summary, indent=2))
    lines = [
        "# GDPval File-Aware Batch Judge",
        "",
        f"Run: `{out_dir}`",
        f"Judge: `{args.judge_model}`",
        "",
        f"- Cases: `{len(rows)}`",
        "",
        "| lane | mean | mean delta | median delta | wins/losses/ties | artifact failures | promotion gate |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for lane in lanes:
        lane_summary = lane_summaries[lane]
        if lane == "base":
            lines.append(f"| `base` | {lane_summary['mean']:.3f} | - | - | - | - | - |")
            continue
        lines.append(
            f"| `{lane}` | {lane_summary['mean']:.3f} | "
            f"{lane_summary['mean_delta']:+.3f} | {lane_summary['median_delta']:+.3f} | "
            f"{lane_summary['wins']}/{lane_summary['losses']}/{lane_summary['ties']} | "
            f"{lane_summary['artifact_failures']} | {lane_summary['promotion_gate_passed']} |"
        )
    lines.extend([
        "",
        "| task | occupation | " + " | ".join(lanes) + " | deltas vs base | artifact ok |",
        "|---|---|" + "|".join("---:" for _ in lanes) + "|---|---|",
    ])
    for row in rows:
        scores = judge_row_scores(row)
        deltas = {
            lane: scores[lane] - scores["base"]
            for lane in scores
            if lane != "base" and "base" in scores
        }
        validations = judge_row_artifact_validations(row)
        artifact_ok = {
            lane: validation.get("passed")
            for lane, validation in validations.items()
        }
        lines.append(
            f"| `{row['held_out_task_id']}` | {row['occupation']} | "
            + " | ".join(f"{scores.get(lane, 0.0):.3f}" if lane in scores else "n/a" for lane in lanes)
            + " | "
            + ", ".join(f"{lane} {delta:+.3f}" for lane, delta in deltas.items())
            + " | "
            + ", ".join(f"{lane}={ok}" for lane, ok in artifact_ok.items())
            + " |"
        )
    (out_dir / "judge_summary.md").write_text("\n".join(lines) + "\n")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--make-manifest", action="store_true")
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--task-ids", nargs="*")
    ap.add_argument("--selection-mode", choices=["preselected", "stratified_random"], default="preselected")
    ap.add_argument("--manifest-size", type=int, default=30)
    ap.add_argument("--manifest-seed", type=int, default=20260627)
    ap.add_argument(
        "--exclude-manifest-globs",
        nargs="*",
        default=["docs/runs/gdpval_fileaware_manifest_*.json"],
        help="Prior manifest globs excluded by stratified_random selection.",
    )
    ap.add_argument("--exclude-task-ids", nargs="*", default=[])
    ap.add_argument("--exclude-artifact-kinds", nargs="*", default=[])
    ap.add_argument("--exclude-unsupported-tasks", action="store_true")
    ap.add_argument("--include-used-fileaware", action="store_true")
    ap.add_argument("--stage", choices=["generate", "judge", "all"], default="all")
    ap.add_argument("--lanes", nargs="*", choices=CONTROL_LANES)
    ap.add_argument("--resume", action="store_true", default=True)
    ap.add_argument("--no-resume", dest="resume", action="store_false")
    ap.add_argument("--case-limit", type=int, default=0)
    ap.add_argument("--max-new-tokens", type=int, default=850)
    ap.add_argument("--per-file-chars", type=int, default=2500)
    ap.add_argument("--total-context-chars", type=int, default=5500)
    ap.add_argument("--skill", choices=["research_table", "generic_doc"], default="generic_doc")
    ap.add_argument("--memory-file", default="")
    ap.add_argument("--judge-model", default=DEFAULT_JUDGE)
    ap.add_argument("--judge-max-new-tokens", type=int, default=650)
    ap.add_argument("--eps", type=float, default=0.05)
    ap.add_argument("--max-loss-fraction", type=float, default=0.25)
    ap.add_argument("--artifact-repair-attempts", type=int, default=0)
    ap.add_argument("--role-artifact-repair", action="store_true")
    ap.add_argument("--deep-artifact-validation", action="store_true", default=True)
    ap.add_argument("--shallow-artifact-validation", dest="deep_artifact_validation", action="store_false")
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    if args.make_manifest:
        make_manifest(args)
        return
    if args.stage in {"generate", "all"}:
        generate(args)
    if args.stage in {"judge", "all"}:
        judge(args)


if __name__ == "__main__":
    main()
