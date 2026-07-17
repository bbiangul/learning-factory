import json
import hashlib

from scripts.domain_learning_blind_review_readiness_audit import audit_packet


def _write_packet(packet_dir, *, leak=False, artifacts=False, leaked_artifact_path=False, previews=False, unreadable_preview=False):
    packet_dir.mkdir()
    items = []
    key_items = []
    template = []
    artifact_manifest = []
    for idx in range(8):
        domain = "architect" if idx < 4 else "founder"
        item_id = f"{domain}::case{idx}"
        response_a = "response A"
        if leak and idx == 0:
            response_a += " production_selected"
        item = {
            "item_id": item_id,
            "domain": domain,
            "task_id": f"case{idx}",
            "title": f"Case {idx}",
            "prompt": "Do the work.",
            "rubric": ["Useful"],
            "review_questions": ["Which is better?"],
            "response_a": response_a,
            "response_b": "response B",
        }
        if artifacts:
            folder = "production_selected" if leaked_artifact_path and idx == 0 else f"item_{idx:03d}"
            artifact_path = packet_dir / "review_artifacts" / folder / "response_A" / "docx.docx"
            artifact_path.parent.mkdir(parents=True, exist_ok=True)
            artifact_path.write_text(f"artifact {idx}")
            rel_path = str(artifact_path.relative_to(packet_dir))
            artifact = {
                "kind": "docx",
                "file": rel_path,
                "sha256": hashlib.sha256(artifact_path.read_bytes()).hexdigest(),
            }
            if previews:
                artifact["preview"] = {
                    "type": "docx",
                    "readable": not unreadable_preview,
                    "text": "" if unreadable_preview else f"artifact {idx}",
                    "chars": 0 if unreadable_preview else len(f"artifact {idx}"),
                }
            item["artifacts_a"] = [artifact]
            artifact_manifest.append({"item_id": item_id, "response_a": [artifact], "response_b": []})
        items.append(item)
        key_items.append({
            "item_id": item_id,
            "labels": {"A": "factory" if idx % 2 == 0 else "base", "B": "base" if idx % 2 == 0 else "factory"},
            "factory_lane": "production_selected",
            "factory_leaf_lane": "full_constrained_repaired",
            "base_score": 0.2,
            "factory_score": 1.0,
        })
        template.append({"reviewer_id": "", "item_id": item_id, "choice": "", "confidence": None, "notes": ""})
    (packet_dir / "review_items.jsonl").write_text("\n".join(json.dumps(item) for item in items) + "\n")
    (packet_dir / "answer_key.json").write_text(json.dumps({"seed": 7, "items": key_items}))
    (packet_dir / "review_results_template.jsonl").write_text("\n".join(json.dumps(row) for row in template) + "\n")
    (packet_dir / "review_packet.md").write_text("# Review\n\n" + "\n".join(item["response_a"] for item in items))
    if artifact_manifest:
        (packet_dir / "artifact_manifest.json").write_text(json.dumps({"items": artifact_manifest}))


def test_blind_review_readiness_creates_key_free_public_bundle(tmp_path):
    packet_dir = tmp_path / "packet"
    public_dir = tmp_path / "public"
    _write_packet(packet_dir)

    payload = audit_packet(packet_dir, public_dir)

    assert payload["passed"] is True
    public_files = {path.name for path in public_dir.iterdir()}
    assert "answer_key.json" not in public_files
    assert "review_packet.md" in public_files
    assert "REVIEWER_INSTRUCTIONS.md" in public_files
    assert "reviewer_manifest_template.json" in public_files
    assert "PUBLIC_MANIFEST.json" in public_files
    public_manifest = json.loads((public_dir / "PUBLIC_MANIFEST.json").read_text())
    assert "PUBLIC_MANIFEST.json" not in public_manifest["checksums"]
    for filename, digest in public_manifest["checksums"].items():
        assert hashlib.sha256((public_dir / filename).read_bytes()).hexdigest() == digest


def test_blind_review_readiness_copies_artifacts_into_public_bundle(tmp_path):
    packet_dir = tmp_path / "packet"
    public_dir = tmp_path / "public"
    _write_packet(packet_dir, artifacts=True)

    payload = audit_packet(packet_dir, public_dir, require_artifacts=True)

    assert payload["passed"] is True
    checks = {check["name"]: check for check in payload["checks"]}
    assert checks["artifact_refs_exist_and_hide_answer_key_fields"]["passed"] is True
    public_manifest = json.loads((public_dir / "PUBLIC_MANIFEST.json").read_text())
    artifact_files = [name for name in public_manifest["public_files"] if name.startswith("review_artifacts/")]
    assert artifact_files
    for filename in artifact_files:
        assert (public_dir / filename).exists()


def test_blind_review_readiness_requires_readable_artifact_previews(tmp_path):
    packet_dir = tmp_path / "packet"
    public_dir = tmp_path / "public"
    _write_packet(packet_dir, artifacts=True, previews=True)

    payload = audit_packet(packet_dir, public_dir, require_artifacts=True, require_artifact_previews=True)

    assert payload["passed"] is True
    checks = {check["name"]: check for check in payload["checks"]}
    artifact_evidence = checks["artifact_refs_exist_and_hide_answer_key_fields"]["evidence"]
    assert artifact_evidence["missing_previews"] == []
    assert artifact_evidence["unreadable_previews"] == []


def test_blind_review_readiness_fails_unreadable_artifact_previews(tmp_path):
    packet_dir = tmp_path / "packet"
    _write_packet(packet_dir, artifacts=True, previews=True, unreadable_preview=True)

    payload = audit_packet(packet_dir, require_artifacts=True, require_artifact_previews=True)

    assert payload["passed"] is False
    checks = {check["name"]: check for check in payload["checks"]}
    artifact_evidence = checks["artifact_refs_exist_and_hide_answer_key_fields"]["evidence"]
    assert artifact_evidence["unreadable_previews"]


def test_blind_review_readiness_requires_artifacts_when_requested(tmp_path):
    packet_dir = tmp_path / "packet"
    _write_packet(packet_dir)

    payload = audit_packet(packet_dir, require_artifacts=True)

    assert payload["passed"] is False
    checks = {check["name"]: check for check in payload["checks"]}
    assert checks["artifact_refs_exist_and_hide_answer_key_fields"]["passed"] is False


def test_blind_review_readiness_detects_artifact_path_lane_leak(tmp_path):
    packet_dir = tmp_path / "packet"
    _write_packet(packet_dir, artifacts=True, leaked_artifact_path=True)

    payload = audit_packet(packet_dir, require_artifacts=True)

    assert payload["passed"] is False
    checks = {check["name"]: check for check in payload["checks"]}
    assert checks["artifact_refs_exist_and_hide_answer_key_fields"]["passed"] is False


def test_blind_review_readiness_detects_public_lane_leak(tmp_path):
    packet_dir = tmp_path / "packet"
    _write_packet(packet_dir, leak=True)

    payload = audit_packet(packet_dir)

    assert payload["passed"] is False
    checks = {check["name"]: check for check in payload["checks"]}
    assert checks["public_packet_hides_answer_key_fields"]["passed"] is False
    assert "production_selected" in checks["public_packet_hides_answer_key_fields"]["evidence"]["leaked_markers"]
