"""Artifact tools: PDF, table-image, flowchart (PRD §9 — the GDPval tool-coverage frontier)."""
import pytest

from learning_core.learning.documents import (flowchart_png, markdown_to_pdf,
                                              table_image_png)
from learning_core.learning.tools import ToolExecutor

pytest.importorskip("fpdf")
pytest.importorskip("matplotlib")
pytest.importorskip("pptx")

DECK = """**(Slide 1: Title Slide)**
**Strategic Distribution Plan**
- Protecting client loyalty
- Brand health

**(Slide 2: Current State)**
- Declining close rates
- Fragmented channels

Slide 3: Recommendations
- Establish tiered distribution
- Train the sales team
"""

MD = """# Report
**Section** with a unicode dash — and a bullet:
- first
- second

| Item | Qty | Price |
|------|-----|-------|
| Mixer | 1 | $350 |
| Cables | 6 | $30 |
"""


def _is_pdf(p):
    return open(p, "rb").read(5) == b"%PDF-"


def _is_png(p):
    return open(p, "rb").read(8) == b"\x89PNG\r\n\x1a\n"


def test_markdown_to_pdf(tmp_path):
    out = markdown_to_pdf(MD, tmp_path / "r.pdf")
    assert _is_pdf(out) and (tmp_path / "r.pdf").stat().st_size > 800


def test_table_image_png(tmp_path):
    out = table_image_png(MD, tmp_path / "t.png")
    assert _is_png(out)


def test_flowchart_png(tmp_path):
    out = flowchart_png(["Mic 1", "Mixer (comp/reverb/delay)", "IEM Transmitter", "Bodypack"],
                        tmp_path / "f.png")
    assert _is_png(out)


def test_markdown_to_pptx_makes_real_deck(tmp_path):
    from pptx import Presentation
    from learning_core.learning.documents import markdown_to_pptx
    out = markdown_to_pptx(DECK, tmp_path / "deck.pptx")
    prs = Presentation(out)                      # re-opens → valid .pptx
    assert len(prs.slides) >= 3                  # three slide markers → three slides
    titles = [s.shapes.title.text for s in prs.slides if s.shapes.title]
    assert any("Recommendations" in t for t in titles)


def test_extract_steps_for_diagram():
    from learning_core.learning.documents import extract_steps
    steps = extract_steps("1. Intake scan\n2. Sort by zone\n3. Stage for delivery\n")
    assert steps == ["Intake scan", "Sort by zone", "Stage for delivery"]


def test_artifact_tools_gated(tmp_path):
    ex = ToolExecutor(tmp_path / "sb", approver=lambda n, a: True)
    assert ex.execute("write_pdf", {"path": "d.pdf", "content": MD})["format"] == "pdf"
    assert ex.execute("write_table_image", {"path": "t.png", "content": MD})["format"] == "png"
    assert ex.execute("write_flowchart", {"path": "f.png", "steps": ["A", "B", "C"]})["format"] == "png"
    assert ex.execute("write_pptx", {"path": "d.pptx", "content": DECK})["format"] == "pptx"
    assert ex.execute("write_process_diagram", {"path": "p.png", "content": MD})["format"] == "png"
    for f in ("d.pdf", "t.png", "f.png", "d.pptx", "p.png"):
        assert (tmp_path / "sb" / f).exists()
