"""Create blinded A/B review packets for domain-learning outputs."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import shutil
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

try:
    from scripts.domain_learning_proof_matrix import USER_LANE_ORDER, pick_lane, trace_selected_source
except ModuleNotFoundError:  # pragma: no cover - script execution path
    from domain_learning_proof_matrix import USER_LANE_ORDER, pick_lane, trace_selected_source


OPEN_QUALITY_QUESTIONS = [
    "Which response is more useful to the intended nontechnical user?",
    "Which response better follows the domain style and workflow?",
    "Which response is more factually grounded in the prompt/source constraints?",
    "Which response would you be more willing to send or iterate from?",
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clip(text: str, limit: int) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    return text[: limit - 40].rstrip() + "\n\n[... clipped for blind review packet ...]"


def extract_docx_text(path: Path) -> str:
    with zipfile.ZipFile(path) as zf:
        xml = zf.read("word/document.xml")
    root = ET.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs = []
    for para in root.findall(".//w:p", ns):
        texts = [node.text or "" for node in para.findall(".//w:t", ns)]
        if texts:
            paragraphs.append("".join(texts))
    return "\n".join(paragraphs).strip()


def extract_pdf_text(path: Path) -> str:
    try:
        import pdfplumber
    except ImportError:
        return ""
    with pdfplumber.open(path) as pdf:
        raw = "\n\n".join((page.extract_text() or "").strip() for page in pdf.pages).strip()
    return clean_pdf_extracted_text(raw)


def extract_xlsx_preview(path: Path, *, max_rows: int = 8, max_cols: int = 8) -> dict[str, Any]:
    try:
        import openpyxl
    except ImportError as exc:  # pragma: no cover - dependency is present in test/runtime env
        raise RuntimeError("openpyxl is required for XLSX previews") from exc
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    rows = []
    for row in ws.iter_rows(max_row=max_rows, max_col=max_cols, values_only=True):
        values = [value for value in row]
        while values and values[-1] is None:
            values.pop()
        if any(value is not None for value in values):
            rows.append(values)
    return {
        "type": "xlsx",
        "readable": True,
        "sheet": ws.title,
        "rows": rows,
        "preview_rows": len(rows),
    }


def artifact_preview(path: Path, kind: str, *, max_chars: int = 1200) -> dict[str, Any]:
    try:
        suffix = path.suffix.lower()
        if kind == "xlsx" or suffix == ".xlsx":
            return extract_xlsx_preview(path)
        if kind == "pdf" or suffix == ".pdf":
            text = clip(extract_pdf_text(path), max_chars)
            return {"type": "pdf", "readable": bool(text), "text": text, "chars": len(text)}
        if kind == "docx" or suffix == ".docx":
            text = clip(extract_docx_text(path), max_chars)
            return {"type": "docx", "readable": bool(text), "text": text, "chars": len(text)}
        raw = path.read_text(errors="ignore")
        text = clip(raw, max_chars)
        return {"type": suffix.lstrip(".") or kind, "readable": bool(text), "text": text, "chars": len(text)}
    except Exception as exc:  # pragma: no cover - exercised through caller-visible preview_error
        return {"type": path.suffix.lstrip(".") or kind, "readable": False, "error": str(exc)}


PDF_CONTENT_STARTERS = {
    "Client Objective",
    "Site and Constraint Read",
    "Concept Narrative",
    "Program Fit",
    "Feasibility Memo: Riverside Micro-Clinic",
    "Project Brief",
}


def clean_pdf_extracted_text(text: str) -> str:
    """Remove PDF object syntax when a generated artifact leaks it into extracted text."""
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        if line.strip() in PDF_CONTENT_STARTERS:
            lines = lines[idx:]
            break

    cleaned: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if cleaned and cleaned[-1] != "":
                cleaned.append("")
            continue
        if is_pdf_syntax_line(stripped):
            continue
        cleaned.append(stripped)
    return "\n".join(cleaned).strip()


def is_pdf_syntax_line(line: str) -> bool:
    syntax_markers = (
        "%PDF",
        "%ht",
        "<<",
        ">>",
        "/Type",
        "/Subtype",
        "/Width",
        "/Height",
        "/ColorSpace",
        "/Font",
        "/Name",
        "/BaseFont",
        "/S /",
        "endobj",
        "stream",
        "endstream",
        "linearimage",
        "struct",
        "array catgen",
        "catgen",
        "Image data omitted",
    )
    if any(marker in line for marker in syntax_markers):
        return True
    return bool(re.match(r"^\d+\s+\d+\s+", line))


def reviewable_text(lane_rec: dict[str, Any]) -> str:
    text = lane_rec.get("deliverable", "") or ""
    looks_binary = text.startswith("%PDF") or text.startswith("PK")
    if not looks_binary:
        return text
    artifacts = lane_rec.get("artifacts", {}) or {}
    for kind, path_text in artifacts.items():
        path = Path(path_text)
        if not path.exists():
            continue
        extracted = ""
        if kind == "pdf" or path.suffix.lower() == ".pdf":
            extracted = extract_pdf_text(path)
        elif kind == "docx" or path.suffix.lower() == ".docx":
            extracted = extract_docx_text(path)
        if extracted:
            return extracted
    return re.sub(r"[^\x09\x0a\x0d\x20-\x7e]+", " ", text)


def copy_response_artifacts(
    lane_rec: dict[str, Any],
    out_dir: Path,
    *,
    item_number: int,
    response_label: str,
) -> list[dict[str, Any]]:
    copied = []
    artifacts = lane_rec.get("artifacts", {}) or {}
    for kind, path_text in sorted(artifacts.items()):
        src = Path(path_text)
        if not src.exists() or not src.is_file():
            continue
        suffix = src.suffix.lower() or f".{kind}"
        rel_path = Path("review_artifacts") / f"item_{item_number:03d}" / f"response_{response_label}" / f"{kind}{suffix}"
        dest = out_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        copied.append({
            "kind": kind,
            "file": str(rel_path),
            "sha256": sha256(dest),
            "preview": artifact_preview(dest, kind),
        })
    return copied


def make_blind_item(
    rec: dict[str, Any],
    rng: random.Random,
    *,
    max_chars: int = 6000,
    artifact_out_dir: Path | None = None,
    item_number: int | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    lanes = rec["lanes"]
    user_lane, user_rec = pick_lane(lanes, USER_LANE_ORDER)
    leaf = trace_selected_source(lanes, user_lane, user_rec)
    pair = [
        ("base", lanes["base"]),
        ("factory", user_rec),
    ]
    rng.shuffle(pair)
    labels = {
        "A": pair[0][0],
        "B": pair[1][0],
    }
    item = {
        "item_id": f"{rec['domain']}::{rec['task_id']}",
        "domain": rec["domain"],
        "task_id": rec["task_id"],
        "title": rec.get("title", rec["task_id"]),
        "prompt": rec.get("prompt", ""),
        "rubric": rec.get("rubric", []),
        "review_questions": OPEN_QUALITY_QUESTIONS,
        "response_a": clip(reviewable_text(pair[0][1]), max_chars),
        "response_b": clip(reviewable_text(pair[1][1]), max_chars),
    }
    if artifact_out_dir is not None and item_number is not None:
        artifacts_a = copy_response_artifacts(pair[0][1], artifact_out_dir, item_number=item_number, response_label="A")
        artifacts_b = copy_response_artifacts(pair[1][1], artifact_out_dir, item_number=item_number, response_label="B")
        if artifacts_a:
            item["artifacts_a"] = artifacts_a
        if artifacts_b:
            item["artifacts_b"] = artifacts_b
    key = {
        "item_id": item["item_id"],
        "labels": labels,
        "factory_lane": user_lane,
        "factory_leaf_lane": leaf,
        "base_score": lanes["base"]["domain_validation"]["score"],
        "factory_score": user_rec["domain_validation"]["score"],
    }
    return item, key


def write_markdown(items: list[dict[str, Any]], path: Path) -> None:
    lines = [
        "# Blind Domain Review Packet",
        "",
        "Choose A, B, tie, or neither for each item. Do not use the answer key until reviews are complete.",
        "",
    ]
    for item in items:
        lines.extend([
            f"## {item['item_id']}",
            "",
            f"Title: {item['title']}",
            "",
            "### Prompt",
            "",
            item["prompt"],
            "",
            "### Review Questions",
            "",
        ])
        for question in item["review_questions"]:
            lines.append(f"- {question}")
        lines.extend([
            "",
            "### Response A",
            "",
            item["response_a"],
            "",
            "Artifacts A:",
        ])
        if item.get("artifacts_a"):
            for artifact in item["artifacts_a"]:
                lines.append(f"- `{artifact['kind']}`: `{artifact['file']}`")
                lines.extend(format_artifact_preview(artifact))
        else:
            lines.append("- None included")
        lines.extend([
            "",
            "### Response B",
            "",
            item["response_b"],
            "",
            "Artifacts B:",
        ])
        if item.get("artifacts_b"):
            for artifact in item["artifacts_b"]:
                lines.append(f"- `{artifact['kind']}`: `{artifact['file']}`")
                lines.extend(format_artifact_preview(artifact))
        else:
            lines.append("- None included")
        lines.extend([
            "",
            "### Reviewer Decision",
            "",
            "- Choice: ",
            "- Confidence 1-5: ",
            "- Notes: required 30+ character rationale tied to the visible prompt, rubric, or artifact.",
            "",
        ])
    path.write_text("\n".join(lines) + "\n")


def format_artifact_preview(artifact: dict[str, Any]) -> list[str]:
    preview = artifact.get("preview") or {}
    if not preview:
        return []
    if not preview.get("readable"):
        return [f"  - Preview unavailable: {preview.get('error', 'not readable')}"]
    if preview.get("type") == "xlsx":
        lines = [f"  - Preview sheet: `{preview.get('sheet')}`"]
        for row in preview.get("rows", [])[:6]:
            lines.append(f"  - Row: `{json.dumps(row, ensure_ascii=False)}`")
        return lines
    text = str(preview.get("text") or "").strip()
    if not text:
        return []
    compact = re.sub(r"\s+", " ", text)
    return [f"  - Preview: {clip(compact, 700)}"]


def write_results_template(items: list[dict[str, Any]], path: Path) -> None:
    rows = []
    for item in items:
        rows.append({
            "reviewer_id": "",
            "item_id": item["item_id"],
            "choice": "",
            "confidence": None,
            "notes": "",
        })
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")


def build_packet(
    run_dirs: list[Path],
    out_dir: Path,
    *,
    seed: int,
    max_chars: int,
    include_artifacts: bool = False,
) -> dict[str, Any]:
    rng = random.Random(seed)
    items: list[dict[str, Any]] = []
    keys: list[dict[str, Any]] = []
    out_dir.mkdir(parents=True, exist_ok=True)
    if include_artifacts and (out_dir / "review_artifacts").exists():
        shutil.rmtree(out_dir / "review_artifacts")
    for run_dir in run_dirs:
        for rec in load_jsonl(run_dir / "records.jsonl"):
            item, key = make_blind_item(
                rec,
                rng,
                max_chars=max_chars,
                artifact_out_dir=out_dir if include_artifacts else None,
                item_number=len(items) + 1 if include_artifacts else None,
            )
            items.append(item)
            keys.append(key)

    artifact_manifest = [
        {
            "item_id": item["item_id"],
            "response_a": item.get("artifacts_a", []),
            "response_b": item.get("artifacts_b", []),
        }
        for item in items
        if item.get("artifacts_a") or item.get("artifacts_b")
    ]
    (out_dir / "review_items.jsonl").write_text("\n".join(json.dumps(item) for item in items) + "\n")
    (out_dir / "answer_key.json").write_text(json.dumps({"seed": seed, "items": keys}, indent=2) + "\n")
    if artifact_manifest:
        (out_dir / "artifact_manifest.json").write_text(json.dumps({"items": artifact_manifest}, indent=2) + "\n")
    write_markdown(items, out_dir / "review_packet.md")
    write_results_template(items, out_dir / "review_results_template.jsonl")
    summary = {
        "out_dir": str(out_dir),
        "n_items": len(items),
        "review_items": str(out_dir / "review_items.jsonl"),
        "answer_key": str(out_dir / "answer_key.json"),
        "markdown": str(out_dir / "review_packet.md"),
        "review_results_template": str(out_dir / "review_results_template.jsonl"),
        "artifact_items": len(artifact_manifest),
    }
    if artifact_manifest:
        summary["artifact_manifest"] = str(out_dir / "artifact_manifest.json")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dirs", nargs="+")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--seed", type=int, default=2606)
    ap.add_argument("--max-chars", type=int, default=6000)
    ap.add_argument("--include-artifacts", action="store_true")
    args = ap.parse_args()
    summary = build_packet(
        [Path(run_dir) for run_dir in args.run_dirs],
        Path(args.out_dir),
        seed=args.seed,
        max_chars=args.max_chars,
        include_artifacts=args.include_artifacts,
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
