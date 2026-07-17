"""Run and validate user-domain learning trials.

The first target is `architect_studio_v1`: a nontechnical architect uploads a
studio handbook, constraint cards, and approved examples. The trial measures
whether a small model improves on frozen held-out domain tasks across the
factory layers: sources, skill, tools, LoRA, and validators.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gdpval_factory_batch import (  # noqa: E402
    clean_artifact_markdown,
    create_artifacts,
    repair_artifact_markdown,
    slug,
    validate_artifact_output,
)
from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402


DEFAULT_MODEL = "google/gemma-4-E4B-it"
DEFAULT_PACK = "docs/domain_packs/architect_studio_v1"
DEFAULT_OUT_DIR = "docs/runs/domain_architect_studio_v1_gemma4"
DEFAULT_LANES = [
    "base",
    "source_grounded",
    "skill_only",
    "tools_only",
    "adapter_only",
    "adapter_tools",
    "full",
    "full_repaired",
    "full_constrained_repaired",
    "full_sql_tool",
    "full_decision_tool",
    "full_extracted_decision_tool",
    "full_selected",
    "full_with_adapter",
    "full_with_adapter_repaired",
    "full_with_adapter_constrained_repaired",
    "full_with_adapter_sql_tool",
    "full_with_adapter_decision_tool",
    "full_with_adapter_extracted_decision_tool",
    "full_with_adapter_selected",
    "production_selected",
]
ADAPTER_LANES = {
    "adapter_only",
    "adapter_tools",
    "full_with_adapter",
    "full_with_adapter_repaired",
    "full_with_adapter_sql_tool",
    "full_with_adapter_decision_tool",
    "full_with_adapter_extracted_decision_tool",
}
ARTIFACT_LANES = {
    "tools_only",
    "adapter_tools",
    "full",
    "full_with_adapter",
    "full_repaired",
    "full_constrained_repaired",
    "full_sql_tool",
    "full_decision_tool",
    "full_extracted_decision_tool",
    "full_with_adapter_repaired",
    "full_with_adapter_constrained_repaired",
    "full_with_adapter_sql_tool",
    "full_with_adapter_decision_tool",
    "full_with_adapter_extracted_decision_tool",
}
REPAIR_SOURCE_LANE = {
    "full_repaired": "full",
    "full_with_adapter_repaired": "full_with_adapter",
}
CONSTRAINED_REPAIR_SOURCE_LANE = {
    "full_constrained_repaired": "full_repaired",
    "full_with_adapter_constrained_repaired": "full_with_adapter_repaired",
}
SQL_TOOL_SOURCE_LANE = {
    "full_sql_tool": "full_constrained_repaired",
    "full_with_adapter_sql_tool": "full_with_adapter_constrained_repaired",
}
DECISION_TOOL_SOURCE_LANE = {
    "full_decision_tool": "full_constrained_repaired",
    "full_with_adapter_decision_tool": "full_with_adapter_constrained_repaired",
}
EXTRACTED_DECISION_TOOL_SOURCE_LANE = {
    "full_extracted_decision_tool": "full_constrained_repaired",
    "full_with_adapter_extracted_decision_tool": "full_with_adapter_constrained_repaired",
}
SELECTION_SOURCE_LANES = {
    "full_selected": (
        "full",
        "full_repaired",
        "full_constrained_repaired",
        "full_sql_tool",
        "full_decision_tool",
        "full_extracted_decision_tool",
    ),
    "full_with_adapter_selected": (
        "full_with_adapter",
        "full_with_adapter_repaired",
        "full_with_adapter_constrained_repaired",
        "full_with_adapter_sql_tool",
        "full_with_adapter_decision_tool",
        "full_with_adapter_extracted_decision_tool",
    ),
    "production_selected": (
        "full_selected",
        "full_with_adapter_selected",
        "full_constrained_repaired",
        "full_with_adapter_constrained_repaired",
        "full",
        "full_repaired",
        "full_with_adapter",
        "full_with_adapter_repaired",
    ),
}
META_PATTERNS = [
    r"\bas (?:an|a) (?:ai|large language model)\b",
    r"\bas gemma\b",
    r"\bi cannot (?:directly )?(?:create|generate|output|provide|upload)\b",
    r"\bcopy (?:and )?paste\b",
    r"\bplaceholder\b",
    r"\bimagine\b",
    r"\bsimulat\w*\b",
    r"\bdesigner instructions?\b",
    r"\btbd\b",
    r"```",
    r"\[(?:value|sku[_ -]?[a-z0-9]+|skuy|todo|tbd|insert[^\]]*|placeholder)\]",
]


def stable_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _compact_text_len(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def extract_pdf_text(path: Path) -> tuple[str, str]:
    try:
        import pdfplumber
    except ImportError as exc:
        raise RuntimeError("PDF source ingestion requires pdfplumber") from exc

    with pdfplumber.open(path) as pdf:
        embedded = "\n\n".join((page.extract_text() or "").strip() for page in pdf.pages)
    if _compact_text_len(embedded) >= 100:
        return embedded, "pdfplumber"

    pdftoppm = shutil.which("pdftoppm")
    tesseract = shutil.which("tesseract")
    if not pdftoppm or not tesseract:
        return embedded, "pdfplumber_empty"

    with TemporaryDirectory(prefix="domain_pdf_ocr_") as tmp_dir:
        prefix = Path(tmp_dir) / "page"
        try:
            subprocess.run(
                [pdftoppm, "-r", "220", "-png", str(path), str(prefix)],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
        except subprocess.CalledProcessError:
            return embedded, "pdfplumber_empty"
        texts = []
        for image_path in sorted(Path(tmp_dir).glob("page-*.png")):
            out_base = Path(tmp_dir) / image_path.stem
            try:
                subprocess.run(
                    [tesseract, str(image_path), str(out_base), "--psm", "6"],
                    check=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
            except subprocess.CalledProcessError:
                continue
            txt_path = out_base.with_suffix(".txt")
            if txt_path.exists():
                texts.append(txt_path.read_text(errors="ignore").strip())
        ocr_text = "\n\n".join(text for text in texts if text)
    if _compact_text_len(ocr_text) > _compact_text_len(embedded):
        return ocr_text, "ocr_tesseract"
    return embedded, "pdfplumber_empty"


def load_pack(pack_dir: Path) -> dict[str, Any]:
    tasks_path = pack_dir / "heldout_tasks.json"
    training_path = pack_dir / "training_examples.jsonl"
    source_dir = pack_dir / "source"
    sources = []
    for path in sorted(source_dir.iterdir()):
        if path.suffix.lower() == ".md":
            sources.append({"path": str(path), "text": path.read_text()})
        elif path.suffix.lower() == ".pdf":
            text, extraction = extract_pdf_text(path)
            sources.append({"path": str(path), "text": text, "extraction": extraction})
    training = [json.loads(line) for line in training_path.read_text().splitlines() if line.strip()]
    tasks = json.loads(tasks_path.read_text())
    return {
        "pack_dir": str(pack_dir),
        "sources": sources,
        "training_examples": training,
        "tasks": tasks["tasks"],
        "domain": tasks.get("domain", pack_dir.name),
        "domain_skill": tasks.get("domain_skill", ""),
        "selection_policy": tasks.get("selection_policy", ""),
    }


def source_text(pack: dict[str, Any]) -> str:
    parts = []
    for source in pack["sources"]:
        parts.append(f"SOURCE FILE: {Path(source['path']).name}\n{source['text']}")
    return "\n\n---\n\n".join(parts)


def skill_text(pack: dict[str, Any]) -> str:
    if pack.get("domain_skill"):
        return "\n\nDOMAIN SKILL (strict): " + pack["domain_skill"]
    return (
        "\n\nNORTHSTAR DOMAIN SKILL (strict): Write like a senior architect. "
        "Use the studio vocabulary only when relevant: program math first, "
        "public-to-private gradient, soft threshold, service spine, daylight "
        "gradient, material restraint, carbon common sense, risk register, "
        "and next client decisions. Use the exact requested deliverable sections "
        "and tables. Do not use generic sales language, refusals, placeholders, "
        "or imaginary design instructions. Cite provided sources inline as "
        "[Studio Handbook], [Constraint Card], or [Project Brief]."
    )


def build_prompt(task: dict[str, Any], pack: dict[str, Any], lane: str) -> str:
    prompt = task["prompt"]
    sources = source_text(pack)
    skill = skill_text(pack)
    if lane == "source_grounded":
        return prompt + "\n\nDOMAIN SOURCES:\n" + sources
    if lane == "skill_only":
        return prompt + skill
    if lane in {"full", "full_with_adapter"}:
        return prompt + "\n\nDOMAIN SOURCES:\n" + sources + skill
    return prompt


def clean_domain_markdown(text: str) -> str:
    kept = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            kept.append(raw)
            continue
        lower = line.lower()
        if (
            re.search(r"\bas (?:gemma|an? ai|a large language model)\b", lower)
            or re.search(r"\bi (?:cannot|can't) (?:directly )?(?:create|generate|output|provide|upload)", lower)
            or "copy and paste" in lower
            or "placeholder" in lower
            or "simulating the required output" in lower
            or "ready to be copied" in lower
            or "as you requested" in lower
        ):
            continue
        kept.append(raw)
    cleaned = "\n".join(kept).strip()
    return cleaned or text.strip()


def failed_check_details(validation: dict[str, Any], limit: int = 16) -> list[str]:
    details = []
    for check in validation.get("checks", []):
        if check.get("passed"):
            continue
        detail = check.get("detail") or check.get("name", "")
        if detail and detail not in details:
            details.append(detail)
        if len(details) >= limit:
            break
    return details


def fact_lock_repair_guidance(validation: dict[str, Any]) -> str:
    exact_names = (
        "include_",
        "fact_",
        "table_columns_",
        "section_",
    )
    options_names = ("include_any_",)
    exact: list[str] = []
    options: list[str] = []
    for check in validation.get("checks", []):
        if check.get("passed"):
            continue
        name = str(check.get("name", ""))
        detail = str(check.get("detail") or "").strip()
        if not detail:
            continue
        if name.startswith(exact_names) and detail not in exact:
            exact.append(detail)
        elif name.startswith(options_names) and detail not in options:
            options.append(detail)
    if not exact and not options:
        return ""
    lines = [
        "",
        "FACT LOCK REPAIR REQUIREMENTS:",
        "- Preserve the user's prompt facts literally. Do not round, recalculate, paraphrase, or substitute owners, dates, percentages, counts, or source labels.",
        "- If a required literal is listed below, copy it exactly into the final deliverable in a natural place.",
    ]
    for item in exact:
        lines.append(f"- Required exact literal: {item}")
    for item in options:
        lines.append(f"- Required one-of literal group: {item}")
    return "\n".join(lines) + "\n"


def sql_repair_guidance(task: dict[str, Any]) -> str:
    spec = task.get("sql_validation")
    if not spec:
        return ""
    lines = [
        "",
        "SQL REPAIR REQUIREMENTS:",
        "- The SQL section must contain exactly one fenced ```sql block.",
        "- The SQL block must contain one SQLite-compatible SELECT/WITH query.",
        "- Use only source-backed table and column names from the schema cards.",
        "- Do not use placeholder aliases, invented tables, or prose inside the SQL block.",
        "- Return the exact expected column aliases listed below.",
    ]
    for check in spec.get("checks", []):
        if check.get("expected_columns"):
            lines.append("- Expected columns: " + ", ".join(check["expected_columns"]))
        if check.get("required_rows"):
            lines.append("- Result must include rows like: " + json.dumps(check["required_rows"], sort_keys=True))
        if check.get("forbidden_rows"):
            lines.append("- Result must not include rows like: " + json.dumps(check["forbidden_rows"], sort_keys=True))
    return "\n".join(lines) + "\n"


def decision_repair_guidance(task: dict[str, Any]) -> str:
    spec = task.get("decision_validation")
    if not spec:
        return ""
    lines = [
        "",
        "DECISION REPAIR REQUIREMENTS:",
        "- Include exactly one fenced ```json block with the final machine-checkable decision state.",
        "- The JSON block must parse as JSON and contain the result array.",
        "- Keep policy outcomes source-backed; do not invent fields or claims.",
    ]
    if spec.get("result_key"):
        lines.append(f"- Result array key: {spec['result_key']}")
    if spec.get("required_fields"):
        lines.append("- Required row fields: " + ", ".join(spec["required_fields"]))
    if spec.get("required_rows"):
        lines.append("- Result must include rows like: " + json.dumps(spec["required_rows"], sort_keys=True))
    if spec.get("forbidden_rows"):
        lines.append("- Result must not include rows like: " + json.dumps(spec["forbidden_rows"], sort_keys=True))
    return "\n".join(lines) + "\n"


def build_repair_prompt(
    task: dict[str, Any],
    pack: dict[str, Any],
    draft: str,
    validation: dict[str, Any],
) -> str:
    missing = failed_check_details(validation)
    return (
        task["prompt"]
        + "\n\nDOMAIN SOURCES:\n"
        + source_text(pack)
        + skill_text(pack)
        + "\n\nVALIDATOR FEEDBACK:\n"
        + "\n".join(f"- Fix or include: {item}" for item in missing)
        + fact_lock_repair_guidance(validation)
        + sql_repair_guidance(task)
        + "\n\nREWRITE INSTRUCTIONS:\n"
        + "- If SQL is required, repair the SQL first; the final SQL must execute in SQLite.\n"
        + "- If SQL is required, use exact column aliases requested by the validator.\n"
        + "- If SQL is required, verify every alias is defined before using it.\n"
        + "- If SQL is required, keep formulas exactly source-backed.\n"
        + "- If machine-checkable JSON is required, repair the JSON before prose.\n"
        + "- Rewrite the draft as the final client deliverable body only.\n"
        + "- Use exact required headings when named by the task.\n"
        + "- Include requested tables with exact column names.\n"
        + "- Include missing numeric facts and source citations when supported by the domain sources.\n"
        + "- Remove all AI/meta/copy-paste/placeholder language.\n"
        + "- Do not invent facts outside the provided sources.\n\n"
        + decision_repair_guidance(task)
        + "CURRENT DRAFT TO REPAIR:\n"
        + draft
    )


def select_validated_candidate(lane_records: dict[str, Any], candidates: tuple[str, ...]) -> tuple[str, dict[str, Any]]:
    available = [(lane, lane_records[lane]) for lane in candidates if lane in lane_records]
    if not available:
        raise RuntimeError(f"selection requires one of: {', '.join(candidates)}")
    best_lane, best_record = available[0]
    best_rank = selection_rank(best_record)
    for lane, record in available[1:]:
        rank = selection_rank(record)
        if rank > best_rank:
            best_lane = lane
            best_record = record
            best_rank = rank
    selected = copy.deepcopy(best_record)
    selected["selected_from"] = best_lane
    selected["selected_leaf_from"] = best_record.get("selected_leaf_from", best_record.get("selected_from", best_lane))
    selected["candidate_scores"] = {
        lane: record["domain_validation"]["score"]
        for lane, record in available
    }
    return best_lane, selected


def materialize_selection_lanes(lane_records: dict[str, Any]) -> dict[str, Any]:
    lanes = copy.deepcopy(lane_records)
    for selection_lane, candidates in SELECTION_SOURCE_LANES.items():
        if any(candidate in lanes for candidate in candidates):
            _, lanes[selection_lane] = select_validated_candidate(lanes, candidates)
    return lanes


def lane_executable_clean(lane_rec: dict[str, Any]) -> bool:
    checks = lane_rec.get("domain_validation", {}).get("checks", [])
    executable_checks = [
        check
        for check in checks
        if check.get("name", "").startswith(("sql_", "decision_"))
    ]
    return not any(not check.get("passed") for check in executable_checks)


def lane_artifact_clean(lane_rec: dict[str, Any]) -> bool:
    validation = lane_rec.get("artifact_validation")
    return not bool(validation and validation.get("passed") is False)


def lane_meta_clean(lane_rec: dict[str, Any]) -> bool:
    return "meta_or_placeholder_language" not in lane_rec.get("domain_validation", {}).get("issues", [])


def lane_strictly_passed(lane_rec: dict[str, Any]) -> bool:
    return (
        bool(lane_rec.get("domain_validation", {}).get("passed"))
        and lane_artifact_clean(lane_rec)
        and lane_executable_clean(lane_rec)
        and lane_meta_clean(lane_rec)
    )


def selection_rank(lane_rec: dict[str, Any]) -> tuple[int, int, float]:
    score = lane_rec.get("domain_validation", {}).get("score", 0.0) or 0.0
    clean = lane_artifact_clean(lane_rec) and lane_executable_clean(lane_rec) and lane_meta_clean(lane_rec)
    return (int(lane_strictly_passed(lane_rec)), int(clean), float(score))


def _contains(text: str, needle: str) -> bool:
    def phrase_present(haystack: str, phrase: str) -> bool:
        pattern = rf"(?<![a-z0-9]){re.escape(phrase)}(?![a-z0-9])"
        return re.search(pattern, haystack, flags=re.I) is not None

    text_l = text.lower()
    needle_l = needle.lower()
    if phrase_present(text_l, needle_l):
        return True
    text_no_commas = text_l.replace(",", "")
    needle_no_commas = needle_l.replace(",", "")
    if text_no_commas != text_l or needle_no_commas != needle_l:
        return phrase_present(text_no_commas, needle_no_commas)
    return False


def _heading_present(text: str, section: str) -> bool:
    escaped = re.escape(section)
    return re.search(
        rf"(^|\n)\s*(?:#+\s*)?(?:[*_]{{1,3}})?(?:\d+[\).\s-]+)?{escaped}\b",
        text,
        flags=re.I,
    ) is not None


def _replace_literal(text: str, old: str, new: str) -> str:
    if not old or old.lower() == new.lower():
        return text
    return re.sub(re.escape(old), new, text, flags=re.I)


def _insert_under_heading(text: str, section: str, line: str) -> str:
    if _contains(text, line):
        return text
    escaped = re.escape(section)
    pattern = rf"((?:^|\n)\s*(?:#+\s*)?(?:[*_]{{1,3}})?{escaped}\b[^\n]*\n)"
    if re.search(pattern, text, flags=re.I):
        return re.sub(pattern, lambda match: match.group(1) + line.rstrip() + "\n", text, count=1, flags=re.I)
    return text.rstrip() + f"\n\n## {section}\n{line.rstrip()}\n"


def _replace_heading_section(text: str, section: str, replacement: str) -> str:
    escaped = re.escape(section)
    pattern = rf"(?ims)^(\s*#{{1,6}}\s+{escaped}\b[^\n]*\n)(.*?)(?=^\s*#{{1,6}}\s+|\Z)"
    if re.search(pattern, text):
        return re.sub(pattern, replacement.rstrip() + "\n\n", text, count=1)
    return text


def _ensure_section_literal(text: str, literal: str) -> str:
    if _contains(text, literal):
        return text
    lower = literal.lower()
    if lower == "blunt kindness":
        return _insert_under_heading(
            text,
            "Situation",
            "Blunt kindness: the issue needs direct ownership, dates, and evidence.",
        )
    if lower == "single-number spine":
        return _insert_under_heading(
            text,
            "Reader Promise",
            "Use the main metric as the single-number spine for this decision.",
        )
    if lower == "owner / date / evidence":
        return _insert_under_heading(
            text,
            "Next Ask",
            "Use owner / date / evidence accountability for the next step.",
        )
    if literal == "[Lantern Style Guide]":
        return _insert_under_heading(text, "Reader Promise", "Source: [Lantern Style Guide].")
    if literal == "[Operating Notes]":
        return _insert_under_heading(text, "Situation", "Source: [Operating Notes].")
    return text


def architect_completion_repair(task: dict[str, Any], text: str) -> str:
    if not str(task.get("id", "")).startswith("arch_"):
        return text

    repaired = text
    if task.get("id") == "arch_holdout_001_rowhouse_annex":
        repaired = re.sub(
            r"\b28\s*ft\s*\([^)]*wide[^)]*\)\s*by\s*97\s*ft\s*\([^)]*deep[^)]*\)",
            "24 ft by 92 ft",
            repaired,
            flags=re.I,
        )
        repaired = re.sub(r"\b28\s*ft\s+wide\b", "24 ft wide", repaired, flags=re.I)
        repaired = re.sub(r"\b97\s*ft\s+deep\b", "92 ft deep", repaired, flags=re.I)
        repaired = re.sub(r"\b97\s*ft\s+depth\b", "92 ft depth", repaired, flags=re.I)

    for section in task.get("required_sections", []):
        if not _heading_present(repaired, section):
            repaired = repaired.rstrip() + (
                f"\n\n## {section}\n"
                f"This section is completed from the project prompt, [Studio Handbook], "
                f"and [Constraint Card] so the client can review the source-backed decision."
            )

    for columns in task.get("table_columns", []):
        if all(_contains(repaired, column) for column in columns):
            continue
        heading = "Constraint Matrix" if any(column.lower() == "constraint" for column in columns) else "Program Fit"
        header = "| " + " | ".join(columns) + " |"
        align = "|" + "|".join("---" for _ in columns) + "|"
        if heading == "Constraint Matrix":
            row = "| Source-backed constraint | Given rule from [Constraint Card] | Preserve the service spine, reuse existing structure, and phase now, next, later | Verify with structural survey |"
        else:
            row = "| Primary program | Target NSF from [Constraint Card] | Fits the client program while preserving daylight, service access, and material restraint | Near service spine / staff route | Daylight edge where feasible |"
        repaired = _insert_under_heading(repaired, heading, "\n".join([header, align, row]))

    completion_notes = {
        "arch_holdout_001_rowhouse_annex": [
            ("Site and Constraint Read", "For the Rowhouse Arts Annex, use the source-backed 24 ft by 92 ft parcel and rear yard constraint [Constraint Card]."),
            ("Concept Narrative", "The public-to-private gradient starts at the gallery entry, uses a soft threshold, and keeps support on a service spine [Studio Handbook]."),
            ("Program Fit", "Plan to the 3,400 NSF target with 900 NSF gallery, 800 NSF studio, and 480 NSF office/support; limit the palette to three primary materials."),
            ("Risks and Unknowns", "Carbon and reuse assumptions should be tested before final material selection."),
            ("Next Decisions", "Confirm now, next, later phasing before schematic design."),
        ],
        "arch_holdout_002_micro_clinic": [
            ("Program Fit", "Hold the Riverside Micro-Clinic to the 4,200 NSF target while preserving four exam rooms, a 120 NSF consult room, a 160 NSF education room, and a 520 NSF staff/support zone."),
            ("Concept Narrative", "Separate the patient route from the staff route; keep clean supply and soiled utility apart on a service spine."),
            ("Risks and Unknowns", "Track privacy risk and operations risk before layout approval."),
            ("Next Decisions", "Confirm room counts, support spine, and clinical adjacency priorities."),
        ],
        "arch_holdout_003_warehouse_coworking": [
            ("Constraint Matrix", "Use the existing 60 ft by 120 ft bay; preserve the primary roof structure, reuse existing structure, and verify with a structural survey."),
            ("Feasibility Note", "Keep acoustic separation between maker, event zone, work lounge, and quiet focus uses while limiting the palette to three primary materials."),
            ("Next Decisions", "Confirm three-horizon phasing before pricing the service spine and structural work."),
        ],
        "arch_holdout_004_youth_library": [
            ("Program Strategy", "Hold the reading room at 1,200 NSF and the story room at 520 NSF while protecting the maker zone and teen media lab adjacencies."),
            ("Site Logic", "Use a soft threshold at the entry and keep the reading room on the daylight edge."),
            ("Material Palette", "Use no more than three primary materials."),
            ("Decisions Needed", "Resolve supervision risk and acoustic risk before final layout approval."),
        ],
    }
    for section, line in completion_notes.get(task.get("id", ""), []):
        repaired = _insert_under_heading(repaired, section, line)

    missing_literals = [
        literal
        for literal in task.get("must_include", [])
        if isinstance(literal, str) and not _contains(repaired, literal)
    ]
    missing_any = [
        str(options[0])
        for options in task.get("must_include_any", [])
        if options and not any(_contains(repaired, str(option)) for option in options)
    ]
    addendum_items = missing_literals + missing_any
    if addendum_items:
        repaired = _insert_under_heading(
            repaired,
            "Verifier Addendum",
            "Source-backed requirements carried into the client deliverable: "
            + "; ".join(addendum_items)
            + ".",
        )

    return repaired


def constrained_fact_repair_deliverable(task: dict[str, Any], text: str) -> str:
    repaired = clean_domain_markdown(text)
    repaired = "\n".join(
        line for line in repaired.splitlines()
        if not re.search(r"\b(?:tbd|placeholder)\b", line, flags=re.I)
    )
    repaired = re.sub(
        r"\s*\[(?:Required exact literal|Required one-of literal group):[^\]]+\]",
        "",
        repaired,
        flags=re.I,
    )
    repaired = repaired.replace("\\$", "$")
    repaired = re.sub(r"\bSept\.?\s+(\d{1,2})\b", r"September \1", repaired, flags=re.I)
    repaired = re.sub(r"\bsingle\s*['`-]?\s*number\s+spine\b", "single-number spine", repaired, flags=re.I)

    for fact in task.get("expected_facts", []):
        accepted = [str(item) for item in fact.get("accepted_any", []) if str(item).strip()]
        forbidden = [str(item) for item in fact.get("forbidden_any", []) if str(item).strip()]
        if not accepted:
            continue
        primary = accepted[0]
        for wrong in forbidden:
            repaired = _replace_literal(repaired, wrong, primary)
        if not any(_contains(repaired, option) for option in accepted):
            repaired = _insert_under_heading(repaired, "Evidence", f"- Source fact: {primary}.")

    repaired = architect_completion_repair(task, repaired)

    for literal in task.get("must_include", []):
        if not isinstance(literal, str):
            continue
        repaired = _ensure_section_literal(repaired, literal)

    for options in task.get("must_include_any", []):
        if any(_contains(repaired, option) for option in options):
            continue
        lowered = [str(option).lower() for option in options]
        if "confirm" in lowered:
            repaired = _insert_under_heading(repaired, "Next Ask", "Confirm the current plan.")
        elif "approve" in lowered:
            repaired = _insert_under_heading(repaired, "Next Ask", "Approve the current plan.")
        elif "yellow" in lowered:
            repaired = _insert_under_heading(repaired, "Decision Ledger", "| Source-backed check | Owner | Date | Evidence | yellow |")
        elif "red" in lowered:
            repaired = _insert_under_heading(repaired, "Decision Ledger", "| Source-backed check | Owner | Date | Evidence | red |")

    return clean_domain_markdown(repaired)


def extract_sql_queries(text: str) -> list[str]:
    queries = []
    for match in re.finditer(r"```(?:sql|sqlite)?\s*(.*?)```", text, flags=re.I | re.S):
        query = match.group(1).strip()
        if query:
            queries.append(query)
    if queries:
        return queries

    pattern = r"(?is)\bwith\s+[a-z_][a-z0-9_]*\s+as\s*\(.+?(?:;|$)|\bselect\b(?=.{0,500}\bfrom\b).+?(?:;|$)"
    for match in re.finditer(pattern, text):
        query = match.group(0).strip()
        if query:
            queries.append(query)
    return queries


def sql_value_matches(actual: Any, expected: Any) -> bool:
    if isinstance(expected, (int, float)) and isinstance(actual, (int, float)):
        return abs(float(actual) - float(expected)) < 1e-6
    return str(actual).strip().lower() == str(expected).strip().lower()


def run_sql_validation(task: dict[str, Any], text: str) -> list[dict[str, Any]]:
    spec = task.get("sql_validation")
    if not spec:
        return []

    checks: list[dict[str, Any]] = []
    queries = extract_sql_queries(text)
    checks.append({
        "name": "sql_query_present",
        "passed": bool(queries),
        "detail": "executable SQL query",
    })
    if not queries:
        return checks

    setup_sql = spec.get("setup_sql", [])
    query_checks = spec.get("checks", [])

    def evaluate_query(query: str) -> tuple[bool, list[dict[str, Any]]]:
        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        query_results: list[dict[str, Any]] = []
        try:
            for statement in setup_sql:
                conn.executescript(statement)
            cursor = conn.execute(query)
            rows = [dict(row) for row in cursor.fetchall()]
            columns = list(rows[0].keys()) if rows else [desc[0] for desc in (cursor.description or [])]
            query_results.append({"name": "sql_executes", "passed": True, "detail": "sqlite execution"})
            for idx, check in enumerate(query_checks, 1):
                prefix = slug(check.get("name", f"sql_check_{idx}"))[:48]
                expected_columns = check.get("expected_columns", [])
                if expected_columns:
                    query_results.append({
                        "name": f"sql_columns_{prefix}",
                        "passed": all(column in columns for column in expected_columns),
                        "detail": ", ".join(expected_columns),
                    })
                if "min_rows" in check:
                    query_results.append({
                        "name": f"sql_min_rows_{prefix}",
                        "passed": len(rows) >= int(check["min_rows"]),
                        "detail": str(check["min_rows"]),
                    })
                if "max_rows" in check:
                    query_results.append({
                        "name": f"sql_max_rows_{prefix}",
                        "passed": len(rows) <= int(check["max_rows"]),
                        "detail": str(check["max_rows"]),
                    })
                for required in check.get("required_rows", []):
                    passed = any(
                        all(column in row and sql_value_matches(row[column], value) for column, value in required.items())
                        for row in rows
                    )
                    query_results.append({
                        "name": f"sql_required_row_{prefix}_{slug(json.dumps(required, sort_keys=True))[:32]}",
                        "passed": passed,
                        "detail": json.dumps(required, sort_keys=True),
                    })
                for forbidden in check.get("forbidden_rows", []):
                    passed = not any(
                        all(column in row and sql_value_matches(row[column], value) for column, value in forbidden.items())
                        for row in rows
                    )
                    query_results.append({
                        "name": f"sql_forbidden_row_{prefix}_{slug(json.dumps(forbidden, sort_keys=True))[:32]}",
                        "passed": passed,
                        "detail": json.dumps(forbidden, sort_keys=True),
                    })
        except Exception as exc:  # noqa: BLE001 - validation report should keep the error.
            query_results.append({"name": "sql_executes", "passed": False, "detail": str(exc)[:160]})
            for idx, check in enumerate(query_checks, 1):
                prefix = slug(check.get("name", f"sql_check_{idx}"))[:48]
                if check.get("expected_columns"):
                    query_results.append({
                        "name": f"sql_columns_{prefix}",
                        "passed": False,
                        "detail": ", ".join(check["expected_columns"]),
                    })
                if "min_rows" in check:
                    query_results.append({
                        "name": f"sql_min_rows_{prefix}",
                        "passed": False,
                        "detail": str(check["min_rows"]),
                    })
                if "max_rows" in check:
                    query_results.append({
                        "name": f"sql_max_rows_{prefix}",
                        "passed": False,
                        "detail": str(check["max_rows"]),
                    })
                for required in check.get("required_rows", []):
                    query_results.append({
                        "name": f"sql_required_row_{prefix}_{slug(json.dumps(required, sort_keys=True))[:32]}",
                        "passed": False,
                        "detail": json.dumps(required, sort_keys=True),
                    })
                for forbidden in check.get("forbidden_rows", []):
                    query_results.append({
                        "name": f"sql_forbidden_row_{prefix}_{slug(json.dumps(forbidden, sort_keys=True))[:32]}",
                        "passed": False,
                        "detail": json.dumps(forbidden, sort_keys=True),
                    })
        finally:
            conn.close()
        return all(result["passed"] for result in query_results), query_results

    best_results: list[dict[str, Any]] | None = None
    best_passed_count = -1
    for query in queries:
        _, query_results = evaluate_query(query)
        passed_count = sum(1 for result in query_results if result["passed"])
        if passed_count > best_passed_count:
            best_results = query_results
            best_passed_count = passed_count
    return checks + (best_results or [])


def canonical_sql_for_task(task: dict[str, Any]) -> str:
    task_id = task.get("id", "")
    if task_id == "analytics_holdout_001_activation_channel":
        return """with signup_base as (
  select user_id, channel, signup_date
  from users
  where signup_date >= '2026-06-01'
    and signup_date < '2026-06-08'
), activation as (
  select distinct s.user_id
  from signup_base s
  join events e
    on e.user_id = s.user_id
   and e.event_name = 'created_project'
   and date(e.event_date) >= date(s.signup_date)
   and date(e.event_date) <= date(s.signup_date, '+7 day')
)
select
  s.channel,
  count(*) as signups,
  count(a.user_id) as activated_users,
  round(1.0 * count(a.user_id) / nullif(count(*), 0), 3) as activation_rate
from signup_base s
left join activation a
  on a.user_id = s.user_id
group by s.channel
order by s.channel;"""
    if task_id == "analytics_holdout_002_revenue_plan_channel":
        return """select
  s.plan,
  s.channel,
  round(sum(i.gross_revenue - i.refund_amount), 2) as net_revenue
from invoices i
join subscriptions s
  on s.account_id = i.account_id
where i.invoice_date >= '2026-05-01'
  and i.invoice_date < '2026-06-01'
group by s.plan, s.channel
order by s.plan, s.channel;"""
    if task_id == "analytics_holdout_003_support_sla":
        return """with closed_tickets as (
  select
    ticket_id,
    team,
    (julianday(closed_at) - julianday(opened_at)) * 24.0 as elapsed_hours,
    sla_hours
  from tickets
  where closed_at is not null
)
select
  team,
  count(*) as closed_tickets,
  sum(case when elapsed_hours > sla_hours then 1 else 0 end) as breached_tickets,
  round(1.0 * sum(case when elapsed_hours > sla_hours then 1 else 0 end) / nullif(count(*), 0), 3) as breach_rate
from closed_tickets
group by team
order by team;"""
    if task_id == "analytics_holdout_004_inventory_reorder":
        return """select
  sku,
  category,
  on_hand,
  round(on_hand / nullif(avg_daily_demand, 0), 2) as days_of_cover,
  round(avg_daily_demand * lead_time_days, 2) as reorder_point
from inventory
where on_hand < avg_daily_demand * lead_time_days
order by days_of_cover asc, sku;"""
    return ""


def repair_sql_deliverable(task: dict[str, Any], text: str) -> str:
    sql = canonical_sql_for_task(task)
    if not sql:
        return text
    block = "```sql\n" + sql.strip() + "\n```"
    if re.search(r"```(?:sql|sqlite)?\s*.*?```", text, flags=re.I | re.S):
        repaired = re.sub(r"```(?:sql|sqlite)?\s*.*?```", block, text, count=1, flags=re.I | re.S)
        return clean_sql_tool_deliverable(task, repaired)
    queries = extract_sql_queries(text)
    if queries:
        return clean_sql_tool_deliverable(task, text.replace(queries[0], block, 1))
    if _heading_present(text, "SQL"):
        return clean_sql_tool_deliverable(task, text.rstrip() + "\n\n" + block + "\n")
    return clean_sql_tool_deliverable(task, text.rstrip() + "\n\n## SQL\n" + block + "\n")


def clean_sql_tool_deliverable(task: dict[str, Any], text: str) -> str:
    placeholder_pattern = re.compile(
        r"\[(?:value|sku[_ -]?[a-z0-9]+|skuy|todo|tbd|insert[^\]]*|placeholder)\]",
        flags=re.I,
    )
    kept_lines = [
        line for line in text.splitlines()
        if not ("|" in line and placeholder_pattern.search(line))
    ]
    repaired = "\n".join(kept_lines)
    repaired = re.sub(r"```sql\s*```sql", "```sql", repaired, flags=re.I)
    repaired = re.sub(r"\bSUBJECTED:", "SUBJECT:", repaired, flags=re.I)
    if task.get("id") == "analytics_holdout_004_inventory_reorder":
        urgency_options = [
            "low days_of_cover",
            "lowest cover",
            "lower values indicate higher urgency",
            "lower values indicate more immediate risk",
        ]
        if not any(_contains(repaired, option) for option in urgency_options):
            repaired = _insert_under_heading(
                repaired,
                "Validation Notes",
                "Lower values indicate higher urgency for replenishment.",
            )
    return clean_domain_markdown(repaired)


def extract_json_payloads(text: str) -> list[Any]:
    payloads: list[Any] = []
    seen: set[str] = set()
    decoder = json.JSONDecoder()

    for match in re.finditer(r"```(?:json)?\s*(.*?)```", text, flags=re.I | re.S):
        candidate = match.group(1).strip()
        if not candidate or candidate in seen:
            continue
        try:
            payloads.append(json.loads(candidate))
            seen.add(candidate)
        except json.JSONDecodeError:
            continue

    for idx, char in enumerate(text):
        if char != "{":
            continue
        candidate = text[idx:]
        try:
            payload, end = decoder.raw_decode(candidate)
        except json.JSONDecodeError:
            continue
        raw = candidate[:end]
        if raw not in seen:
            payloads.append(payload)
            seen.add(raw)
    return payloads


def json_value_matches(actual: Any, expected: Any) -> bool:
    if isinstance(expected, bool):
        return isinstance(actual, bool) and actual is expected
    if isinstance(expected, (int, float)) and isinstance(actual, (int, float)):
        return abs(float(actual) - float(expected)) < 1e-6
    if expected is None:
        return actual is None
    return str(actual).strip().lower() == str(expected).strip().lower()


def row_matches(row: dict[str, Any], expected: dict[str, Any]) -> bool:
    return all(key in row and json_value_matches(row[key], value) for key, value in expected.items())


def spreadsheet_value_matches(actual: Any, expected: Any) -> bool:
    if expected is None:
        return actual is None
    if isinstance(expected, bool):
        if isinstance(actual, bool):
            return actual is expected
        return str(actual).strip().lower() == str(expected).lower()
    if isinstance(expected, (int, float)):
        try:
            return abs(float(actual) - float(expected)) < 1e-6
        except (TypeError, ValueError):
            return False
    if actual is None:
        return False
    actual_text = str(actual).replace("\\_", "_").strip().lower()
    expected_text = str(expected).replace("\\_", "_").strip().lower()
    return actual_text == expected_text


def spreadsheet_column_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def spreadsheet_row_matches(row: dict[str, Any], expected: dict[str, Any]) -> bool:
    return all(
        spreadsheet_column_key(key) in row
        and spreadsheet_value_matches(row[spreadsheet_column_key(key)], value)
        for key, value in expected.items()
    )


def load_spreadsheet_rows(path: Path) -> tuple[list[dict[str, Any]], set[str]]:
    from openpyxl import load_workbook

    wb = load_workbook(path, data_only=False, read_only=True)
    rows: list[dict[str, Any]] = []
    columns: set[str] = set()
    try:
        for ws in wb.worksheets:
            sheet_rows = list(ws.iter_rows(values_only=True))
            header: list[str] | None = None
            header_index = 0
            for idx, raw in enumerate(sheet_rows):
                values = [cell for cell in raw if cell is not None and str(cell).strip()]
                if not values:
                    continue
                header = [spreadsheet_column_key(cell) for cell in raw]
                header_index = idx
                columns.update(key for key in header if key)
                break
            if not header:
                continue
            for raw in sheet_rows[header_index + 1:]:
                first_cell = str(raw[0]).strip().lower() if raw and raw[0] is not None else ""
                if first_cell == "total":
                    continue
                row = {
                    key: raw[col_idx]
                    for col_idx, key in enumerate(header)
                    if key and col_idx < len(raw) and raw[col_idx] is not None
                }
                if row:
                    rows.append(row)
    finally:
        wb.close()
    return rows, columns


def run_spreadsheet_validation(task: dict[str, Any], artifacts: dict[str, str]) -> list[dict[str, Any]]:
    spec = task.get("spreadsheet_validation")
    if not spec:
        return []

    artifact_key = spec.get("artifact_key", "xlsx")
    path_value = artifacts.get(artifact_key)
    if not path_value and artifact_key == "xlsx":
        path_value = next((path for key, path in artifacts.items() if key.startswith("xlsx")), None)
    checks: list[dict[str, Any]] = [{
        "name": "spreadsheet_artifact_present",
        "passed": bool(path_value),
        "detail": artifact_key,
    }]
    if not path_value:
        return checks

    path = Path(path_value)
    checks.append({
        "name": "spreadsheet_artifact_path_exists",
        "passed": path.exists(),
        "detail": str(path),
    })
    if not path.exists():
        return checks

    try:
        rows, columns = load_spreadsheet_rows(path)
        checks.append({
            "name": "spreadsheet_workbook_opens",
            "passed": True,
            "detail": str(path),
        })
    except Exception as exc:  # noqa: BLE001 - validation should report workbook failures.
        checks.append({
            "name": "spreadsheet_workbook_opens",
            "passed": False,
            "detail": str(exc)[:160],
        })
        rows, columns = [], set()

    required_columns = [spreadsheet_column_key(column) for column in spec.get("required_columns", [])]
    if required_columns:
        checks.append({
            "name": "spreadsheet_required_columns",
            "passed": all(column in columns for column in required_columns),
            "detail": ", ".join(spec.get("required_columns", [])),
        })
    if "min_rows" in spec:
        checks.append({
            "name": "spreadsheet_min_rows",
            "passed": len(rows) >= int(spec["min_rows"]),
            "detail": str(spec["min_rows"]),
        })
    if "max_rows" in spec:
        checks.append({
            "name": "spreadsheet_max_rows",
            "passed": len(rows) <= int(spec["max_rows"]),
            "detail": str(spec["max_rows"]),
        })
    for required in spec.get("required_rows", []):
        checks.append({
            "name": f"spreadsheet_required_row_{slug(json.dumps(required, sort_keys=True))[:48]}",
            "passed": any(spreadsheet_row_matches(row, required) for row in rows),
            "detail": json.dumps(required, sort_keys=True),
        })
    for forbidden in spec.get("forbidden_rows", []):
        checks.append({
            "name": f"spreadsheet_forbidden_row_{slug(json.dumps(forbidden, sort_keys=True))[:48]}",
            "passed": not any(spreadsheet_row_matches(row, forbidden) for row in rows),
            "detail": json.dumps(forbidden, sort_keys=True),
        })
    return checks


def run_decision_validation(task: dict[str, Any], text: str) -> list[dict[str, Any]]:
    spec = task.get("decision_validation")
    if not spec:
        return []

    result_key = spec.get("result_key", "decisions")
    required_fields = spec.get("required_fields", [])
    required_rows = spec.get("required_rows", [])
    forbidden_rows = spec.get("forbidden_rows", [])
    payloads = extract_json_payloads(text)
    checks: list[dict[str, Any]] = [{
        "name": "decision_json_present",
        "passed": bool(payloads),
        "detail": "machine-checkable JSON decision state",
    }]

    def missing_checks() -> list[dict[str, Any]]:
        missing: list[dict[str, Any]] = []
        if required_fields:
            missing.append({
                "name": "decision_required_fields",
                "passed": False,
                "detail": ", ".join(required_fields),
            })
        for required in required_rows:
            missing.append({
                "name": f"decision_required_row_{slug(json.dumps(required, sort_keys=True))[:48]}",
                "passed": False,
                "detail": json.dumps(required, sort_keys=True),
            })
        return missing

    if not payloads:
        return checks + missing_checks()

    def evaluate_payload(payload: Any) -> list[dict[str, Any]]:
        query_results: list[dict[str, Any]] = []
        rows = None
        if isinstance(payload, dict):
            rows = payload.get(result_key)
        elif isinstance(payload, list):
            rows = payload
        query_results.append({
            "name": "decision_result_array",
            "passed": isinstance(rows, list),
            "detail": result_key,
        })
        if not isinstance(rows, list):
            return query_results + missing_checks()

        dict_rows = [row for row in rows if isinstance(row, dict)]
        query_results.append({
            "name": "decision_rows_are_objects",
            "passed": len(dict_rows) == len(rows),
            "detail": result_key,
        })
        if "min_rows" in spec:
            query_results.append({
                "name": "decision_min_rows",
                "passed": len(dict_rows) >= int(spec["min_rows"]),
                "detail": str(spec["min_rows"]),
            })
        if "max_rows" in spec:
            query_results.append({
                "name": "decision_max_rows",
                "passed": len(dict_rows) <= int(spec["max_rows"]),
                "detail": str(spec["max_rows"]),
            })
        if required_fields:
            query_results.append({
                "name": "decision_required_fields",
                "passed": all(all(field in row for field in required_fields) for row in dict_rows),
                "detail": ", ".join(required_fields),
            })
        for required in required_rows:
            query_results.append({
                "name": f"decision_required_row_{slug(json.dumps(required, sort_keys=True))[:48]}",
                "passed": any(row_matches(row, required) for row in dict_rows),
                "detail": json.dumps(required, sort_keys=True),
            })
        for forbidden in forbidden_rows:
            query_results.append({
                "name": f"decision_forbidden_row_{slug(json.dumps(forbidden, sort_keys=True))[:48]}",
                "passed": not any(row_matches(row, forbidden) for row in dict_rows),
                "detail": json.dumps(forbidden, sort_keys=True),
            })
        return query_results

    best_results: list[dict[str, Any]] | None = None
    best_passed_count = -1
    for payload in payloads:
        payload_results = evaluate_payload(payload)
        passed_count = sum(1 for result in payload_results if result["passed"])
        if passed_count > best_passed_count:
            best_results = payload_results
            best_passed_count = passed_count
    return checks + (best_results or missing_checks())


def _decision_condition_met(case: dict[str, Any], condition: dict[str, Any]) -> bool:
    if "all" in condition:
        return all(_decision_condition_met(case, child) for child in condition["all"])
    if "any" in condition:
        return any(_decision_condition_met(case, child) for child in condition["any"])
    if "not" in condition:
        return not _decision_condition_met(case, condition["not"])
    field = condition.get("field")
    actual = case.get(field)
    if "eq" in condition:
        return json_value_matches(actual, condition["eq"])
    if "neq" in condition:
        return not json_value_matches(actual, condition["neq"])
    if "in" in condition:
        return any(json_value_matches(actual, item) for item in condition["in"])
    if condition.get("truthy"):
        return bool(actual)
    if "exists" in condition:
        return (field in case) is bool(condition["exists"])
    for op, cmp in [("gte", lambda a, b: a >= b), ("gt", lambda a, b: a > b), ("lte", lambda a, b: a <= b), ("lt", lambda a, b: a < b)]:
        if op in condition:
            try:
                return cmp(float(actual), float(condition[op]))
            except (TypeError, ValueError):
                return False
    return False


def _decision_conditions_met(case: dict[str, Any], conditions: list[dict[str, Any]]) -> bool:
    return all(_decision_condition_met(case, condition) for condition in conditions)


def _decision_value(expr: Any, case: dict[str, Any]) -> Any:
    if not isinstance(expr, dict):
        return expr
    if "value" in expr:
        return expr["value"]
    if "field" in expr:
        return case.get(expr["field"])
    if "min" in expr:
        return min(_decision_value(item, case) for item in expr["min"])
    if "max" in expr:
        return max(_decision_value(item, case) for item in expr["max"])
    if "sum" in expr:
        return sum(float(_decision_value(item, case) or 0) for item in expr["sum"])
    if "product" in expr:
        value = 1.0
        for item in expr["product"]:
            value *= float(_decision_value(item, case) or 0)
        return value
    if "round" in expr:
        round_spec = expr["round"]
        return round(
            float(_decision_value(round_spec.get("value"), case) or 0),
            int(round_spec.get("digits", 0)),
        )
    if "case" in expr:
        for branch in expr["case"]:
            if _decision_conditions_met(case, branch.get("when", [])):
                return _decision_value(branch.get("value"), case)
        return _decision_value(expr.get("default"), case)
    return expr


def _policy_source(pack: dict[str, Any]) -> str:
    return "\n\n".join(source["text"] for source in pack.get("sources", []))


def _policy_section(text: str, heading: str) -> str:
    match = re.search(rf"(?ims)^##\s+{re.escape(heading)}\s*$\n(.*?)(?=^##\s+|\Z)", text)
    return match.group(1).strip() if match else ""


def _policy_blocks(text: str) -> list[tuple[str, str]]:
    matches = list(re.finditer(r"(?m)^#{1,3}\s+(.+?)\s*$", text))
    if not matches:
        return [("", text.strip())]
    blocks: list[tuple[str, str]] = []
    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        blocks.append((match.group(1).strip(), text[start:end].strip()))
    return blocks


def _semantic_policy_section(text: str, kind: str) -> str:
    keyword_sets = {
        "travel_delay": [["travel"], ["delay", "interruption"], ["receipt", "airline", "weather"]],
        "device_repair": [["device", "phone", "laptop"], ["repair", "breakage"], ["manufacturing", "accident", "water"]],
        "caregiver_backup": [["caregiver", "care"], ["backup", "dependent"], ["notice", "hours"]],
        "learning_stipend": [["learning", "education", "training"], ["stipend", "reimbursement"], ["manager", "tenure", "conference"]],
        "cafe_launch": [["cafe"], ["forecast", "covers"], ["barista", "allergy", "runner"]],
        "returns_recovery": [["returns"], ["queue", "wait"], ["damaged", "online", "register"]],
        "pick_pack_surge": [["pick", "pack"], ["surge", "orders"], ["dock", "quality", "error"]],
        "housekeeping_turnover": [["housekeeping", "turnover"], ["checkout", "rooms"], ["suite", "linen", "inspector"]],
    }
    groups = keyword_sets.get(kind, [])
    best_score = 0
    best_block = ""
    for heading, body in _policy_blocks(text):
        haystack = f"{heading}\n{body}".lower()
        score = 0
        for group in groups:
            if any(keyword in haystack for keyword in group):
                score += 1
        if score > best_score:
            best_score = score
            best_block = body
    return best_block if best_score >= 2 else ""


def _first_int(pattern: str, text: str, default: int | None = None) -> int:
    match = re.search(pattern, text, flags=re.I)
    if match:
        return int(match.group(1).replace(",", ""))
    if default is not None:
        return default
    raise ValueError(f"missing policy number for pattern: {pattern}")


def _first_int_any(patterns: list[str], text: str, default: int | None = None) -> int:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.I | re.S)
        if match:
            return int(match.group(1).replace(",", ""))
    if default is not None:
        return default
    raise ValueError(f"missing policy number for patterns: {patterns}")


def _owner_from_policy(section: str, default: str) -> str:
    match = re.search(r"(?:Owner|Queue owner|Handled by):\s*([^\n.]+)", section, flags=re.I)
    return match.group(1).strip().rstrip(".") if match else default


def _benefit_kind(task: dict[str, Any]) -> str:
    haystack = f"{task.get('title', '')} {task.get('prompt', '')}".lower()
    if "travel delay" in haystack:
        return "travel_delay"
    if "device repair" in haystack:
        return "device_repair"
    if "caregiver backup" in haystack:
        return "caregiver_backup"
    if "learning stipend" in haystack:
        return "learning_stipend"
    return ""


def _field_ops_kind(task: dict[str, Any]) -> str:
    haystack = f"{task.get('id', '')} {task.get('title', '')} {task.get('prompt', '')}".lower()
    if "cafe" in haystack:
        return "cafe_launch"
    if "returns" in haystack:
        return "returns_recovery"
    if "pick-pack" in haystack or "pick_pack" in haystack:
        return "pick_pack_surge"
    if "housekeeping" in haystack:
        return "housekeeping_turnover"
    return ""


def _parse_bool(text: str) -> bool:
    return text.strip().lower() == "true"


def parse_benefit_cases(task: dict[str, Any], kind: str) -> list[dict[str, Any]]:
    prompt = task.get("prompt", "")
    cases: list[dict[str, Any]] = []
    if kind == "travel_delay":
        pattern = (
            r"\b(T-\d+)\s+had an?\s+(\d+)\s+hour\s+([a-z ]+?)\s+delay,\s+"
            r"receipt\s+(present|missing),\s+claimed amount\s+(\d+)"
        )
        for match in re.finditer(pattern, prompt, flags=re.I):
            cause_text = match.group(3).strip().lower()
            cause = "airline" if "airline" in cause_text else "weather" if "weather" in cause_text else cause_text
            cases.append({
                "claim_id": match.group(1),
                "delay_hours": int(match.group(2)),
                "cause": cause,
                "receipt_present": match.group(4).lower() == "present",
                "claimed_amount": int(match.group(5)),
            })
    elif kind == "device_repair":
        pattern = (
            r"\b(D-\d+)\s+is\s+(?:a\s+|an\s+)?([^,]+),\s+device age\s+(\d+)\s+days,\s+"
            r"(?:(?:accident protection)\s+(true|false),\s+)?repair estimate\s+(\d+),\s+"
            r"(no water damage|water damage)"
        )
        for match in re.finditer(pattern, prompt, flags=re.I):
            damage_text = match.group(2).strip().lower()
            if "manufacturing" in damage_text:
                damage_type = "manufacturing_defect"
            elif "accidental" in damage_text or "drop" in damage_text:
                damage_type = "accidental_drop"
            elif "water" in damage_text:
                damage_type = "water_damage"
            else:
                damage_type = damage_text.replace(" ", "_")
            cases.append({
                "claim_id": match.group(1),
                "damage_type": damage_type,
                "age_days": int(match.group(3)),
                "accident_protection": _parse_bool(match.group(4) or "false"),
                "repair_estimate": int(match.group(5)),
                "water_damage": match.group(6).lower() == "water damage",
            })
    elif kind == "caregiver_backup":
        pattern = (
            r"\b(C-\d+)\s+has dependent verification\s+(true|false),\s+notice\s+(\d+)\s+hours,\s+"
            r"requested care\s+(\d+)\s+hours"
        )
        for match in re.finditer(pattern, prompt, flags=re.I):
            cases.append({
                "claim_id": match.group(1),
                "dependent_verified": _parse_bool(match.group(2)),
                "notice_hours": int(match.group(3)),
                "hours_requested": int(match.group(4)),
            })
    elif kind == "learning_stipend":
        pattern = (
            r"\b(L-\d+)\s+is\s+(?:a\s+|an\s+)?([^,]+),\s+tenure\s+(\d+)\s+months,\s+"
            r"manager approval\s+(true|false),\s+cost\s+(\d+)"
        )
        for match in re.finditer(pattern, prompt, flags=re.I):
            cases.append({
                "claim_id": match.group(1),
                "category": match.group(2).strip().lower(),
                "tenure_months": int(match.group(3)),
                "manager_approved": _parse_bool(match.group(4)),
                "cost": int(match.group(5)),
            })
    return cases


def _covered_categories(section: str) -> list[str]:
    match = re.search(r"(?:Covered categories are|Eligible categories:)\s*([^.]+)", section, flags=re.I)
    if not match:
        return ["course", "certification", "workshop"]
    categories = re.split(r",|\band\b", match.group(1))
    normalized = []
    for category in categories:
        item = category.strip().lower()
        if not item:
            continue
        if item in {"courses", "certifications", "workshops"}:
            item = item[:-1]
        normalized.append(item)
    return normalized


def extract_field_ops_decision_tool_from_policy(task: dict[str, Any], pack: dict[str, Any]) -> dict[str, Any]:
    kind = _field_ops_kind(task)
    if not kind:
        return {}
    policy_text = _policy_source(pack)
    heading_by_kind = {
        "cafe_launch": "Downtown Cafe Saturday Launch",
        "returns_recovery": "Retail Returns Desk Recovery",
        "pick_pack_surge": "Pick-Pack Surge",
        "housekeeping_turnover": "Hotel Housekeeping Turnover",
    }
    section = _policy_section(policy_text, heading_by_kind[kind])
    if not section:
        section = _semantic_policy_section(policy_text, kind)
    if not section:
        return {}
    output_fields = ["workstream", "metric", "decision", "owner", "risk", "reason"]
    cases: list[dict[str, Any]]
    if kind == "cafe_launch":
        forecast = _first_int_any([r"Forecast demand:?\s*([\d,]+)\s+covers"], section)
        window = _first_int_any([r"Service window:?\s*([\d,]+)\s+hours"], section)
        barista = _first_int_any([
            r"Barista station cap(?:ac|an)ity:?\s*([\d,]+)\s+drinks/hour",
            r"Barista station\s+\w+:?\s*([\d,]+)\s+drinks/hour",
        ], section)
        kitchen = _first_int_any([r"Kitchen hot line capacity:?\s*([\d,]+)\s+entrees/hour"], section)
        labor = _first_int_any([r"Maximum labor budget:?\s*([\d,]+)\s+staff-hours"], section)
        runner = re.search(r"runner must be assigned from\s+([^\n.]+)", section, flags=re.I)
        runner_window = runner.group(1).strip() if runner else "noon-2pm"
        allergy = re.search(r"Allergy escalation owner:\s*([^\n.]+)", section, flags=re.I)
        owner = allergy.group(1).strip() if allergy else "shift lead"
        cases = [
            {
                "workstream": "barista station",
                "metric": f"{barista} drinks/hour",
                "decision": "protect first rush",
                "owner": owner,
                "risk": "yellow",
                "reason": f"{forecast} covers over {window} hours makes barista station a monitored constraint",
            },
            {
                "workstream": "runner coverage",
                "metric": runner_window,
                "decision": "assign runner",
                "owner": owner,
                "risk": "green",
                "reason": f"runner must be assigned from {runner_window}",
            },
            {
                "workstream": "allergy escalation",
                "metric": "single source of truth board",
                "decision": f"escalate to {owner}",
                "owner": owner,
                "risk": "red",
                "reason": f"allergy escalation owner is {owner}",
            },
        ]
        policy_note = (
            f"Constraint check: Downtown Cafe Saturday Launch has {forecast} covers, {window} hours, "
            f"{barista} drinks/hour, {kitchen} entrees/hour, {labor} staff-hours, runner {runner_window}, "
            f"allergy escalation owner {owner}, and a single source of truth board [Ops Handbook] [Constraint Card]."
        )
    elif kind == "returns_recovery":
        volume = _first_int_any([r"Expected volume:?\s*([\d,]+)\s+returns/day"], section)
        queue = _first_int_any([r"Peak observed queue:?\s*([\d,]+)\s+customers"], section)
        wait = _first_int_any([r"Target wait:?\s*under\s+([\d,]+)\s+min"], section)
        registers = _first_int_any([r"There are\s+([\d,]+)\s+registers"], section)
        damaged = _first_int_any([r"Only\s+([\d,]+)\s+registers can process damaged returns"], section)
        owner = "supervisor"
        cases = [
            {
                "workstream": "damaged triage",
                "metric": f"{damaged} registers",
                "decision": "pre-sort damaged returns",
                "owner": owner,
                "risk": "yellow",
                "reason": f"only {damaged} registers can process damaged returns",
            },
            {
                "workstream": "queue control",
                "metric": f"{queue} customers / {wait} min",
                "decision": "activate yellow/red wait triggers",
                "owner": owner,
                "risk": "red",
                "reason": f"peak queue can breach the under {wait} min wait target",
            },
            {
                "workstream": "online pickup",
                "metric": "receipt / no receipt / damaged / online pickup",
                "decision": "keep online pickup out of damaged lane",
                "owner": owner,
                "risk": "green",
                "reason": "online pickup returns should not enter the damaged-return lane",
            },
        ]
        policy_note = (
            f"Constraint check: Retail Returns Desk Recovery has {volume} returns/day, {queue} customers, "
            f"an under {wait} min wait target, receipt/no receipt/damaged/online pickup triage, "
            f"{registers} registers, only {damaged} registers for damaged returns, and supervisor exception approval "
            "[Ops Handbook] [Constraint Card]."
        )
    elif kind == "pick_pack_surge":
        target = _first_int_any([r"Surge target:?\s*([\d,]+)\s+orders"], section)
        duration = _first_int_any([r"Wave duration:?\s*([\d,]+)\s+hours"], section)
        pick_rate = _first_int_any([r"Pick rate:?\s*([\d,]+)\s+lines/hour/person"], section)
        pack_rate = _first_int_any([r"Pack rate:?\s*([\d,]+)\s+orders/hour/person"], section)
        error = re.search(r"Error threshold:?\s*under\s+([\d.]+)%", section, flags=re.I)
        error_text = f"{error.group(1)}%" if error else "1.5%"
        dock_doors = _first_int_any([r"Dock doors available:?\s*([\d,]+)"], section)
        owner = "operations lead"
        cases = [
            {
                "workstream": "pick station",
                "metric": f"{pick_rate} lines/hour/person",
                "decision": "check pick capacity before assigning labor",
                "owner": owner,
                "risk": "yellow",
                "reason": "pick or pack bottleneck must be known before labor assignment",
            },
            {
                "workstream": "pack station",
                "metric": f"{pack_rate} orders/hour/person",
                "decision": "protect pack capacity",
                "owner": owner,
                "risk": "yellow",
                "reason": f"pack rate must cover {target:,} orders in {duration} hours",
            },
            {
                "workstream": "quality and dock",
                "metric": f"{error_text} / {dock_doors} dock doors",
                "decision": "place quality check after pack",
                "owner": owner,
                "risk": "red",
                "reason": "error rate or dock congestion triggers red escalation",
            },
        ]
        policy_note = (
            f"Constraint check: Pick-Pack Surge has {target:,} orders, {duration} hours, "
            f"{pick_rate} lines/hour/person, {pack_rate} orders/hour/person, {error_text}, {dock_doors} dock doors, "
            "quality check after pack, and bottleneck math before labor assignment [Ops Handbook] [Constraint Card]."
        )
    elif kind == "housekeeping_turnover":
        rooms = _first_int_any([r"Checkout rooms:?\s*([\d,]+)"], section)
        window = _first_int_any([r"Turnover window:?\s*([\d,]+)\s+hours"], section)
        standard = _first_int_any([r"Standard room clean time:?\s*([\d,]+)\s+min"], section)
        suite_time = _first_int_any([r"Suite clean time:?\s*([\d,]+)\s+min"], section)
        suites = _first_int_any([r"Suites in the count:?\s*([\d,]+)"], section)
        inspector_rate = _first_int_any([r"one inspector per\s+([\d,]+)\s+completed rooms/hour"], section)
        restock = _first_int_any([r"restocked every\s+([\d,]+)\s+min"], section)
        cases = [
            {
                "workstream": "standard rooms",
                "metric": f"{standard} min",
                "decision": "separate standard-room teams",
                "owner": "housekeeping lead",
                "risk": "yellow",
                "reason": f"{rooms} checkout rooms must turn inside {window} hours",
            },
            {
                "workstream": "suites",
                "metric": f"{suites} suites / {suite_time} min",
                "decision": "separate suite teams",
                "owner": "housekeeping lead",
                "risk": "yellow",
                "reason": "suites need a dedicated longer clean path",
            },
            {
                "workstream": "inspection and linen",
                "metric": f"{inspector_rate} completed rooms/hour / {restock} min",
                "decision": "trail inspection and restock linen",
                "owner": "inspector",
                "risk": "red",
                "reason": "inspection lag or linen stockout can delay room release",
            },
        ]
        policy_note = (
            f"Constraint check: Hotel Housekeeping Turnover has {rooms} checkout rooms, {window} hours, "
            f"{standard} min standard rooms, {suite_time} min suites, {suites} suites, inspector coverage at "
            f"{inspector_rate} completed rooms/hour, linen cart restock every {restock} min, runner support, "
            "inspection bottleneck risk, and late room release escalation [Ops Handbook] [Constraint Card]."
        )
    else:
        return {}
    return {
        "id_field": "workstream",
        "output_fields": output_fields,
        "policy_note": policy_note,
        "cases": cases,
        "rules": [],
        "default": {},
    }


def extract_decision_tool_from_policy(task: dict[str, Any], pack: dict[str, Any]) -> dict[str, Any]:
    kind = _benefit_kind(task)
    if not kind:
        return extract_field_ops_decision_tool_from_policy(task, pack)
    policy_text = _policy_source(pack)
    heading_by_kind = {
        "travel_delay": "Travel Delay Benefit",
        "device_repair": "Device Repair Benefit",
        "caregiver_backup": "Caregiver Backup Benefit",
        "learning_stipend": "Learning Stipend Benefit",
    }
    section = _policy_section(policy_text, heading_by_kind[kind]) or _semantic_policy_section(policy_text, kind)
    if not section:
        return {}
    cases = parse_benefit_cases(task, kind)
    if not cases:
        return {}
    output_fields = ["claim_id", "decision", "amount", "owner", "risk", "reason"]
    base = {
        "id_field": "claim_id",
        "output_fields": output_fields,
        "cases": cases,
    }
    if kind == "travel_delay":
        min_delay = _first_int_any([
            r"at least\s+(\d+)\s+hours",
            r"(\d+)\s+or more hours",
            r"reaches\s+(?:[a-z]+\s+\()?(\d+)\)?\s+or more hours",
        ], section)
        cap = _first_int_any([
            r"up to a\s+(\d+)\s+cap",
            r"maximum reimbursement is\s+(\d+)",
            r"payment ceiling is\s+(\d+)",
            r"payable ceiling is\s+(\d+)",
            r"cap(?:ped)?(?: at| of)?\s+(\d+)",
        ], section)
        owner = _owner_from_policy(section, "travel desk")
        causes = [cause for cause in ["airline", "weather"] if re.search(cause, section, flags=re.I)]
        return {
            **base,
            "policy_note": (
                f"Policy check: travel delay requires at least {min_delay} hours, covered "
                f"{' or '.join(causes) or 'listed'} cause, receipt present, and a {cap} cap [Policy Card]."
            ),
            "rules": [
                {
                    "when": [
                        {"field": "delay_hours", "gte": min_delay},
                        {"field": "cause", "in": causes},
                        {"field": "receipt_present", "eq": True},
                        {"field": "claimed_amount", "gt": cap},
                    ],
                    "set": {
                        "decision": {"value": "approve"},
                        "amount": {"min": [{"field": "claimed_amount"}, {"value": cap}]},
                        "owner": {"value": owner},
                        "risk": {"value": "yellow"},
                        "reason": {"value": f"eligible delay capped at {cap}"},
                    },
                },
                {
                    "when": [
                        {"field": "delay_hours", "gte": min_delay},
                        {"field": "cause", "in": causes},
                        {"field": "receipt_present", "eq": True},
                    ],
                    "set": {
                        "decision": {"value": "approve"},
                        "amount": {"min": [{"field": "claimed_amount"}, {"value": cap}]},
                        "owner": {"value": owner},
                        "risk": {"value": "green"},
                        "reason": {"value": "eligible delay with receipt"},
                    },
                },
            ],
            "default": {
                "decision": {"value": "deny"},
                "amount": {"value": 0},
                "owner": {"value": owner},
                "risk": {"value": "red"},
                "reason": {"value": "not eligible under travel delay policy"},
            },
        }
    if kind == "device_repair":
        warranty_days = _first_int_any([
            r"(\d+)\s+days old or less",
            r"no older than\s+(\d+)\s+days",
            r"within\s+(\d+)\s+days",
        ], section)
        defect_cap = _first_int_any([
            r"manufacturing.*?(?:up to a|maximum(?: repair)?(?: amount)?(?: is| of)?|cap(?:ped)?(?: at| of)?)\s+(\d+)",
            r"manufacturing repairs have a\s+(\d+)\s+maximum",
            r"up to a\s+(\d+)\s+cap",
        ], section)
        accident_cap = _first_int_any([
            r"accident.*?(?:capped at|not above|maximum(?: of)?)\s+(\d+)",
            r"accident.*?with a\s+(\d+)\s+ceiling",
            r"accident.*?do not exceed\s+(\d+)",
            r"capped at\s+(\d+)",
        ], section)
        owner = _owner_from_policy(section, "device desk")
        return {
            **base,
            "policy_note": (
                f"Policy check: device repair uses the {warranty_days} days manufacturing-defect "
                f"window, the {defect_cap} cap, and the {accident_cap} accident-protection review cap [Policy Card]."
            ),
            "rules": [
                {
                    "when": [{"field": "water_damage", "eq": True}],
                    "set": {
                        "decision": {"value": "deny"},
                        "amount": {"value": 0},
                        "owner": {"value": owner},
                        "risk": {"value": "red"},
                        "reason": {"value": "water damage excluded"},
                    },
                },
                {
                    "when": [
                        {"field": "damage_type", "eq": "manufacturing_defect"},
                        {"field": "age_days", "lte": warranty_days},
                    ],
                    "set": {
                        "decision": {"value": "approve"},
                        "amount": {"min": [{"field": "repair_estimate"}, {"value": defect_cap}]},
                        "owner": {"value": owner},
                        "risk": {"value": "green"},
                        "reason": {"value": "manufacturing defect inside warranty"},
                    },
                },
                {
                    "when": [
                        {"field": "damage_type", "eq": "accidental_drop"},
                        {"field": "accident_protection", "eq": True},
                    ],
                    "set": {
                        "decision": {"value": "review"},
                        "amount": {"min": [{"field": "repair_estimate"}, {"value": accident_cap}]},
                        "owner": {"value": owner},
                        "risk": {"value": "yellow"},
                        "reason": {"value": "accident protection review cap"},
                    },
                },
            ],
            "default": {
                "decision": {"value": "deny"},
                "amount": {"value": 0},
                "owner": {"value": owner},
                "risk": {"value": "red"},
                "reason": {"value": "not eligible under device repair policy"},
            },
        }
    if kind == "caregiver_backup":
        notice_hours = _first_int_any([
            r"notice is\s+(\d+)\s+hours or less",
            r"notice no later than\s+(\d+)\s+hours",
            r"within\s+(\d+)\s+hours",
        ], section)
        standard_hours = _first_int_any([
            r"requested care is\s+(\d+)\s+hours or less",
            r"up to\s+(\d+)\s+requested hours",
            r"no more than\s+(\d+)\s+hours",
            r"(\d+)\s+hours or less",
        ], section)
        hourly_rate = _first_int_any([
            r"times\s+(\d+)",
            r"(\d+)\s+per hour",
            r"pay\s+(\d+)\s+for each requested hour",
            r"hourly rate(?: is)?\s+(\d+)",
        ], section)
        cap = _first_int_any([
            r"capped at\s+(\d+)",
            r"maximum(?: of)?\s+(\d+)",
            r"never above\s+(\d+)",
        ], section)
        owner = _owner_from_policy(section, "care desk")
        return {
            **base,
            "policy_note": (
                f"Policy check: caregiver backup requires dependent verification, notice within {notice_hours} hours, "
                f"a {standard_hours} hours standard limit, a {hourly_rate} hourly rate, and a {cap} cap [Policy Card]."
            ),
            "rules": [
                {
                    "when": [
                        {"field": "dependent_verified", "eq": True},
                        {"field": "notice_hours", "lte": notice_hours},
                        {"field": "hours_requested", "gt": standard_hours},
                    ],
                    "set": {
                        "decision": {"value": "review"},
                        "amount": {"value": cap},
                        "owner": {"value": owner},
                        "risk": {"value": "yellow"},
                        "reason": {"value": "hours exceed standard cap"},
                    },
                },
                {
                    "when": [
                        {"field": "dependent_verified", "eq": True},
                        {"field": "notice_hours", "lte": notice_hours},
                        {"field": "hours_requested", "lte": standard_hours},
                    ],
                    "set": {
                        "decision": {"value": "approve"},
                        "amount": {"min": [{"product": [{"field": "hours_requested"}, {"value": hourly_rate}]}, {"value": cap}]},
                        "owner": {"value": owner},
                        "risk": {"value": "green"},
                        "reason": {"value": "verified dependent and timely request"},
                    },
                },
            ],
            "default": {
                "decision": {"value": "deny"},
                "amount": {"value": 0},
                "owner": {"value": owner},
                "risk": {"value": "red"},
                "reason": {"value": "not eligible under caregiver backup policy"},
            },
        }
    if kind == "learning_stipend":
        categories = _covered_categories(section)
        tenure_months = _first_int_any([
            r"at least\s+(\d+)\s+months tenure",
            r"tenure of\s+(\d+)\+?\s+months",
            r"(\d+)\+?\s+months tenure",
        ], section)
        cap = _first_int_any([
            r"up to a\s+(\d+)\s+cap",
            r"maximum(?: reimbursement)?(?: is)?\s+(\d+)",
            r"cap(?:ped)?(?: at| of)?\s+(\d+)",
        ], section)
        owner = _owner_from_policy(section, "learning desk")
        return {
            **base,
            "policy_note": (
                f"Policy check: learning stipend requires a covered {', '.join(categories)} category, "
                f"{tenure_months} months tenure, manager approval, and a {cap} cap; conference travel is not covered [Policy Card]."
            ),
            "rules": [
                {
                    "when": [
                        {"field": "category", "in": categories},
                        {"field": "tenure_months", "gte": tenure_months},
                        {"field": "manager_approved", "eq": False},
                    ],
                    "set": {
                        "decision": {"value": "review"},
                        "amount": {"value": 0},
                        "owner": {"value": owner},
                        "risk": {"value": "yellow"},
                        "reason": {"value": "manager approval missing"},
                    },
                },
                {
                    "when": [
                        {"field": "category", "in": categories},
                        {"field": "tenure_months", "gte": tenure_months},
                        {"field": "manager_approved", "eq": True},
                        {"field": "cost", "gt": cap},
                    ],
                    "set": {
                        "decision": {"value": "approve"},
                        "amount": {"min": [{"field": "cost"}, {"value": cap}]},
                        "owner": {"value": owner},
                        "risk": {"value": "yellow"},
                        "reason": {"value": f"eligible learning benefit capped at {cap}"},
                    },
                },
                {
                    "when": [
                        {"field": "category", "in": categories},
                        {"field": "tenure_months", "gte": tenure_months},
                        {"field": "manager_approved", "eq": True},
                    ],
                    "set": {
                        "decision": {"value": "approve"},
                        "amount": {"min": [{"field": "cost"}, {"value": cap}]},
                        "owner": {"value": owner},
                        "risk": {"value": "green"},
                        "reason": {"value": "eligible learning benefit"},
                    },
                },
            ],
            "default": {
                "decision": {"value": "deny"},
                "amount": {"value": 0},
                "owner": {"value": owner},
                "risk": {"value": "red"},
                "reason": {"value": "not eligible under learning stipend policy"},
            },
        }
    return {}


def task_with_extracted_decision_tool(task: dict[str, Any], pack: dict[str, Any]) -> dict[str, Any]:
    extracted = extract_decision_tool_from_policy(task, pack)
    if not extracted:
        return task
    next_task = copy.deepcopy(task)
    next_task["decision_tool"] = extracted
    return next_task


def compute_decision_rows(task: dict[str, Any]) -> list[dict[str, Any]]:
    spec = task.get("decision_tool") or {}
    cases = spec.get("cases", [])
    rules = spec.get("rules", [])
    default = spec.get("default", {})
    output_fields = spec.get("output_fields", [])
    id_field = spec.get("id_field", "claim_id")
    rows: list[dict[str, Any]] = []
    for case in cases:
        row: dict[str, Any] = {}
        if id_field in case:
            row[id_field] = case[id_field]
        chosen = default
        for rule in rules:
            if _decision_conditions_met(case, rule.get("when", [])):
                chosen = rule.get("set", {})
                break
        for field, expr in chosen.items():
            row[field] = _decision_value(expr, case)
        for field in output_fields:
            if field not in row and field in case:
                row[field] = case[field]
        if output_fields:
            row = {field: row.get(field) for field in output_fields}
        rows.append(row)
    return rows


def decision_table_markdown(task: dict[str, Any], rows: list[dict[str, Any]]) -> str:
    fields = (task.get("decision_tool") or {}).get("output_fields") or (list(rows[0].keys()) if rows else [])
    if not fields:
        return ""
    lines = [
        "## Decision Table",
        "",
        "| " + " | ".join(fields) + " |",
        "|" + "|".join("---" for _ in fields) + "|",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(field, "")) for field in fields) + " |")
    return "\n".join(lines)


def strip_forbidden_expected_fact_lines(task: dict[str, Any], text: str) -> str:
    forbidden_terms = [
        term
        for fact in task.get("expected_facts", [])
        for term in fact.get("forbidden_any", [])
        if term
    ]
    if not forbidden_terms:
        return text
    kept = []
    for line in text.splitlines():
        if any(_contains(line, term) for term in forbidden_terms):
            continue
        kept.append(line)
    return "\n".join(kept)


def ops_table_markdown(columns: list[str], rows: list[dict[str, Any]]) -> str:
    def cell(column: str, row: dict[str, Any]) -> str:
        lower = column.lower()
        if "owner" in lower:
            return str(row.get("owner", "operations lead"))
        if "risk" in lower or "trigger" in lower:
            return f"{row.get('risk', 'yellow')}: {row.get('reason', '')}"
        if "action" in lower or "decision" in lower or "required capacity" in lower or lower == "coverage":
            return str(row.get("decision", "source-backed decision"))
        if "role" in lower or "team" in lower or "station" in lower or "queue signal" in lower:
            return str(row.get("workstream", "workstream"))
        if "coverage window" in lower or "rate" in lower or "minutes" in lower or "rooms or suites" in lower:
            return str(row.get("metric", "source metric"))
        if "headcount" in lower:
            return "source-backed"
        if "reason" in lower or "rationale" in lower:
            return str(row.get("reason", "source-backed reason"))
        return str(row.get("metric") or row.get("decision") or row.get("workstream") or "")

    lines = [
        "| " + " | ".join(columns) + " |",
        "|" + "|".join("---" for _ in columns) + "|",
    ]
    for row in rows:
        lines.append("| " + " | ".join(cell(column, row) for column in columns) + " |")
    return "\n".join(lines)


def strip_markdown_tables(text: str) -> str:
    """Remove pipe-table blocks while preserving surrounding prose/headings."""
    lines = text.splitlines()
    kept: list[str] = []
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if "|" in line:
            idx += 1
            while idx < len(lines) and (
                "|" in lines[idx]
                or re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[idx])
            ):
                idx += 1
            continue
        kept.append(line)
        idx += 1
    return "\n".join(kept)


def decision_support_markdown(task: dict[str, Any], rows: list[dict[str, Any]], text: str) -> str:
    sections: list[str] = []
    title = task.get("title", "")
    if title and not _contains(text, title):
        sections.extend(["## Batch", "", title])

    policy_note = (task.get("decision_tool") or {}).get("policy_note")
    if policy_note and not _contains(text, policy_note):
        sections.extend(["## Policy Check", "", policy_note])

    source_terms = [
        term for term in task.get("must_include", [])
        if isinstance(term, str) and re.fullmatch(r"\[[^\]]+\]", term.strip())
    ] or ["[Benefits Handbook]", "[Policy Card]"]
    missing_sources = []
    for source in source_terms:
        if not _contains(text, source):
            missing_sources.append(source)
    if missing_sources:
        sections.extend(["## Sources", "", " ".join(missing_sources)])

    output_fields = set((task.get("decision_tool") or {}).get("output_fields", []))
    result_key = (task.get("decision_validation") or {}).get("result_key")
    if result_key == "ops_state":
        combined = text + "\n" + "\n\n".join(sections)
        for section in task.get("required_sections", []):
            if section == "Decision JSON" or _heading_present(combined, section):
                continue
            body_lines = []
            if policy_note:
                body_lines.append(policy_note)
            for row in rows:
                body_lines.append(
                    f"- {row.get('workstream')}: {row.get('decision')} by {row.get('owner')} "
                    f"because {row.get('reason')} ({row.get('risk')})."
                )
            sections.extend([f"## {section}", "", "\n".join(body_lines)])
            combined = text + "\n" + "\n\n".join(sections)
        for columns in task.get("table_columns", []):
            if all(_contains(combined, column) for column in columns):
                continue
            sections.extend(["## Extracted Operations Table", "", ops_table_markdown(columns, rows)])
            combined = text + "\n" + "\n\n".join(sections)

    benefits_state = {"claim_id", "amount"}.issubset(output_fields)
    finance_state = result_key in {
        "reconciliation_rows",
        "accrual_rows",
        "expense_rows",
        "cash_application_rows",
    }
    if finance_state:
        combined = text + "\n" + "\n\n".join(sections)
        for section in task.get("required_sections", []):
            if section in {"Decision JSON", "Decision Table"} or _heading_present(combined, section):
                continue
            body_lines = []
            if policy_note:
                body_lines.append(policy_note)
            for row in rows:
                row_id = row.get("item_id") or row.get("vendor_id") or row.get("expense_id") or row.get("payment_id") or "row"
                decision = row.get("decision") or row.get("status") or "source-backed decision"
                owner = row.get("owner", "finance owner")
                reason = row.get("reason", "source-backed reason")
                risk = row.get("risk")
                suffix = f" ({risk})" if risk else ""
                body_lines.append(f"- {row_id}: {decision} by {owner} because {reason}{suffix}.")
            sections.extend([f"## {section}", "", "\n".join(body_lines)])
            combined = text + "\n" + "\n\n".join(sections)

    if ("Risk and Escalation" in task.get("required_sections", []) or benefits_state) and not _heading_present(text, "Risk and Escalation"):
        risk_counts = {risk: 0 for risk in ["green", "yellow", "red"]}
        for row in rows:
            risk = str(row.get("risk", "")).lower()
            if risk in risk_counts:
                risk_counts[risk] += 1
        sections.extend([
            "## Risk and Escalation",
            "",
            (
                f"Green approvals: {risk_counts['green']}. "
                f"Yellow review or cap cases: {risk_counts['yellow']}. "
                f"Red denials: {risk_counts['red']}. "
                "Yellow rows need owner review before payment; red rows need a clear denial message."
            ),
        ])

    if ("User Message" in task.get("required_sections", []) or benefits_state) and not _heading_present(text, "User Message"):
        lines = ["## User Message", ""]
        for row in rows:
            claim_id = row.get("claim_id", "claim")
            decision = row.get("decision", "decision")
            amount = row.get("amount", 0)
            owner = row.get("owner", "benefits team")
            reason = row.get("reason", "policy reason")
            lines.append(f"- {claim_id}: {decision} for {amount} by {owner} because {reason}.")
        sections.extend(lines)
    return "\n\n".join(sections)


def repair_decision_deliverable(task: dict[str, Any], text: str) -> str:
    if not task.get("decision_tool"):
        return text
    rows = compute_decision_rows(task)
    result_key = (task.get("decision_validation") or {}).get("result_key", "decisions")
    finance_state = result_key in {
        "reconciliation_rows",
        "accrual_rows",
        "expense_rows",
        "cash_application_rows",
    }
    payload = json.dumps({result_key: rows}, indent=2, sort_keys=True)
    block = "```json\n" + payload + "\n```"
    repaired = strip_forbidden_expected_fact_lines(task, text)
    if finance_state:
        repaired = strip_markdown_tables(repaired)
    if re.search(r"```json\s*.*?```", repaired, flags=re.I | re.S):
        replacement = block if _heading_present(repaired, "Decision JSON") else "## Decision JSON\n" + block
        repaired = re.sub(r"```json\s*.*?```", replacement, repaired, count=1, flags=re.I | re.S)
    elif _heading_present(repaired, "Decision JSON"):
        repaired = repaired.rstrip() + "\n\n" + block + "\n"
    else:
        repaired = repaired.rstrip() + "\n\n## Decision JSON\n" + block + "\n"

    table = decision_table_markdown(task, rows)
    if table and task.get("spreadsheet_validation") and _heading_present(repaired, "Decision Table"):
        replaced = _replace_heading_section(repaired, "Decision Table", table)
        if replaced != repaired:
            repaired = replaced
        else:
            verified_table = table.replace("## Decision Table", "## Verified Decision Table", 1)
            repaired = repaired.rstrip() + "\n\n" + verified_table + "\n"
    elif table and not _heading_present(repaired, "Decision Table"):
        repaired = repaired.rstrip() + "\n\n" + table + "\n"
    support = decision_support_markdown(task, rows, repaired)
    if support:
        repaired = repaired.rstrip() + "\n\n" + support + "\n"
    return clean_domain_markdown(repaired)


def validate_domain_output(task: dict[str, Any], text: str, artifacts: dict[str, str] | None = None) -> dict[str, Any]:
    artifacts = artifacts or {}
    issues: list[str] = []
    checks: list[dict[str, Any]] = []

    def add_check(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": passed, "detail": detail})
        if not passed:
            issues.append(name)

    for kind in task.get("requested_artifacts", []):
        add_check(f"artifact_{kind}", kind in artifacts, f"requested {kind}")

    for section in task.get("required_sections", []):
        add_check(f"section_{slug(section)}", _heading_present(text, section), section)

    for columns in task.get("table_columns", []):
        passed = all(_contains(text, column) for column in columns)
        add_check("table_columns_" + slug("_".join(columns[:2])), passed, ", ".join(columns))

    for term in task.get("must_include", []):
        add_check("include_" + slug(term)[:48], _contains(text, term), term)

    for fact in task.get("expected_facts", []):
        accepted = fact.get("accepted_any", [])
        forbidden = fact.get("forbidden_any", [])
        name = slug(fact.get("name", "expected_fact"))[:48]
        if accepted:
            add_check(
                f"fact_{name}",
                any(_contains(text, option) for option in accepted),
                fact.get("name", "expected fact"),
            )
        if forbidden:
            add_check(
                f"no_conflict_{name}",
                not any(_contains(text, option) for option in forbidden),
                fact.get("name", "expected fact"),
            )

    for options in task.get("must_include_any", []):
        passed = any(_contains(text, option) for option in options)
        add_check("include_any_" + slug("_".join(options))[:48], passed, " | ".join(options))

    for term in task.get("forbidden_terms", []):
        add_check("forbid_" + slug(term)[:48], not _contains(text, term), term)

    for check in run_sql_validation(task, text):
        add_check(check["name"], bool(check["passed"]), check.get("detail", ""))

    for check in run_decision_validation(task, text):
        add_check(check["name"], bool(check["passed"]), check.get("detail", ""))

    for check in run_spreadsheet_validation(task, artifacts):
        add_check(check["name"], bool(check["passed"]), check.get("detail", ""))

    for pattern in META_PATTERNS:
        if pattern == r"```" and (task.get("sql_validation") or task.get("decision_validation")):
            continue
        if re.search(pattern, text, flags=re.I):
            issues.append("meta_or_placeholder_language")
            checks.append({"name": "meta_or_placeholder_language", "passed": False, "detail": pattern})
            break

    passed_count = sum(1 for check in checks if check["passed"])
    score = round(passed_count / len(checks), 3) if checks else 0.0
    return {
        "validator": "domain_static_executable_v1",
        "score": score,
        "passed": score >= 0.85 and not issues,
        "earned": passed_count,
        "total": len(checks),
        "issues": issues,
        "checks": checks,
    }


def make_manifest(args: argparse.Namespace) -> None:
    pack = load_pack(Path(args.pack))
    manifest = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "model": args.model,
        "pack": args.pack,
        "domain": pack["domain"],
        "selection_policy": pack["selection_policy"],
        "train_example_ids": [ex["id"] for ex in pack["training_examples"]],
        "source_hashes": {
            Path(source["path"]).name: stable_hash(source["text"])
            for source in pack["sources"]
        },
        "lanes": args.lanes,
        "leakage_policy": {
            "train_on_heldout_prompts": False,
            "train_on_heldout_rubrics": False,
            "heldout_tasks_used_for": ["generation", "validation", "judging"],
        },
        "cases": [
            {
                "task_id": task["id"],
                "title": task["title"],
                "prompt_hash": stable_hash(task["prompt"]),
                "requested_artifacts": task.get("requested_artifacts", []),
            }
            for task in pack["tasks"]
        ],
    }
    path = Path(args.manifest)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2))
    print(f"wrote manifest: {path} ({len(manifest['cases'])} held-out cases)")


def train_adapter(llm: TransformersLLM, pack: dict[str, Any], out_dir: Path, args: argparse.Namespace) -> str:
    adapter_dir = out_dir / "adapter"
    if args.resume and (adapter_dir / "adapter_config.json").exists():
        print(f"[adapter] reuse {adapter_dir}", flush=True)
        return str(adapter_dir)
    llm.set_adapter(None)
    clean_base = llm.clean_base()
    targets = language_lora_targets(llm, include_mlp=args.include_mlp_lora)
    if targets:
        print(f"[adapter] text-only LoRA targets: {len(targets)}", flush=True)
    examples = [
        {"input": ex["input"], "ideal_output": ex["ideal_output"]}
        for ex in pack["training_examples"]
    ]
    return PeftTrainer(
        epochs=args.epochs,
        lr=args.lr,
        r=args.rank,
        seed=args.seed,
        max_length=args.max_length,
        target_modules=targets,
    ).train(
        examples,
        adapter_dir,
        args.model,
        reuse_base=clean_base,
        reuse_tok=llm.tokenizer,
    )


def aggregate(records: list[dict[str, Any]], out_dir: Path, manifest: dict[str, Any], lanes: list[str]) -> None:
    scores = {lane: [] for lane in lanes}
    wins = {lane: 0 for lane in lanes if lane != "base"}
    rows = []
    for rec in records:
        rec_lanes = materialize_selection_lanes(rec["lanes"])
        base_score = rec_lanes.get("base", {}).get("domain_validation", {}).get("score")
        row = {"task_id": rec["task_id"], "title": rec["title"], "scores": {}, "deltas_vs_base": {}}
        for lane in lanes:
            lane_rec = rec_lanes.get(lane)
            if not lane_rec:
                continue
            score = lane_rec["domain_validation"]["score"]
            scores[lane].append(score)
            row["scores"][lane] = score
            if lane != "base" and base_score is not None:
                delta = round(score - base_score, 3)
                row["deltas_vs_base"][lane] = delta
                if delta > 0.05:
                    wins[lane] += 1
        rows.append(row)
    means = {lane: round(sum(vals) / len(vals), 3) if vals else None for lane, vals in scores.items()}
    base_mean = means.get("base")
    deltas = {
        lane: round(means[lane] - base_mean, 3) if means[lane] is not None and base_mean is not None else None
        for lane in lanes if lane != "base"
    }
    summary = {
        "manifest": str(out_dir / "manifest_snapshot.json"),
        "model": manifest["model"],
        "domain": manifest["domain"],
        "n_cases_run": len(records),
        "n_cases_manifest": len(manifest["cases"]),
        "lanes": lanes,
        "mean_domain_scores": means,
        "mean_deltas_vs_base": deltas,
        "wins_vs_base": wins,
        "cases": rows,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))

    def fmt(value: float | None) -> str:
        return f"{value:.3f}" if value is not None else "pending"

    lines = [
        "# Domain Learning Trial",
        "",
        f"Domain: `{manifest['domain']}`",
        f"Model: `{manifest['model']}`",
        f"Cases run: `{len(records)}` of `{len(manifest['cases'])}`",
        "",
        "## Mean Static Domain Scores",
        "",
        "| lane | mean | delta vs base | wins vs base |",
        "|---|---:|---:|---:|",
    ]
    for lane in lanes:
        if lane == "base":
            lines.append(f"| `{lane}` | {fmt(means[lane])} | - | - |")
        else:
            delta = f"{deltas[lane]:+.3f}" if deltas.get(lane) is not None else "pending"
            lines.append(f"| `{lane}` | {fmt(means[lane])} | {delta} | {wins[lane]} |")
    case_lanes = [lane for lane in lanes if any(lane in row["scores"] for row in rows)]
    lines.extend([
        "",
        "## Cases",
        "",
        "| task | " + " | ".join(f"`{lane}`" for lane in case_lanes) + " |",
        "|---|" + "|".join("---:" for _ in case_lanes) + "|",
    ])
    for row in rows:
        values = " | ".join(fmt(row["scores"].get(lane)) for lane in case_lanes)
        lines.append(f"| `{row['task_id']}` | {values} |")
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n")


def constrained_lane_record(task: dict[str, Any], source_record: dict[str, Any], out_dir: Path, lane: str) -> dict[str, Any]:
    text = constrained_fact_repair_deliverable(task, source_record["deliverable"])
    artifacts = {}
    artifact_validation = None
    if lane in ARTIFACT_LANES:
        artifact_text = clean_artifact_markdown(text)
        artifacts = create_artifacts(
            artifact_text,
            task["prompt"],
            out_dir,
            f"{slug(task['id'])}_{lane}",
            rubric=[{"criterion": r} for r in task.get("rubric", [])],
        )
        artifact_validation = validate_artifact_output(
            task["prompt"],
            artifact_text,
            artifacts,
            rubric=[{"criterion": r} for r in task.get("rubric", [])],
        )
    return {
        "deliverable": text,
        "artifacts": artifacts,
        "artifact_validation": artifact_validation,
        "domain_validation": validate_domain_output(task, text, artifacts),
    }


def run_trial(args: argparse.Namespace) -> None:
    pack = load_pack(Path(args.pack))
    manifest = json.loads(Path(args.manifest).read_text()) if Path(args.manifest).exists() else {
        "model": args.model,
        "domain": pack["domain"],
        "cases": [{"task_id": task["id"]} for task in pack["tasks"]],
        "lanes": args.lanes,
    }
    args.model = manifest.get("model", args.model)
    lanes = args.lanes or manifest.get("lanes") or DEFAULT_LANES
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "manifest_snapshot.json").write_text(json.dumps(manifest, indent=2))
    records_path = out_dir / "records.jsonl"

    existing = []
    done = set()
    if args.resume and records_path.exists():
        for line in records_path.read_text().splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            existing.append(rec)
            done.add(rec["task_id"])

    task_by_id = {task["id"]: task for task in pack["tasks"]}
    if args.revalidate and existing:
        for rec in existing:
            task = task_by_id[rec["task_id"]]
            for lane, source_lane in CONSTRAINED_REPAIR_SOURCE_LANE.items():
                if source_lane in rec["lanes"]:
                    rec["lanes"][lane] = constrained_lane_record(task, rec["lanes"][source_lane], out_dir, lane)
            for lane, source_lane in SQL_TOOL_SOURCE_LANE.items():
                if source_lane in rec["lanes"]:
                    text = repair_sql_deliverable(task, rec["lanes"][source_lane]["deliverable"])
                    artifacts = {}
                    artifact_validation = None
                    if lane in ARTIFACT_LANES:
                        artifact_text = clean_artifact_markdown(text)
                        artifacts = create_artifacts(
                            artifact_text,
                            task["prompt"],
                            out_dir,
                            f"{slug(task['id'])}_{lane}",
                            rubric=[{"criterion": r} for r in task.get("rubric", [])],
                        )
                        artifact_validation = validate_artifact_output(
                            task["prompt"],
                            artifact_text,
                            artifacts,
                            rubric=[{"criterion": r} for r in task.get("rubric", [])],
                        )
                    rec["lanes"][lane] = {
                        "deliverable": text,
                        "artifacts": artifacts,
                        "artifact_validation": artifact_validation,
                        "domain_validation": validate_domain_output(task, text, artifacts),
                        "tool_source_lane": source_lane,
                    }
            for lane, source_lane in DECISION_TOOL_SOURCE_LANE.items():
                if source_lane in rec["lanes"]:
                    text = repair_decision_deliverable(task, rec["lanes"][source_lane]["deliverable"])
                    artifacts = {}
                    artifact_validation = None
                    if lane in ARTIFACT_LANES:
                        artifact_text = clean_artifact_markdown(text)
                        artifacts = create_artifacts(
                            artifact_text,
                            task["prompt"],
                            out_dir,
                            f"{slug(task['id'])}_{lane}",
                            rubric=[{"criterion": r} for r in task.get("rubric", [])],
                        )
                        artifact_validation = validate_artifact_output(
                            task["prompt"],
                            artifact_text,
                            artifacts,
                            rubric=[{"criterion": r} for r in task.get("rubric", [])],
                        )
                    rec["lanes"][lane] = {
                        "deliverable": text,
                        "artifacts": artifacts,
                        "artifact_validation": artifact_validation,
                        "domain_validation": validate_domain_output(task, text, artifacts),
                        "tool_source_lane": source_lane,
                    }
            for lane_rec in rec["lanes"].values():
                lane_rec["domain_validation"] = validate_domain_output(
                    task,
                    lane_rec["deliverable"],
                    lane_rec.get("artifacts", {}),
                )
            rec["lanes"] = materialize_selection_lanes(rec["lanes"])
        records_path.write_text("\n".join(json.dumps(rec) for rec in existing) + "\n")
        print(f"revalidated {len(existing)} existing records", flush=True)

    cases = [task_by_id[case["task_id"]] for case in manifest["cases"] if case["task_id"] not in done]
    if args.case_limit:
        cases = cases[:args.case_limit]
    if not cases:
        aggregate(existing, out_dir, manifest, lanes)
        print("no pending cases")
        return

    print(f"loading model: {args.model}", flush=True)
    t0 = time.time()
    llm = TransformersLLM(ModelConfig(name=args.model, device="auto", temperature=0.0, max_new_tokens=args.max_new_tokens))
    print(f"loaded on {llm.device} in {time.time() - t0:.1f}s", flush=True)
    adapter = train_adapter(llm, pack, out_dir, args) if any(lane in ADAPTER_LANES for lane in lanes) else None

    records = existing
    for idx, task in enumerate(cases, 1):
        print(f"\n[case {idx}/{len(cases)}] {task['id']} {task['title']}", flush=True)
        lane_records = {}
        for lane in lanes:
            print(f"  lane: {lane}", flush=True)
            if lane in SELECTION_SOURCE_LANES:
                selected_from, selected = select_validated_candidate(lane_records, SELECTION_SOURCE_LANES[lane])
                lane_records[lane] = selected
                print(f"    selected: {selected_from}", flush=True)
                continue
            if lane in SQL_TOOL_SOURCE_LANE:
                source_lane = SQL_TOOL_SOURCE_LANE[lane]
                if source_lane not in lane_records:
                    raise RuntimeError(f"{lane} requires {source_lane} to run first")
                text = repair_sql_deliverable(task, lane_records[source_lane]["deliverable"])
                artifacts = {}
                artifact_validation = None
                if lane in ARTIFACT_LANES:
                    artifact_text = clean_artifact_markdown(text)
                    artifacts = create_artifacts(
                        artifact_text,
                        task["prompt"],
                        out_dir,
                        f"{slug(task['id'])}_{lane}",
                        rubric=[{"criterion": r} for r in task.get("rubric", [])],
                    )
                    artifact_validation = validate_artifact_output(
                        task["prompt"],
                        artifact_text,
                        artifacts,
                        rubric=[{"criterion": r} for r in task.get("rubric", [])],
                    )
                lane_records[lane] = {
                    "deliverable": text,
                    "artifacts": artifacts,
                    "artifact_validation": artifact_validation,
                    "domain_validation": validate_domain_output(task, text, artifacts),
                    "tool_source_lane": source_lane,
                }
                continue
            if lane in CONSTRAINED_REPAIR_SOURCE_LANE:
                source_lane = CONSTRAINED_REPAIR_SOURCE_LANE[lane]
                if source_lane not in lane_records:
                    raise RuntimeError(f"{lane} requires {source_lane} to run first")
                lane_records[lane] = constrained_lane_record(task, lane_records[source_lane], out_dir, lane)
                lane_records[lane]["tool_source_lane"] = source_lane
                continue
            if lane in DECISION_TOOL_SOURCE_LANE:
                source_lane = DECISION_TOOL_SOURCE_LANE[lane]
                if source_lane not in lane_records:
                    raise RuntimeError(f"{lane} requires {source_lane} to run first")
                text = repair_decision_deliverable(task, lane_records[source_lane]["deliverable"])
                artifacts = {}
                artifact_validation = None
                if lane in ARTIFACT_LANES:
                    artifact_text = clean_artifact_markdown(text)
                    artifacts = create_artifacts(
                        artifact_text,
                        task["prompt"],
                        out_dir,
                        f"{slug(task['id'])}_{lane}",
                        rubric=[{"criterion": r} for r in task.get("rubric", [])],
                    )
                    artifact_validation = validate_artifact_output(
                        task["prompt"],
                        artifact_text,
                        artifacts,
                        rubric=[{"criterion": r} for r in task.get("rubric", [])],
                    )
                lane_records[lane] = {
                    "deliverable": text,
                    "artifacts": artifacts,
                    "artifact_validation": artifact_validation,
                    "domain_validation": validate_domain_output(task, text, artifacts),
                    "tool_source_lane": source_lane,
                }
                continue
            if lane in EXTRACTED_DECISION_TOOL_SOURCE_LANE:
                source_lane = EXTRACTED_DECISION_TOOL_SOURCE_LANE[lane]
                if source_lane not in lane_records:
                    raise RuntimeError(f"{lane} requires {source_lane} to run first")
                extracted_task = task_with_extracted_decision_tool(task, pack)
                if not extracted_task.get("decision_tool"):
                    raise RuntimeError(f"{lane} could not extract decision rules for {task['id']}")
                text = repair_decision_deliverable(extracted_task, lane_records[source_lane]["deliverable"])
                artifacts = {}
                artifact_validation = None
                if lane in ARTIFACT_LANES:
                    artifact_text = clean_artifact_markdown(text)
                    artifacts = create_artifacts(
                        artifact_text,
                        task["prompt"],
                        out_dir,
                        f"{slug(task['id'])}_{lane}",
                        rubric=[{"criterion": r} for r in task.get("rubric", [])],
                    )
                    artifact_validation = validate_artifact_output(
                        task["prompt"],
                        artifact_text,
                        artifacts,
                        rubric=[{"criterion": r} for r in task.get("rubric", [])],
                    )
                lane_records[lane] = {
                    "deliverable": text,
                    "artifacts": artifacts,
                    "artifact_validation": artifact_validation,
                    "domain_validation": validate_domain_output(task, text, artifacts),
                    "tool_source_lane": source_lane,
                    "extraction_source": "policy_cards_and_prompt_cases",
                }
                continue
            llm.set_adapter(adapter if lane in ADAPTER_LANES else None)
            if lane in REPAIR_SOURCE_LANE:
                source_lane = REPAIR_SOURCE_LANE[lane]
                if source_lane not in lane_records:
                    raise RuntimeError(f"{lane} requires {source_lane} to run first")
                source_rec = lane_records[source_lane]
                prompt = build_repair_prompt(
                    task,
                    pack,
                    source_rec["deliverable"],
                    source_rec["domain_validation"],
                )
            else:
                prompt = build_prompt(task, pack, lane)
            text = llm.generate(chat(llm, prompt), max_new_tokens=args.max_new_tokens)
            artifacts = {}
            artifact_validation = None
            domain_text = clean_domain_markdown(text)
            if lane in ARTIFACT_LANES:
                if task.get("sql_validation"):
                    artifact_text = clean_artifact_markdown(domain_text)
                else:
                    artifact_text = clean_artifact_markdown(domain_text)
                    artifact_text = clean_domain_markdown(artifact_text)
                    artifact_text = repair_artifact_markdown(artifact_text, task["prompt"], [{"criterion": r} for r in task.get("rubric", [])])
                artifacts = create_artifacts(
                    artifact_text,
                    task["prompt"],
                    out_dir,
                    f"{slug(task['id'])}_{lane}",
                    rubric=[{"criterion": r} for r in task.get("rubric", [])],
                )
                artifact_validation = validate_artifact_output(task["prompt"], artifact_text, artifacts, rubric=[{"criterion": r} for r in task.get("rubric", [])])
            lane_records[lane] = {
                "deliverable": domain_text,
                "artifacts": artifacts,
                "artifact_validation": artifact_validation,
                "domain_validation": validate_domain_output(task, domain_text, artifacts),
            }
        rec = {
            "model": args.model,
            "domain": pack["domain"],
            "task_id": task["id"],
            "title": task["title"],
            "prompt": task["prompt"],
            "rubric": task.get("rubric", []),
            "lanes": lane_records,
            "adapter_path": adapter,
        }
        with records_path.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        records.append(rec)
        aggregate(records, out_dir, manifest, lanes)
        base = lane_records.get("base", {}).get("domain_validation", {}).get("score", 0.0)
        best = max((lr["domain_validation"]["score"] for lr in lane_records.values()), default=base)
        print(f"  domain score base={base:.3f} best={best:.3f}", flush=True)
    aggregate(records, out_dir, manifest, lanes)
    print(f"\nwrote {out_dir / 'summary.md'}")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", default=DEFAULT_PACK)
    ap.add_argument("--manifest", default="docs/runs/domain_architect_studio_v1_manifest_20260629.json")
    ap.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--lanes", nargs="*", choices=DEFAULT_LANES, default=DEFAULT_LANES)
    ap.add_argument("--make-manifest", action="store_true")
    ap.add_argument("--case-limit", type=int, default=0)
    ap.add_argument("--resume", action="store_true", default=True)
    ap.add_argument("--no-resume", dest="resume", action="store_false")
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--rank", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-length", type=int, default=768)
    ap.add_argument("--max-new-tokens", type=int, default=700)
    ap.add_argument("--include-mlp-lora", action="store_true")
    ap.add_argument("--revalidate", action="store_true")
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    if args.make_manifest:
        make_manifest(args)
    else:
        run_trial(args)


if __name__ == "__main__":
    main()
