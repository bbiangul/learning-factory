import json

import scripts.domain_learning_external_return_pipeline as pipeline_mod


def _write(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload))
    return path


def _fake_inbox(*, evidence_supplied=False, goal_complete=False):
    def _run_inbox(**kwargs):
        out_dir = kwargs["out_dir"]
        intake_dir = out_dir / "intake_run"
        dossier = _write(intake_dir / "external_proof_dossier.json", {
            "status": "external_proof_admitted" if goal_complete else "core_proof_ready_external_admission_open",
            "passed": True,
            "goal_complete": goal_complete,
            "external_complete": goal_complete,
            "evidence_summary": {"external_open_requirements": [] if goal_complete else ["blind_human_or_expert_review"]},
        })
        intake = _write(intake_dir / "external_evidence_intake.json", {
            "status": "external_evidence_admitted_goal_complete" if goal_complete else "waiting_for_external_evidence",
            "passed": True,
            "goal_complete": goal_complete,
            "external_evidence_supplied": evidence_supplied,
            "artifacts": {"external_proof_dossier": str(dossier)},
        })
        receipt = _write(out_dir / "external_evidence_receipt.json", {
            "status": "returned_evidence_receipt_clean",
            "ready_for_intake": True,
            "goal_evidence_complete_candidate": goal_complete,
        })
        (out_dir / "external_evidence_receipt.md").write_text("# Receipt\n")
        return {
            "status": "external_evidence_inbox_admitted_goal_complete" if goal_complete else "external_evidence_inbox_waiting",
            "passed": True,
            "goal_complete": goal_complete,
            "discovery": {"evidence_supplied": evidence_supplied},
            "artifacts": {"intake": str(intake), "receipt": str(receipt)},
        }
    return _run_inbox


def _completion_payload(*, goal_complete, dossier_path):
    return {
        "status": "learning_factory_goal_complete" if goal_complete else "core_synthetic_objective_verified_external_open",
        "passed": True,
        "goal_complete": goal_complete,
        "core_synthetic_objective_complete": True,
        "external_admission_complete": goal_complete,
        "objective": "objective",
        "summary": {
            "runs": 9,
            "cases": 96,
            "base_mean": 0.342,
            "selected_mean": 1.0,
            "selected_delta_vs_base": 0.658,
            "selected_wins_vs_base": 96,
            "production_clean_cases": 96,
            "core_requirements_satisfied": 24,
            "core_requirements": 24,
            "external_requirements_satisfied": 2 if goal_complete else 0,
            "external_requirements": 2,
            "external_open_requirements": [] if goal_complete else ["real_or_anonymized_user_domain_material"],
        },
        "artifacts": {
            "external_proof_dossier": {"path": str(dossier_path), "exists": True},
        },
        "checks": [],
        "completion_decision": "done" if goal_complete else "open",
    }


def _fake_completion(*, goal_complete=False):
    def _audit_completion(paths):
        _audit_completion.paths = paths
        return _completion_payload(
            goal_complete=goal_complete,
            dossier_path=paths["external_proof_dossier"],
        )
    _audit_completion.paths = {}
    return _audit_completion


def _fake_kit():
    def _audit_external_evidence_kit(**kwargs):
        _audit_external_evidence_kit.calls.append(kwargs)
        return {
            "status": "external_evidence_collection_ready",
            "passed": True,
            "goal_complete": False,
            "checks": [],
            "kit_inputs": {
                "completion_audit": str(kwargs["completion_audit_path"]),
                "external_proof_dossier": str(kwargs["external_proof_dossier_path"]),
            },
            "handoff_summary": {
                "reviewer_bundle": "bundle",
                "real_user_template": "template",
                "pipeline_status": "real_user_pipeline_not_ready",
                "dossier_status": "core_proof_ready_external_admission_open",
                "completion_status": "core_synthetic_objective_verified_external_open",
                "core_synthetic_objective_complete": True,
                "external_admission_complete": False,
            },
            "next_action": "collect evidence",
            "forbidden_claims": [],
        }
    _audit_external_evidence_kit.calls = []
    return _audit_external_evidence_kit


def test_external_return_pipeline_waits_and_refreshes_kit(tmp_path, monkeypatch):
    fake_kit = _fake_kit()
    monkeypatch.setattr(pipeline_mod, "run_inbox", _fake_inbox())
    monkeypatch.setattr(pipeline_mod, "audit_completion", _fake_completion(goal_complete=False))
    monkeypatch.setattr(pipeline_mod, "audit_external_evidence_kit", fake_kit)

    payload = pipeline_mod.run_return_pipeline(inbox_dir=tmp_path / "inbox", out_dir=tmp_path / "out")

    assert payload["status"] == "external_return_pipeline_waiting"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert payload["artifacts"]["receipt"].endswith("external_evidence_receipt.json")
    assert payload["artifacts"]["external_evidence_kit"] is not None
    assert len(fake_kit.calls) == 1


def test_external_return_pipeline_received_not_admitted(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline_mod, "run_inbox", _fake_inbox(evidence_supplied=True))
    monkeypatch.setattr(pipeline_mod, "audit_completion", _fake_completion(goal_complete=False))
    monkeypatch.setattr(pipeline_mod, "audit_external_evidence_kit", _fake_kit())

    payload = pipeline_mod.run_return_pipeline(inbox_dir=tmp_path / "inbox", out_dir=tmp_path / "out")

    assert payload["status"] == "external_return_pipeline_received_not_admitted"
    assert payload["external_evidence_supplied"] is True
    assert payload["goal_complete"] is False


def test_external_return_pipeline_goal_complete_skips_collection_kit(tmp_path, monkeypatch):
    fake_kit = _fake_kit()
    monkeypatch.setattr(pipeline_mod, "run_inbox", _fake_inbox(evidence_supplied=True, goal_complete=True))
    monkeypatch.setattr(pipeline_mod, "audit_completion", _fake_completion(goal_complete=True))
    monkeypatch.setattr(pipeline_mod, "audit_external_evidence_kit", fake_kit)

    payload = pipeline_mod.run_return_pipeline(inbox_dir=tmp_path / "inbox", out_dir=tmp_path / "out")

    assert payload["status"] == "external_return_pipeline_goal_complete"
    assert payload["goal_complete"] is True
    assert payload["artifacts"]["external_evidence_kit"] is None
    assert fake_kit.calls == []
