import json

from scripts.domain_learning_matrix_breadth_audit import audit_breadth


def _lane(score=1.0, passed=True, categories=None, artifacts=None):
    categories = categories or ["artifact_docx", "section_objective", "include_source", "forbid_bad"]
    return {
        "domain_validation": {
            "score": score,
            "passed": passed,
            "checks": [{"name": name, "passed": passed, "detail": name} for name in categories],
            "issues": [] if passed else [categories[0]],
        },
        "artifact_validation": {"passed": True, "requested_artifacts": artifacts or [], "issues": []},
        "artifacts": {kind: f"out.{kind}" for kind in artifacts or []},
    }


def _tool_lane(passed=True):
    checks = [
        "json_plan_present",
        "tool_name",
        "input_a",
        "input_b",
        "input_c",
        "tool_executed",
        "result_x",
        "result_y",
        "result_ok",
    ]
    return _lane(score=1.0 if passed else 0.2, passed=passed, categories=checks)


def _write_run(tmp_path, domain, *, artifacts=None, source_files=None, categories=None, cases=4, tool=False, selected_passed=True):
    run_dir = tmp_path / domain
    run_dir.mkdir()
    if source_files is not None:
        (run_dir / "manifest_snapshot.json").write_text(json.dumps({
            "pack": f"docs/domain_packs/{domain}",
            "source_hashes": {name: "hash" for name in source_files},
        }))
    rows = []
    for idx in range(cases):
        if tool:
            lanes = {
                "base_tool": _tool_lane(False),
                "source_tool_induced_guard": _tool_lane(selected_passed),
            }
            rubric = []
        else:
            lanes = {
                "base": _lane(0.2, False, categories=categories, artifacts=artifacts),
                "source_grounded": _lane(0.7, True, categories=categories, artifacts=artifacts),
                "tools_only": _lane(0.8, True, categories=categories, artifacts=artifacts),
                "adapter_only": _lane(0.5, True, categories=categories, artifacts=artifacts),
                "adapter_tools": _lane(0.8, True, categories=categories, artifacts=artifacts),
                "full_selected": _lane(1.0, selected_passed, categories=categories, artifacts=artifacts),
            }
            rubric = ["artifact", "structure", "source"]
        rows.append({"task_id": f"{domain}_{idx}", "rubric": rubric, "lanes": lanes})
    (run_dir / "records.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    lane_means = {
        "base": 0.2,
        "source_grounded": 0.7,
        "tools_only": 0.8,
        "adapter_only": 0.5,
        "adapter_tools": 0.8,
        "full_selected": 1.0,
        "production_selected": 1.0,
    }
    if tool:
        lane_means = {
            "base_tool": 0.2,
            "source_tool": 0.7,
            "source_tool_induced_guard": 1.0,
            "adapter_tool": 0.5,
            "adapter_source_tool_induced_guard": 1.0,
            "full_selected": 1.0,
            "production_selected": 1.0,
        }
    return {"domain": domain, "run_dir": str(run_dir), "n_cases": cases, "lane_means": lane_means}


def _matrix(tmp_path, *, selected_passed=True, omit_pdf=False, omit_layer=False, narrow=False):
    normal_categories = ["artifact_docx", "section_objective", "include_source", "forbid_bad"]
    sql_categories = normal_categories + ["sql_executes"]
    decision_categories = normal_categories + ["decision_json_present"]
    spreadsheet_categories = normal_categories + [
        "spreadsheet_artifact_present",
        "spreadsheet_workbook_opens",
        "spreadsheet_required_columns",
        "spreadsheet_required_row_vendor",
    ]
    domains = [
        ("architect_studio_v1", ["docx"] if omit_pdf else ["pdf"], ["studio.md"], normal_categories),
        ("analytics_sql_v1", ["docx", "xlsx"], ["metric.md"], sql_categories),
        ("member_benefits_v4_noisy_manual", ["docx", "xlsx"], ["benefits.md"], decision_categories),
        (
            "field_ops_v5_adversarial_scanned_pdf_sources",
            ["docx"] if omit_pdf else ["pdf"],
            ["ops_handbook.pdf"],
            decision_categories,
        ),
        ("finance_recon_v1", ["docx", "xlsx"], ["reconciliation_rules.md"], spreadsheet_categories),
        ("founder_comms_v2_augmented_style", ["docx"], ["style.md"], normal_categories),
    ]
    if narrow:
        domains = domains[:2]
    runs = [
        _write_run(
            tmp_path,
            domain,
            artifacts=artifacts,
            source_files=source_files,
            categories=categories,
            selected_passed=selected_passed,
        )
        for domain, artifacts, source_files, categories in domains
    ]
    if not narrow:
        for seed in ["2606", "99", "123"]:
            runs.append(_write_run(tmp_path, f"tool_call_lora_probe_v2_seed{seed}", cases=24, tool=True, selected_passed=selected_passed))
    if omit_layer:
        runs[0]["lane_means"].pop("adapter_tools")
    return {"aggregate": {"n_runs": len(runs), "n_cases": sum(run["n_cases"] for run in runs)}, "runs": runs}


def test_matrix_breadth_audit_passes(tmp_path):
    payload = audit_breadth(_matrix(tmp_path))

    assert payload["status"] == "matrix_breadth_verified"
    assert payload["passed"] is True
    assert "architecture_design" in payload["summary"]["families"]
    assert {"docx", "pdf", "xlsx"}.issubset(set(payload["summary"]["artifact_types"]))


def test_matrix_breadth_audit_fails_narrow_domain_families(tmp_path):
    payload = audit_breadth(_matrix(tmp_path, narrow=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["domain_family_breadth"]["passed"] is False


def test_matrix_breadth_audit_fails_missing_artifact_breadth(tmp_path):
    payload = audit_breadth(_matrix(tmp_path, omit_pdf=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["artifact_breadth"]["passed"] is False


def test_matrix_breadth_audit_fails_missing_layer(tmp_path):
    payload = audit_breadth(_matrix(tmp_path, omit_layer=True))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["learning_layer_breadth"]["passed"] is False


def test_matrix_breadth_audit_fails_selected_failure(tmp_path):
    payload = audit_breadth(_matrix(tmp_path, selected_passed=False))

    assert payload["passed"] is False
    checks = {item["name"]: item for item in payload["checks"]}
    assert checks["selected_clean_across_breadth"]["passed"] is False
