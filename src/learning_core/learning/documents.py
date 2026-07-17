"""Document generation (PRD §9 tool): turn the model's markdown into REAL .docx / .xlsx
deliverables. This is the tool the real GDPval eval showed was missing — many tasks require
a Word/Excel file, and content-only text auto-fails the format criteria.

Lazy imports so the core stays light; the heavy libs live in the doc extra."""
from __future__ import annotations

import re
from pathlib import Path

_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_BULLET = re.compile(r"^\s*[-*]\s+(.*)$")
_BOLD = re.compile(r"\*\*(.+?)\*\*")


def _add_runs(paragraph, text: str):
    """Render inline **bold** into a docx paragraph."""
    pos = 0
    for m in _BOLD.finditer(text):
        if m.start() > pos:
            paragraph.add_run(text[pos:m.start()])
        paragraph.add_run(m.group(1)).bold = True
        pos = m.end()
    if pos < len(text):
        paragraph.add_run(text[pos:])


def _split_table_row(line: str) -> list[str]:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return cells


def markdown_to_docx(markdown: str, out_path: str | Path) -> str:
    """Convert markdown (headings, bullets, **bold**, and pipe tables) into a real .docx."""
    from docx import Document  # lazy

    doc = Document()
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        # markdown table: a header row followed by a |---| separator
        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1]):
            header = _split_table_row(line)
            i += 2
            body = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                body.append(_split_table_row(lines[i]))
                i += 1
            table = doc.add_table(rows=1, cols=len(header))
            table.style = "Light Grid Accent 1"
            for j, h in enumerate(header):
                _add_runs(table.rows[0].cells[j].paragraphs[0], h)
            for row in body:
                cells = table.add_row().cells
                for j in range(min(len(cells), len(row))):
                    _add_runs(cells[j].paragraphs[0], row[j])
            continue

        h = _HEADING.match(line)
        b = _BULLET.match(line)
        if h:
            doc.add_heading(re.sub(_BOLD, r"\1", h.group(2)), level=min(len(h.group(1)), 4))
        elif b:
            _add_runs(doc.add_paragraph(style="List Bullet"), b.group(1))
        elif line.strip() == "" or set(line.strip()) <= {"-"}:
            pass
        else:
            _add_runs(doc.add_paragraph(), line)
        i += 1

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    return str(out_path)


def _ascii(text: str) -> str:
    """fpdf core fonts are latin-1; normalize common unicode so PDF export never crashes."""
    repl = {"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-",
            "—": "-", "•": "-", "…": "...", " ": " ", "→": "->"}
    for k, v in repl.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "replace").decode("latin-1")


def markdown_to_pdf(markdown: str, out_path: str | Path, *, page_break_on_slides: bool = False) -> str:
    """Convert markdown (headings, bullets, **bold**, pipe tables) into a real PDF (fpdf2)."""
    from fpdf import FPDF  # lazy

    pdf = FPDF()
    pdf.set_auto_page_break(True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    if page_break_on_slides:
        for idx, (title, bullets) in enumerate(_split_slides(markdown)):
            if idx > 0:
                pdf.add_page()
            pdf.set_font("Helvetica", "B", 14)
            pdf.multi_cell(pdf.epw, 8, _ascii(title), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", size=11)
            for bullet in bullets[:12]:
                pdf.multi_cell(
                    pdf.epw,
                    6,
                    _ascii("  - " + re.sub(_BOLD, r"\1", bullet)),
                    new_x="LMARGIN",
                    new_y="NEXT",
                )
        pdf.output(str(out_path))
        return str(out_path)
    lines = markdown.splitlines()
    i = 0
    seen_slide = False
    while i < len(lines):
        line = lines[i]
        if line.strip().lower() in {"---pagebreak---", "<!-- pagebreak -->", "\\f"}:
            pdf.add_page()
            pdf.set_font("Helvetica", size=11)
            i += 1
            continue
        h = _HEADING.match(line)
        slide_marker = _SLIDE.match(line.strip()) or (
            h and re.match(r"slide\s*\d+\b", _clean_title(h.group(2)), re.I)
        )
        if page_break_on_slides and slide_marker:
            if seen_slide:
                pdf.add_page()
                pdf.set_font("Helvetica", size=11)
            seen_slide = True
        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1]):
            header = [_ascii(re.sub(_BOLD, r"\1", c)) for c in _split_table_row(line)]
            i += 2
            body = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                body.append([_ascii(re.sub(_BOLD, r"\1", c)) for c in _split_table_row(lines[i])])
                i += 1
            pdf.set_font("Helvetica", size=8)
            with pdf.table(first_row_as_headings=True) as table:
                hr = table.row()
                for h in header:
                    hr.cell(h or " ")
                for r in body:
                    rr = table.row()
                    for j in range(len(header)):
                        rr.cell((r[j] if j < len(r) else "") or " ")
            pdf.set_font("Helvetica", size=11)
            continue
        b = _BULLET.match(line)
        if h:
            pdf.set_font("Helvetica", "B", 15 - min(len(h.group(1)), 4))
            pdf.multi_cell(pdf.epw, 8, _ascii(re.sub(_BOLD, r"\1", h.group(2))), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", size=11)
        elif b:
            pdf.multi_cell(pdf.epw, 6, _ascii("  - " + re.sub(_BOLD, r"\1", b.group(1))), new_x="LMARGIN", new_y="NEXT")
        elif line.strip() == "":
            pdf.ln(3)
        else:
            pdf.multi_cell(pdf.epw, 6, _ascii(re.sub(_BOLD, r"\1", line)), new_x="LMARGIN", new_y="NEXT")
        i += 1
    pdf.output(str(out_path))
    return str(out_path)


_SLIDE = re.compile(r"^\W*slide\s*\d+\s*[:\-]?\s*(.*)$", re.I)


def _clean_title(t: str) -> str:
    return re.sub(r"[\*\(\)\[\]#]+", "", re.sub(_BOLD, r"\1", t)).strip() or "Slide"


def _split_slides(markdown: str) -> list[tuple]:
    """Parse markdown into (title, [bullets]) slides. Handles 'Slide N:' markers, markdown
    headings, and '---' separators — the formats models emit for slide decks."""
    slides, title, body = [], None, []

    def flush():
        if title is not None or body:
            slides.append((title or "Slide", [b for b in body if b.strip()]))

    for line in markdown.splitlines():
        sm = _SLIDE.match(line.strip())
        h = _HEADING.match(line)
        b = _BULLET.match(line)
        if sm or (h and h.group(2)):
            flush()
            title = _clean_title(sm.group(1) if sm else h.group(2))
            body = []
        elif line.strip() in ("---", "***"):
            flush(); title, body = None, []
        elif b:
            body.append(re.sub(_BOLD, r"\1", b.group(1)))
        elif line.strip() and "|" not in line:
            body.append(re.sub(_BOLD, r"\1", line.strip()))
    flush()
    return [s for s in slides if s[0] != "Slide" or s[1]] or [("Deck", [markdown[:200]])]


def markdown_to_pptx(markdown: str, out_path: str | Path) -> str:
    """Convert markdown into a real PowerPoint .pptx (title + bullet slides)."""
    from pptx import Presentation  # lazy
    from pptx.util import Pt

    prs = Presentation()
    for title, bullets in _split_slides(markdown):
        slide = prs.slides.add_slide(prs.slide_layouts[1])   # title + content
        slide.shapes.title.text = title[:140]
        tf = slide.placeholders[1].text_frame
        tf.clear()
        for i, b in enumerate(bullets[:12]):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = b[:220]
            p.font.size = Pt(16)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return str(out_path)


def extract_steps(markdown: str, max_steps: int = 8) -> list[str]:
    """Pull top-level numbered/bulleted items as flow steps (for a process diagram)."""
    steps = []
    for line in markdown.splitlines():
        m = re.match(r"^\s*(?:\d+[.)]|[-*])\s+\**(.+)", line)
        if m:
            s = _clean_title(m.group(1))[:40]
            if s and s not in steps:
                steps.append(s)
        if len(steps) >= max_steps:
            break
    return steps


def table_image_png(markdown_or_rows, out_path: str | Path) -> str:
    """Render a table as a PNG image (covers GDPval 'image of a spreadsheet/analysis')."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if isinstance(markdown_or_rows, str):
        lines = [l for l in markdown_or_rows.splitlines() if "|" in l
                 and not re.match(r"^\s*\|?[\s:|-]+\|?\s*$", l)]
        rows = [[re.sub(_BOLD, r"\1", c) for c in _split_table_row(l)] for l in lines]
    else:
        rows = [[str(c) for c in r] for r in markdown_or_rows]
    rows = rows or [[""]]
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    fig, ax = plt.subplots(figsize=(min(2 + ncol * 2.2, 13), 0.6 + 0.4 * len(rows)))
    ax.axis("off")
    tbl = ax.table(cellText=rows[1:] or [[""] * ncol], colLabels=rows[0], loc="center", cellLoc="left")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8)
    tbl.scale(1, 1.4)
    fig.savefig(str(out_path), bbox_inches="tight", dpi=150)
    plt.close(fig)
    return str(out_path)


def flowchart_png(steps: list[str], out_path: str | Path) -> str:
    """Draw a simple top-down flow/signal chart (boxes + arrows) as a PNG."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    n = len(steps)
    fig, ax = plt.subplots(figsize=(4.5, 0.8 + 1.1 * n))
    ax.axis("off")
    ax.set_xlim(0, 4.5)
    ax.set_ylim(0, 1.1 * n + 0.3)
    for idx, step in enumerate(steps):
        y = 1.1 * (n - 1 - idx) + 0.3
        ax.add_patch(FancyBboxPatch((0.5, y), 3.5, 0.7, boxstyle="round,pad=0.04",
                                    fc="#e8eefc", ec="#4663ff", lw=1.4))
        ax.text(2.25, y + 0.35, _ascii(step), ha="center", va="center", fontsize=9, wrap=True)
        if idx > 0:
            ax.annotate("", xy=(2.25, y + 0.72), xytext=(2.25, y + 1.1 - 0.02),
                        arrowprops=dict(arrowstyle="->", color="#4663ff", lw=1.4))
    fig.savefig(str(out_path), bbox_inches="tight", dpi=150)
    plt.close(fig)
    return str(out_path)


def rows_to_xlsx(rows: list[list], out_path: str | Path, sheet: str = "Sheet1") -> str:
    """Write a 2-D list of rows to a real .xlsx (for spreadsheet deliverables)."""
    from openpyxl import Workbook  # lazy

    wb = Workbook()
    ws = wb.active
    ws.title = sheet
    for row in rows:
        ws.append(list(row))
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_path))
    return str(out_path)


def _num(cell: str):
    """Coerce a markdown cell to a real number when it looks numeric ('$1,200', '45%', '3.5') so the
    workbook is computable/editable, else return the trimmed string."""
    s = str(cell).strip()
    m = re.fullmatch(r"[-+]?\$?\s?[\d,]*\.?\d+\s?%?", s)
    if not m or not re.search(r"\d", s):
        return s
    v = float(s.replace("$", "").replace(",", "").replace("%", "").strip())
    return v / 100 if s.endswith("%") else v


def markdown_tables(markdown: str) -> list[dict]:
    """Extract ALL pipe-tables from markdown, each with the nearest preceding heading as a name.
    Returns [{name, rows}], rows = list of cell-lists (separator rows dropped)."""
    tables, cur, heading, last_heading = [], [], None, "Sheet"
    def flush():
        if cur:
            tables.append({"name": heading or last_heading, "rows": [r for r in cur]})
    for line in markdown.splitlines():
        h = re.match(r"^\s*#{1,6}\s+(.*)|^\s*\*\*(.+?)\*\*\s*$", line)
        if h:
            last_heading = (h.group(1) or h.group(2) or "").strip()[:31] or last_heading
        is_sep = "|" in line and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", line)
        if is_sep:
            continue                      # markdown header-underline row → part of the table, ignore
        if "|" in line:
            if not cur:
                heading = last_heading
            cur.append(_split_table_row(line))
        elif cur:
            flush(); cur, heading = [], None
    flush()
    return tables


def markdown_outline_rows(markdown: str) -> list[list[str]]:
    """Fallback rows when spreadsheet output is prose instead of a pipe table."""
    rows = [["Section", "Content"]]
    section = "Overview"
    for raw in markdown.splitlines():
        line = raw.strip()
        if not line:
            continue
        heading = _HEADING.match(line)
        if heading:
            section = heading.group(2).strip() or section
            continue
        bullet = _BULLET.match(line)
        if bullet:
            rows.append([section, bullet.group(1).strip()])
            continue
        cleaned = re.sub(r"^\d+[.)]\s+", "", line)
        if cleaned and not re.match(r"^[-*_]{3,}$", cleaned):
            rows.append([section, cleaned])
    if len(rows) == 1:
        rows.append(["Overview", "(no tabular data extracted)"])
    return rows


def markdown_to_xlsx(markdown: str, out_path: str | Path) -> str:
    """Write EVERY markdown table to its own sheet in a real workbook: bold header row, numeric cells
    typed as actual numbers (editable/computable), and a `=SUM()` TOTAL row for all-numeric columns.
    Closes the "xlsx is a single static sheet" gap (docs/backlog.md #11)."""
    from openpyxl import Workbook
    from openpyxl.styles import Font
    from openpyxl.utils import get_column_letter

    tables = markdown_tables(markdown)
    if not tables:
        return rows_to_xlsx(markdown_outline_rows(markdown), out_path)
    wb = Workbook(); wb.remove(wb.active)
    used = set()
    for i, t in enumerate(tables):
        name = re.sub(r"[\[\]:*?/\\]", "", t["name"] or f"Sheet{i+1}")[:31] or f"Sheet{i+1}"
        while name.lower() in used:
            name = f"{name[:28]}_{i}"
        used.add(name.lower())
        ws = wb.create_sheet(name)
        rows = t["rows"]
        for r, row in enumerate(rows):
            typed = row if r == 0 else [_num(c) for c in row]   # row 0 = header (keep as text)
            ws.append(typed)
            if r == 0:
                for c in range(1, len(row) + 1):
                    ws.cell(row=1, column=c).font = Font(bold=True)
        # TOTAL row with real SUM formulas for columns whose data cells are all numeric
        ncols = max((len(r) for r in rows), default=0)
        data_rows = rows[1:]
        if len(data_rows) >= 2:
            total = ["TOTAL"]
            for c in range(2, ncols + 1):
                col_vals = [_num(r[c - 1]) for r in data_rows if c - 1 < len(r)]
                if col_vals and all(isinstance(v, float) for v in col_vals):
                    col = get_column_letter(c)
                    total.append(f"=SUM({col}2:{col}{len(data_rows) + 1})")
                else:
                    total.append("")
            ws.append(total)
            ws.cell(row=len(rows) + 1, column=1).font = Font(bold=True)
    out_path = Path(out_path); out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_path))
    return str(out_path)


def markdown_table_to_xlsx(markdown: str, out_path: str | Path) -> str:
    """Back-compat: now delegates to the multi-sheet workbook writer (markdown_to_xlsx)."""
    return markdown_to_xlsx(markdown, out_path)
