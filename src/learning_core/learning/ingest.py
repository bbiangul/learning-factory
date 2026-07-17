"""Ingest pipeline (PRD §13 P1): document → structure-aware chunks → embedded + stored,
with content-hash dedup and re-ingest versioning/supersede (PRD §5.3).

Document parsing for PDF/DOCX is behind optional deps; plain text/markdown works with no
heavy stack so the pipeline is fully testable."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Optional

HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*)$")


def _hash(text: str) -> str:
    return hashlib.sha256(text.strip().encode()).hexdigest()


def chunk_text(text: str, *, target_chars: int = 800, overlap: int = 150) -> list[dict]:
    """Structure-aware chunking: track the current markdown heading as section_title, then
    pack paragraphs up to target_chars with a small overlap so context isn't cut mid-idea."""
    section = ""
    paras: list[tuple[str, str]] = []  # (section_title, paragraph)
    buf: list[str] = []

    def flush_para():
        if buf:
            paras.append((section, " ".join(buf).strip()))
            buf.clear()

    for line in text.splitlines():
        m = HEADING_RE.match(line)
        if m:
            flush_para()
            section = m.group(2).strip()
            continue
        if line.strip() == "":
            flush_para()
        else:
            buf.append(line.strip())
    flush_para()

    chunks: list[dict] = []
    cur_sec: Optional[str] = None
    cur: list[str] = []
    cur_len = 0

    def emit():
        if cur:
            chunks.append({"section_title": cur_sec or "", "text": " ".join(cur).strip()})

    for sec, para in paras:
        if cur and (sec != cur_sec or cur_len + len(para) > target_chars):
            emit()
            # carry overlap from the tail of the previous chunk
            tail = (" ".join(cur))[-overlap:] if overlap else ""
            cur = [tail] if tail else []
            cur_len = len(tail)
        cur_sec = sec
        cur.append(para)
        cur_len += len(para)
    emit()
    return [c for c in chunks if c["text"]]


def load_document(path: str | Path) -> str:
    """Return plain text for a document. PDF/DOCX use optional deps (lazy import)."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in (".txt", ".md", ".markdown", ""):
        return path.read_text(errors="ignore")
    if suffix == ".pdf":
        import pdfplumber  # lazy (optional [ml]/parsing extra)
        with pdfplumber.open(str(path)) as pdf:
            return "\n\n".join((p.extract_text() or "") for p in pdf.pages)
    if suffix == ".docx":
        import docx  # lazy
        return "\n\n".join(p.text for p in docx.Document(str(path)).paragraphs)
    raise ValueError(f"unsupported document type: {suffix}")


def distill_examples(text: str) -> list[dict]:
    """DISTILL (PRD §6.5 step 4): turn studied material into adapter training examples, so
    the model can *internalize* it (not just retrieve it). Stub heuristic: one example per
    chunk, keyed on its section/topic; the real Knowledge Compiler uses the LLM behind this."""
    examples = []
    for ch in chunk_text(text):
        topic = ch["section_title"] or " ".join(ch["text"].split()[:5])
        examples.append({"input": f"Explain {topic}.", "ideal_output": ch["text"]})
    return examples


def ingest_text(db, embedder, *, domain_pack_id: int, text: str,
                source_file: Optional[str] = None, distill: bool = False) -> dict:
    """Chunk → embed → store. Dedup identical chunks by content hash; on re-ingest of the
    same source, supersede the old chunks (PRD §5.3)."""
    # versioning: supersede prior chunks from the same source before re-adding
    if source_file:
        db.conn.execute(
            "UPDATE document_chunk SET superseded=1 WHERE domain_pack_id=? AND source_file=?",
            (domain_pack_id, source_file))
        db.conn.commit()

    chunks = chunk_text(text)
    added = skipped = 0
    for ch in chunks:
        h = _hash(ch["text"])
        dup = db.conn.execute(
            "SELECT id FROM document_chunk WHERE content_hash=? AND superseded=0 LIMIT 1",
            (h,)).fetchone()
        if dup:
            skipped += 1
            continue
        emb = embedder.embed([ch["text"]], kind="document")[0]
        db.add_chunk(text=ch["text"], embedding=emb, domain_pack_id=domain_pack_id,
                     source_file=source_file, section_title=ch["section_title"], content_hash=h)
        added += 1

    distilled = 0
    if distill:   # also produce training examples so the material can be INTERNALIZED
        for ex in distill_examples(text):
            db.conn.execute(
                "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, "
                "approved_by) VALUES (?,?,?, 'self-directed')",
                (domain_pack_id, ex["input"], ex["ideal_output"]))
            distilled += 1
        db.conn.commit()
    return {"chunks_added": added, "duplicates_skipped": skipped, "total": len(chunks),
            "examples_distilled": distilled}
