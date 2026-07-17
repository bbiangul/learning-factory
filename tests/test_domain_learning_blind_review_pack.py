import random

from scripts.domain_learning_blind_review_pack import clean_pdf_extracted_text, make_blind_item


def _lane(score, text):
    return {
        "deliverable": text,
        "domain_validation": {"score": score, "passed": True, "issues": [], "checks": []},
    }


def test_blind_review_item_hides_factory_label_but_key_preserves_it():
    rec = {
        "domain": "demo",
        "task_id": "case1",
        "title": "Case 1",
        "prompt": "Do the thing.",
        "rubric": ["Useful"],
        "lanes": {
            "base": _lane(0.2, "base response"),
            "full_constrained_repaired": _lane(1.0, "factory response"),
            "production_selected": {
                **_lane(1.0, "factory response"),
                "selected_from": "full_constrained_repaired",
            },
        },
    }

    item, key = make_blind_item(rec, random.Random(7))

    assert item["response_a"] in {"base response", "factory response"}
    assert item["response_b"] in {"base response", "factory response"}
    assert "factory_lane" not in item
    assert key["factory_lane"] == "production_selected"
    assert key["factory_leaf_lane"] == "full_constrained_repaired"
    assert set(key["labels"].values()) == {"base", "factory"}


def test_blind_review_item_can_copy_neutral_artifacts(tmp_path):
    source_artifact = tmp_path / "source.docx"
    source_artifact.write_text("artifact content")
    rec = {
        "domain": "demo",
        "task_id": "case1",
        "title": "Case 1",
        "prompt": "Do the thing.",
        "rubric": ["Useful"],
        "lanes": {
            "base": _lane(0.2, "base response"),
            "full_constrained_repaired": {
                **_lane(1.0, "factory response"),
                "artifacts": {"docx": str(source_artifact)},
            },
            "production_selected": {
                **_lane(1.0, "factory response"),
                "selected_from": "full_constrained_repaired",
                "artifacts": {"docx": str(source_artifact)},
            },
        },
    }

    item, key = make_blind_item(rec, random.Random(7), artifact_out_dir=tmp_path, item_number=1)

    copied = item.get("artifacts_a") or item.get("artifacts_b")
    assert copied
    artifact_ref = copied[0]
    assert artifact_ref["file"].startswith("review_artifacts/item_001/response_")
    assert "production_selected" not in artifact_ref["file"]
    assert "full_constrained" not in artifact_ref["file"]
    assert (tmp_path / artifact_ref["file"]).read_text() == "artifact content"
    assert key["factory_lane"] == "production_selected"


def test_blind_review_item_includes_xlsx_preview_rows(tmp_path):
    import openpyxl

    source_artifact = tmp_path / "source.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["vendor", "status"])
    ws.append(["Aster", "clear"])
    wb.save(source_artifact)
    rec = {
        "domain": "demo",
        "task_id": "case1",
        "title": "Case 1",
        "prompt": "Do the thing.",
        "rubric": ["Useful"],
        "lanes": {
            "base": _lane(0.2, "base response"),
            "full_constrained_repaired": {
                **_lane(1.0, "factory response"),
                "artifacts": {"xlsx": str(source_artifact)},
            },
            "production_selected": {
                **_lane(1.0, "factory response"),
                "selected_from": "full_constrained_repaired",
                "artifacts": {"xlsx": str(source_artifact)},
            },
        },
    }

    item, _ = make_blind_item(rec, random.Random(7), artifact_out_dir=tmp_path, item_number=1)

    copied = item.get("artifacts_a") or item.get("artifacts_b")
    preview = copied[0]["preview"]
    assert preview["readable"] is True
    assert preview["type"] == "xlsx"
    assert preview["rows"][0] == ["vendor", "status"]
    assert preview["rows"][1] == ["Aster", "clear"]


def test_pdf_extracted_text_strips_object_syntax():
    noisy = """%PDF-1.7
1 0 obj
<< /Type /XObject /Subtype /Image >>
stream
... (Image data omitted for brevity) ...
endstream
8 0 struct
<< /Type /Struct /Entries [ 9 ( array [ "Client Objective" ] ) ] >>
Client Objective
This is the readable memo text.
Site and Constraint Read
Use the source-backed parcel constraint [Constraint Card].
"""

    cleaned = clean_pdf_extracted_text(noisy)

    assert cleaned.startswith("Client Objective")
    assert "%PDF" not in cleaned
    assert "endobj" not in cleaned
    assert "array" not in cleaned
    assert "This is the readable memo text." in cleaned
