"""Document generation: markdown → real .docx / .xlsx (PRD §9 — recovers GDPval format points)."""
import pytest

from learning_core.learning.documents import (markdown_table_to_xlsx, markdown_to_docx,
                                              rows_to_xlsx)
from learning_core.learning.tools import ToolExecutor

pytest.importorskip("docx")
pytest.importorskip("openpyxl")

MD = """# Policy Title

**1. Purpose**

This is the purpose.

- first point
- second **bold** point

| Name | Value |
|------|-------|
| alpha | 1 |
| beta | 2 |
"""


def test_markdown_to_docx_produces_valid_file(tmp_path):
    from docx import Document
    out = markdown_to_docx(MD, tmp_path / "out.docx")
    assert out.endswith(".docx")
    doc = Document(out)                       # re-opens → valid .docx
    text = "\n".join(p.text for p in doc.paragraphs)
    assert "purpose" in text.lower()
    assert any("first point" in p.text for p in doc.paragraphs)
    assert len(doc.tables) == 1               # the markdown table became a real table
    assert doc.tables[0].rows[1].cells[0].text == "alpha"


def test_markdown_table_to_xlsx(tmp_path):
    from openpyxl import load_workbook
    out = markdown_table_to_xlsx(MD, tmp_path / "out.xlsx")
    wb = load_workbook(out)
    ws = wb.active
    assert ws.cell(1, 1).value == "Name"
    assert ws.cell(2, 1).value == "alpha"


def test_rows_to_xlsx(tmp_path):
    from openpyxl import load_workbook
    out = rows_to_xlsx([["a", "b"], [1, 2]], tmp_path / "r.xlsx")
    assert load_workbook(out).active.cell(2, 2).value == 2


def test_markdown_to_xlsx_workbook(tmp_path):
    """Real workbook: multiple tables → multiple sheets, numeric cells typed, =SUM total row
    (backlog #11 — 'produces xlsx' ≠ 'single static sheet')."""
    from openpyxl import load_workbook
    from learning_core.learning.documents import markdown_to_xlsx
    md = ("## Budget\n| Item | Cost |\n|---|---|\n| Widget | $1,200 |\n| Gadget | $800 |\n\n"
          "## Notes\n| Metric | Value |\n|---|---|\n| Margin | 45% |\n")
    wb = load_workbook(markdown_to_xlsx(md, tmp_path / "wb.xlsx"))
    assert wb.sheetnames == ["Budget", "Notes"]                 # multiple tables → multiple sheets
    b = wb["Budget"]
    assert b["B2"].value == 1200 and isinstance(b["B2"].value, (int, float))  # numeric, not "$1,200"
    assert b["B4"].value == "=SUM(B2:B3)"                       # real total formula
    assert wb["Notes"]["B2"].value == 0.45                      # 45% → fraction


def test_docx_tool_is_gated_and_writes_real_file(tmp_path):
    ex = ToolExecutor(tmp_path / "sb", approver=lambda n, a: True)
    res = ex.execute("write_docx", {"path": "deliverable.docx", "content": MD})
    assert res["format"] == "docx"
    assert (tmp_path / "sb" / "deliverable.docx").exists()


def test_winrate_judge_dual_order_debiases_position():
    from learning_core.learning.gdpval import winrate_judge
    MODEL, REF = "MODELWIN_content", "refcontent"

    # a CONSISTENT, content-aware judge: always prefers whichever slot holds the model text →
    # survives the position swap → "model"
    def consistent_model(p):
        a_sec = p[p.index("DELIVERABLE A:"):p.index("DELIVERABLE B:")]
        return "A" if "MODELWIN" in a_sec else "B"
    assert winrate_judge(MODEL, REF, "task", consistent_model) == "model"

    # a POSITION-BIASED judge that always says "A" regardless of content: the verdict flips when
    # positions swap → must be demoted to "tie" (this is the bug the dual-order fix closes)
    assert winrate_judge(MODEL, REF, "task", lambda p: "A") == "tie"
    assert winrate_judge(MODEL, REF, "task", lambda p: "B") == "tie"
    # genuine indecision → tie
    assert winrate_judge(MODEL, REF, "task", lambda p: "unclear") == "tie"


def test_pairwise_judge_is_rubric_grounded():
    from learning_core.learning.gdpval import winrate_judge_detailed
    rubric = [{"criterion": "Lists specific wells with depths 160-200", "score": 5},
              {"criterion": "Uses Illinois EPA source-water data", "score": 3}]
    seen = {}

    # a judge that picks whichever deliverable's section mentions the rubric requirement "wells"
    def rubric_reader(p):
        seen["prompt"] = p
        a_sec = p[p.index("DELIVERABLE A:"):p.index("DELIVERABLE B:")]
        return "A" if "wells" in a_sec.lower() else "B"

    # rubric must be injected into the judge prompt (task-grounding, backlog #2)
    winrate_judge_detailed("our plan lists wells at depth 180", "generic hydrogen prose",
                           "well task", rubric_reader, rubric=rubric)
    assert "Lists specific wells" in seen["prompt"] and "task requirements" in seen["prompt"]
