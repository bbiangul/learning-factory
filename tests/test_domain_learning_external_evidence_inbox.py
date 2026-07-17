import json

import scripts.domain_learning_external_evidence_inbox as inbox_mod
from scripts.domain_learning_external_evidence_inbox import build_receipt, discover_inbox, run_inbox


def _fake_intake(status="waiting_for_external_evidence", *, goal_complete=False):
    def _run_intake(**kwargs):
        out_dir = kwargs["out_dir"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "external_evidence_intake.json").write_text(json.dumps({
            "status": status,
            "passed": True,
            "goal_complete": goal_complete,
            "external_evidence_supplied": bool(
                kwargs.get("review_result_paths")
                or kwargs.get("interaction_review_result_paths")
                or kwargs.get("real_user_pack_dir")
            ),
        }))
        (out_dir / "external_evidence_intake.md").write_text("# Intake\n")
        _run_intake.calls.append(kwargs)
        return {
            "status": status,
            "passed": True,
            "goal_complete": goal_complete,
            "external_evidence_supplied": bool(
                kwargs.get("review_result_paths")
                or kwargs.get("interaction_review_result_paths")
                or kwargs.get("real_user_pack_dir")
            ),
        }
    _run_intake.calls = []
    return _run_intake


def test_external_evidence_inbox_initializes_and_waits(tmp_path, monkeypatch):
    fake = _fake_intake()
    monkeypatch.setattr(inbox_mod, "run_intake", fake)

    payload = run_inbox(inbox_dir=tmp_path / "inbox", out_dir=tmp_path / "out")

    assert payload["status"] == "external_evidence_inbox_waiting"
    assert payload["passed"] is True
    assert payload["goal_complete"] is False
    assert (tmp_path / "inbox" / "README.md").exists()
    readme = (tmp_path / "inbox" / "README.md").read_text()
    assert "V211 marks the core synthetic objective complete" in readme
    assert "missing returns named by V220" in readme
    assert "interaction_reviewer_manifest.json" in readme
    assert "distinct from the standard blind-review manifest" in readme
    assert (tmp_path / "inbox" / "review_results").is_dir()
    assert (tmp_path / "inbox" / "interaction_review_results").is_dir()
    assert (tmp_path / "out" / "external_evidence_receipt.json").exists()
    assert payload["receipt"]["review_evidence_state"] == "not_supplied"
    assert payload["receipt"]["real_user_evidence_state"] == "not_supplied"
    assert fake.calls[0]["review_result_paths"] == []
    assert fake.calls[0]["interaction_review_result_paths"] == []
    assert fake.calls[0]["real_user_pack_dir"] is None


def test_external_evidence_inbox_discovers_review_returns(tmp_path, monkeypatch):
    fake = _fake_intake(status="external_evidence_received_not_admitted")
    monkeypatch.setattr(inbox_mod, "run_intake", fake)
    inbox = tmp_path / "inbox"
    (inbox / "review_results").mkdir(parents=True)
    (inbox / "real_user_pack").mkdir()
    (inbox / "proof_artifacts").mkdir()
    (inbox / "review_results" / "reviewer_1.jsonl").write_text("{}\n")
    (inbox / "reviewer_manifest.json").write_text(json.dumps({"reviewers": []}))

    payload = run_inbox(inbox_dir=inbox, out_dir=tmp_path / "out")

    assert payload["status"] == "external_evidence_inbox_received_not_admitted"
    assert payload["receipt"]["review_evidence_state"] == "complete_candidate"
    assert payload["receipt"]["real_user_evidence_state"] == "not_supplied"
    assert fake.calls[0]["review_result_paths"] == [inbox / "review_results" / "reviewer_1.jsonl"]
    assert fake.calls[0]["reviewer_manifest_path"] == inbox / "reviewer_manifest.json"
    assert fake.calls[0]["interaction_review_result_paths"] == []


def test_external_evidence_inbox_discovers_interaction_review_returns(tmp_path, monkeypatch):
    fake = _fake_intake(status="external_evidence_received_not_admitted")
    monkeypatch.setattr(inbox_mod, "run_intake", fake)
    inbox = tmp_path / "inbox"
    (inbox / "review_results").mkdir(parents=True)
    (inbox / "interaction_review_results").mkdir()
    (inbox / "real_user_pack").mkdir()
    (inbox / "proof_artifacts").mkdir()
    (inbox / "interaction_review_results" / "reviewer_1.jsonl").write_text("{}\n")
    (inbox / "interaction_reviewer_manifest.json").write_text(json.dumps({"reviewers": []}))

    payload = run_inbox(inbox_dir=inbox, out_dir=tmp_path / "out")

    assert payload["status"] == "external_evidence_inbox_received_not_admitted"
    assert payload["receipt"]["review_evidence_state"] == "not_supplied"
    assert payload["receipt"]["interaction_review_evidence_state"] == "complete_candidate"
    assert fake.calls[0]["interaction_review_result_paths"] == [
        inbox / "interaction_review_results" / "reviewer_1.jsonl"
    ]
    assert fake.calls[0]["interaction_reviewer_manifest_path"] == inbox / "interaction_reviewer_manifest.json"


def test_external_evidence_inbox_discovers_real_user_pack_and_proof(tmp_path, monkeypatch):
    fake = _fake_intake(status="external_evidence_received_not_admitted")
    monkeypatch.setattr(inbox_mod, "run_intake", fake)
    inbox = tmp_path / "inbox"
    (inbox / "review_results").mkdir(parents=True)
    (inbox / "real_user_pack").mkdir()
    (inbox / "proof_artifacts").mkdir()
    (inbox / "real_user_pack" / "user_domain_manifest.json").write_text("{}")
    (inbox / "proof_artifacts" / "domain_proof_matrix.json").write_text("{}")
    (inbox / "proof_artifacts" / "domain_proof_audit.json").write_text("{}")

    payload = run_inbox(inbox_dir=inbox, out_dir=tmp_path / "out")

    assert payload["status"] == "external_evidence_inbox_received_not_admitted"
    assert payload["receipt"]["review_evidence_state"] == "not_supplied"
    assert payload["receipt"]["interaction_review_evidence_state"] == "not_supplied"
    assert payload["receipt"]["real_user_evidence_state"] == "same_pack_proof_candidate"
    assert fake.calls[0]["real_user_pack_dir"] == inbox / "real_user_pack"
    assert fake.calls[0]["real_user_matrix_path"] == inbox / "proof_artifacts" / "domain_proof_matrix.json"
    assert fake.calls[0]["real_user_proof_audit_path"] == inbox / "proof_artifacts" / "domain_proof_audit.json"


def test_external_evidence_inbox_rejects_ambiguous_manifest_and_answer_key(tmp_path, monkeypatch):
    fake = _fake_intake()
    monkeypatch.setattr(inbox_mod, "run_intake", fake)
    inbox = tmp_path / "inbox"
    (inbox / "review_results").mkdir(parents=True)
    (inbox / "real_user_pack").mkdir()
    (inbox / "proof_artifacts").mkdir()
    (inbox / "reviewer_manifest.json").write_text("{}")
    (inbox / "review_results" / "reviewer_manifest.json").write_text("{}")
    (inbox / "answer_key.json").write_text("{}")

    payload = run_inbox(inbox_dir=inbox, out_dir=tmp_path / "out")

    assert payload["status"] == "external_evidence_inbox_failed"
    assert payload["passed"] is False
    assert payload["receipt"]["ready_for_intake"] is False
    assert payload["artifacts"]["receipt"].endswith("external_evidence_receipt.json")
    assert fake.calls == []
    kinds = {issue["kind"] for issue in payload["discovery"]["issues"]}
    assert "ambiguous_reviewer_manifest" in kinds
    assert "forbidden_answer_key_in_inbox" in kinds


def test_discover_inbox_requires_manifest_for_review_rows(tmp_path):
    inbox = tmp_path / "inbox"
    (inbox / "review_results").mkdir(parents=True)
    (inbox / "real_user_pack").mkdir()
    (inbox / "proof_artifacts").mkdir()
    (inbox / "review_results" / "reviewer_1.jsonl").write_text("{}\n")

    discovery = discover_inbox(inbox)

    assert discovery["evidence_supplied"] is True
    assert discovery["issues"] == [{
        "kind": "review_results_without_reviewer_manifest",
        "paths": [str(inbox / "review_results" / "reviewer_1.jsonl")],
    }]


def test_discover_inbox_requires_manifest_for_interaction_review_rows(tmp_path):
    inbox = tmp_path / "inbox"
    (inbox / "review_results").mkdir(parents=True)
    (inbox / "interaction_review_results").mkdir()
    (inbox / "real_user_pack").mkdir()
    (inbox / "proof_artifacts").mkdir()
    (inbox / "interaction_review_results" / "reviewer_1.jsonl").write_text("{}\n")

    discovery = discover_inbox(inbox)

    assert discovery["evidence_supplied"] is True
    assert discovery["issues"] == [{
        "kind": "interaction_review_results_without_reviewer_manifest",
        "paths": [str(inbox / "interaction_review_results" / "reviewer_1.jsonl")],
    }]


def test_discover_inbox_rejects_reusing_standard_manifest_for_interaction_review(tmp_path):
    inbox = tmp_path / "inbox"
    (inbox / "review_results").mkdir(parents=True)
    (inbox / "interaction_review_results").mkdir()
    (inbox / "real_user_pack").mkdir()
    (inbox / "proof_artifacts").mkdir()
    (inbox / "interaction_review_results" / "reviewer_1.jsonl").write_text("{}\n")
    (inbox / "reviewer_manifest.json").write_text("{}")

    discovery = discover_inbox(inbox)

    kinds = [issue["kind"] for issue in discovery["issues"]]
    assert "interaction_review_results_without_reviewer_manifest" in kinds
    assert "interaction_review_reuses_standard_reviewer_manifest" in kinds


def test_returned_evidence_receipt_classifies_partial_real_user_proof(tmp_path):
    inbox = tmp_path / "inbox"
    (inbox / "review_results").mkdir(parents=True)
    (inbox / "real_user_pack").mkdir()
    (inbox / "proof_artifacts").mkdir()
    (inbox / "real_user_pack" / "user_domain_manifest.json").write_text("{}")
    (inbox / "proof_artifacts" / "domain_proof_matrix.json").write_text("{}")

    receipt = build_receipt(discover_inbox(inbox))

    assert receipt["ready_for_intake"] is False
    assert receipt["goal_evidence_complete_candidate"] is False
    assert receipt["review_evidence_state"] == "not_supplied"
    assert receipt["interaction_review_evidence_state"] == "not_supplied"
    assert receipt["real_user_evidence_state"] == "partial_missing_proof_artifact"
    assert "real/anonymized pack plus same-pack matrix and proof audit" in receipt["missing_for_goal"]


def test_returned_evidence_receipt_can_be_complete_candidate(tmp_path):
    inbox = tmp_path / "inbox"
    (inbox / "review_results").mkdir(parents=True)
    (inbox / "real_user_pack").mkdir()
    (inbox / "proof_artifacts").mkdir()
    (inbox / "review_results" / "reviewer_1.jsonl").write_text("{}\n")
    (inbox / "interaction_review_results").mkdir()
    (inbox / "interaction_review_results" / "reviewer_1.jsonl").write_text("{}\n")
    (inbox / "reviewer_manifest.json").write_text("{}")
    (inbox / "interaction_reviewer_manifest.json").write_text("{}")
    (inbox / "real_user_pack" / "user_domain_manifest.json").write_text("{}")
    (inbox / "proof_artifacts" / "domain_proof_matrix.json").write_text("{}")
    (inbox / "proof_artifacts" / "domain_proof_audit.json").write_text("{}")

    receipt = build_receipt(discover_inbox(inbox))

    assert receipt["ready_for_intake"] is True
    assert receipt["goal_evidence_complete_candidate"] is True
    assert receipt["review_evidence_state"] == "complete_candidate"
    assert receipt["interaction_review_evidence_state"] == "complete_candidate"
    assert receipt["real_user_evidence_state"] == "same_pack_proof_candidate"
    assert receipt["missing_for_goal"] == []
