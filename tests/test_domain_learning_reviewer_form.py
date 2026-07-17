import json

from scripts.domain_learning_reviewer_form import audit_reviewer_form, build_reviewer_form


def _write_jsonl(path, rows):
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n")


def _public_bundle(path):
    path.mkdir()
    rows = []
    for idx in range(3):
        rows.append({
            "item_id": f"domain::case_{idx}",
            "domain": "domain",
            "task_id": f"case_{idx}",
            "title": f"Case {idx}",
            "prompt": "Do the work.",
            "rubric": ["Useful"],
            "review_questions": ["Which is better?"],
            "response_a": "Response A",
            "response_b": "Response B",
        })
    _write_jsonl(path / "review_items.jsonl", rows)
    return path


def test_reviewer_form_builds_key_free_form(tmp_path):
    payload = build_reviewer_form(_public_bundle(tmp_path / "public"), tmp_path / "form")

    assert payload["status"] == "external_reviewer_form_ready"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["summary"]["item_count"] == 3
    html = (tmp_path / "form" / "review_form.html").read_text()
    assert "review_results_" in html
    assert "reviewer_manifest_" in html
    assert 'minlength="30"' in html
    assert "notes.length < 30" in html
    assert "answer_key.json" not in html
    assert "factory_lane" not in html


def test_reviewer_form_audit_detects_key_leak(tmp_path):
    out = tmp_path / "form"
    build_reviewer_form(_public_bundle(tmp_path / "public"), out)
    html_path = out / "review_form.html"
    html_path.write_text(html_path.read_text() + "\nanswer_key.json factory_score")

    payload = audit_reviewer_form(out)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["form_is_key_free"]["passed"] is False
    assert "answer_key.json" in checks["form_is_key_free"]["evidence"]["leaked_markers"]


def test_reviewer_form_audit_detects_item_coverage_mismatch(tmp_path):
    out = tmp_path / "form"
    build_reviewer_form(_public_bundle(tmp_path / "public"), out)
    manifest_path = out / "REVIEW_FORM_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["item_ids"].append("domain::missing")
    manifest_path.write_text(json.dumps(manifest))

    payload = audit_reviewer_form(out)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["form_item_coverage_matches_manifest"]["passed"] is False


def test_reviewer_form_audit_detects_missing_note_validation(tmp_path):
    out = tmp_path / "form"
    build_reviewer_form(_public_bundle(tmp_path / "public"), out)
    html_path = out / "review_form.html"
    html_path.write_text(
        html_path.read_text()
        .replace(' minlength="30" required placeholder="Briefly explain why this choice better satisfies the rubric."', "")
        .replace(" || notes.length < 30", "")
        .replace(" and a 30+ character rationale", "")
    )

    payload = audit_reviewer_form(out)

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["form_requires_substantive_review_notes"]["passed"] is False
