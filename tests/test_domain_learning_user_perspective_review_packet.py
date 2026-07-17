import json

from scripts.domain_learning_blind_review_readiness_audit import audit_packet
from scripts.domain_learning_user_perspective_review_packet import (
    build_interaction_review_packet,
)


def _audit_payload(path):
    cases = []
    for domain in ["architecture_design", "analytics_sql"]:
        cases.append({
            "domain": domain,
            "label": domain.replace("_", " ").title(),
            "first_plan": {
                "needs_user_input": True,
                "ask_user_status": "required",
                "source_status": "collect_or_use_authoritative_sources",
                "tool_status": "required" if domain == "analytics_sql" else "optional_if_files_or_computation_are_supplied",
                "repair_status": "always_on",
                "selection_status": "always_on",
                "weights_status": "shadow_measure_or_conditional_route_only",
                "nontechnical_summary": "I should ask for missing specialist context before answering.",
            },
            "first_answer": {
                "decision": "ask_clarifying_questions",
                "answer_payload_present": False,
            },
            "learned_context": {
                "chunks_added": 1,
                "known_slots": ["structure", "source"],
            },
            "later_plan": {
                "can_answer_now": True,
                "learned_context_used": True,
                "source_status": "use_learned_context_and_sources",
                "tool_status": "required" if domain == "analytics_sql" else "optional_if_files_or_computation_are_supplied",
                "repair_status": "always_on",
                "selection_status": "always_on",
                "weights_status": "shadow_measure_or_conditional_route_only",
            },
            "later_answer": {
                "decision": "answer",
                "supported": True,
                "retrieved_count": 1,
                "sentinel_in_response": True,
                "response": "Grounded answer from learned context.",
            },
        })
    path.write_text(json.dumps({"status": "user_perspective_learning_loop_verified", "passed": True, "cases": cases}))
    return path


def test_user_perspective_review_packet_hides_labels_but_key_scores(tmp_path):
    audit_path = _audit_payload(tmp_path / "audit.json")

    payload = build_interaction_review_packet(audit_path, tmp_path / "packet", seed=7)

    assert payload["passed"] is True
    assert payload["summary"]["items"] == 2
    public_text = (tmp_path / "packet" / "review_items.jsonl").read_text()
    assert "factory_lane" not in public_text
    assert "factory_score" not in public_text
    assert "base_score" not in public_text

    answer_key = json.loads((tmp_path / "packet" / "answer_key.json").read_text())
    assert len(answer_key["items"]) == 2
    assert all(set(item["labels"].values()) == {"base", "factory"} for item in answer_key["items"])


def test_user_perspective_review_packet_is_readiness_auditable(tmp_path):
    audit_path = _audit_payload(tmp_path / "audit.json")
    packet_dir = tmp_path / "packet"
    public_dir = tmp_path / "public"
    build_interaction_review_packet(audit_path, packet_dir, seed=7)

    readiness = audit_packet(
        packet_dir,
        public_dir,
        min_items=2,
        min_domains=2,
    )

    assert readiness["passed"] is True
    public_files = readiness["public_bundle"]["public_files"]
    assert "answer_key.json" not in public_files
    assert "review_items.jsonl" in public_files
    assert (public_dir / "PUBLIC_MANIFEST.json").exists()
