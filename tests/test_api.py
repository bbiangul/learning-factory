"""End-to-end API smoke test (PRD §8): the full loop through HTTP."""
import json

import pytest
from fastapi.testclient import TestClient

from learning_core.api.app import create_app
from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine

DIM = 64
RUBRIC = '{"keywords": ["shear", "bending", "moment", "reinforcement"]}'


@pytest.fixture
def client(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "api.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    engine = Engine(settings)
    app = create_app(engine)
    yield TestClient(app), engine
    engine.close()


def test_health(client):
    c, _ = client
    r = c.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_openai_chat_surface_rejects_unqualified_or_unsupported_models(client):
    c, _ = client
    pid = c.post("/packs", json={"name": "external-harness"}).json()["id"]
    payload = {"messages": [{"role": "user", "content": "Hello"}]}

    bad_name = c.post("/v1/chat/completions", json={
        **payload, "model": "some-frontier-model",
    })
    assert bad_name.status_code == 422

    unsupported = c.post("/v1/chat/completions", json={
        **payload, "model": f"learning-core-pack-{pid}",
    })
    assert unsupported.status_code == 409


def test_openai_chat_surface_binds_pack_champion_and_returns_tool_calls(
        client, tmp_path, monkeypatch):
    c, engine = client
    capture_dir = tmp_path / "captures"
    monkeypatch.setenv("LEARNING_CORE_CAPTURE_CHAT_DIR", str(capture_dir))
    pid = c.post("/packs", json={"name": "tool-specialist"}).json()["id"]
    adapter = tmp_path / "champion.json"
    adapter.write_text(json.dumps({"pairs": {}, "knowledge": ["tool-specialist"]}))
    engine.db.conn.execute(
        "INSERT INTO adapter(domain_pack_id,name,path,status,score_wholesystem,score_weightsonly) "
        "VALUES (?,?,?, 'champion', 1, 1)",
        (pid, "tool-specialist-v1", str(adapter)),
    )
    engine.db.conn.commit()

    observed = {}

    def generate_chat(messages, tools=None, max_new_tokens=None):
        observed.update({
            "messages": messages, "tools": tools, "max_new_tokens": max_new_tokens,
            "active_adapter": engine.llm.active_adapter,
        })
        return {
            "content": "",
            "tool_calls": [{
                "id": "call_test", "type": "function",
                "function": {"name": "search", "arguments": '{"query":"prazo"}'},
            }],
            "finish_reason": "tool_calls",
            "prompt_tokens": 12,
            "completion_tokens": 7,
        }

    engine.llm.generate_chat = generate_chat
    response = c.post("/v1/chat/completions", json={
        "model": f"learning-core-pack-{pid}",
        "messages": [{"role": "user", "content": "Find the deadline"}],
        "tools": [{"type": "function", "function": {
            "name": "search", "description": "Search documents",
            "parameters": {"type": "object", "properties": {
                "query": {"type": "string"},
            }},
        }}],
        "max_tokens": 128,
    })

    assert response.status_code == 200
    body = response.json()
    assert body["choices"][0]["finish_reason"] == "tool_calls"
    assert body["choices"][0]["message"]["tool_calls"][0]["function"] == {
        "name": "search", "arguments": '{"query":"prazo"}',
    }
    assert body["usage"] == {
        "prompt_tokens": 12, "completion_tokens": 7, "total_tokens": 19,
    }
    assert observed["active_adapter"] == str(adapter)
    assert observed["max_new_tokens"] == 128
    assert engine.llm.active_adapter is None
    captures = list(capture_dir.glob("*.json"))
    assert len(captures) == 1
    captured = json.loads(captures[0].read_text())
    assert captured["request"]["messages"] == [{
        "role": "user", "content": "Find the deadline",
    }]
    assert captured["result"]["tool_calls"][0]["function"]["name"] == "search"


def test_openai_tool_policy_adapter_cannot_supply_prose_or_plain_answers(
        client, tmp_path):
    c, engine = client
    engine.settings.adapter.tool_policy_only = True
    pid = c.post("/packs", json={"name": "policy-specialist"}).json()["id"]
    adapter = tmp_path / "policy.json"
    adapter.write_text(json.dumps({"pairs": {}, "knowledge": ["policy"]}))
    engine.db.conn.execute(
        "INSERT INTO adapter(domain_pack_id,name,path,status) VALUES (?,?,?,'champion')",
        (pid, "policy-v1", str(adapter)),
    )
    engine.db.conn.commit()
    active_paths = []

    def generate_chat(messages, tools=None, max_new_tokens=None):
        active_paths.append(engine.llm.active_adapter)
        if engine.llm.active_adapter:
            return {
                "content": "unsafe learned prose", "tool_calls": [],
                "finish_reason": "stop", "prompt_tokens": 4,
                "completion_tokens": 2,
            }
        return {
            "content": "clean base answer", "tool_calls": [],
            "finish_reason": "stop", "prompt_tokens": 5,
            "completion_tokens": 3,
        }

    engine.llm.generate_chat = generate_chat
    tool_response = c.post("/v1/chat/completions", json={
        "model": f"learning-core-pack-{pid}",
        "messages": [{"role": "user", "content": "Check the source"}],
        "tools": [{"type": "function", "function": {"name": "inspect_source"}}],
    })
    assert tool_response.status_code == 200
    assert tool_response.json()["choices"][0]["message"]["content"] == "clean base answer"
    assert tool_response.json()["usage"] == {
        "prompt_tokens": 9, "completion_tokens": 5, "total_tokens": 14,
    }
    assert active_paths == [str(adapter), None]

    active_paths.clear()
    plain_response = c.post("/v1/chat/completions", json={
        "model": f"learning-core-pack-{pid}",
        "messages": [{"role": "user", "content": "Explain the conclusion"}],
    })
    assert plain_response.status_code == 200
    assert plain_response.json()["choices"][0]["message"]["content"] == "clean base answer"
    assert active_paths == [None]


def test_ui_served(client):
    c, _ = client
    r = c.get("/")
    assert r.status_code == 200 and "Learning Factory" in r.text


def test_owner_can_add_locked_evaluation_only_challenge(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "honest-practice"}).json()["id"]

    response = c.post(f"/packs/{pid}/challenges", json={
        "question": "A fresh transfer question",
        "reference_answer": "Use the source and distinguish absence from unavailability.",
        "essential_terms": ["source", "absence", "source"],
        "wrong_claims": ["was never published", "was never published"],
    })

    assert response.status_code == 200
    assert response.json()["locked"] is True
    assert response.json()["essential_terms"] == ["source", "absence"]
    assert response.json()["wrong_claims"] == ["was never published"]
    row = engine.db.conn.execute(
        "SELECT prompt,reference_deliverable,rubric_json,locked FROM gdpval_task "
        "WHERE id=?", (response.json()["task_id"],),
    ).fetchone()
    assert row["locked"] == 1
    rubric = json.loads(row["rubric_json"])
    assert rubric["author"] == "owner_challenge"
    assert rubric["max_new_tokens"] == 256
    assert rubric["concept_groups"] == [["source"], ["absence"]]
    assert rubric["forbidden_concept_groups"] == [["was never published"]]
    assert rubric["concept_max_gap"] == 1
    assert engine.db.conn.execute(
        "SELECT COUNT(*) c FROM adapter_training_example WHERE domain_pack_id=?", (pid,),
    ).fetchone()["c"] == 0


def test_challenge_requires_independent_scoring_terms(client):
    c, _ = client
    pid = c.post("/packs", json={"name": "invalid-challenge"}).json()["id"]
    response = c.post(f"/packs/{pid}/challenges", json={
        "question": "Fresh question", "reference_answer": "Answer", "essential_terms": [],
    })
    assert response.status_code == 422


def test_owner_can_withdraw_and_restore_locked_challenge_without_deleting_it(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "withdraw-challenge"}).json()["id"]
    task_id = c.post(f"/packs/{pid}/challenges", json={
        "question": "Fresh question",
        "reference_answer": "Checked answer",
        "essential_terms": ["checked"],
    }).json()["task_id"]

    listed = c.get(f"/packs/{pid}/challenges").json()
    assert listed == [{
        "task_id": task_id,
        "kind": "question",
        "author": "owner_challenge",
        "active": True,
        "withdrawn_reason": None,
        "withdrawn_at": None,
        "created_at": listed[0]["created_at"],
    }]
    assert c.get(f"/packs/{pid}/learning-summary").json()["independent_checks"] == 1

    withdrawn = c.post(f"/packs/{pid}/challenges/{task_id}/withdraw", json={})
    assert withdrawn.json() == {"task_id": task_id, "active": False}
    row = engine.db.conn.execute(
        "SELECT prompt,reference_deliverable,rubric_json,locked FROM gdpval_task WHERE id=?",
        (task_id,),
    ).fetchone()
    assert row["prompt"] == "Fresh question"
    assert row["reference_deliverable"] == "Checked answer"
    assert row["locked"] == 1
    rubric = json.loads(row["rubric_json"])
    assert rubric["invalidated"] is True
    assert rubric["invalidated_reason"] == "owner_withdrawn"
    assert rubric["invalidated_at"]
    assert c.get(f"/packs/{pid}/learning-summary").json()["independent_checks"] == 0

    restored = c.post(f"/packs/{pid}/challenges/{task_id}/restore", json={})
    assert restored.json() == {"task_id": task_id, "active": True}
    restored_rubric = json.loads(engine.db.conn.execute(
        "SELECT rubric_json FROM gdpval_task WHERE id=?", (task_id,),
    ).fetchone()["rubric_json"])
    assert "invalidated" not in restored_rubric
    assert c.get(f"/packs/{pid}/learning-summary").json()["independent_checks"] == 1


def test_owner_can_stage_native_multiturn_tool_trajectory(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "tool-trajectories"}).json()["id"]
    tools = [{"type": "function", "function": {
        "name": "search", "description": "Search source text",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"},
        }},
    }}]
    messages = [
        {"role": "user", "content": "Find the warranty clause."},
        {"role": "assistant", "tool_calls": [{
            "id": "call_1", "type": "function",
            "function": {"name": "search", "arguments": '{"query":"warranty"}'},
        }]},
        {"role": "tool", "tool_call_id": "call_1",
         "content": '{"hits":[{"line":42}]}'},
        {"role": "assistant", "tool_calls": [{
            "id": "call_2", "type": "function",
            "function": {"name": "search", "arguments": '{"query":"bond"}'},
        }]},
    ]
    response = c.post(f"/packs/{pid}/tool-trajectories", json={
        "messages": messages, "tools": tools,
    })
    assert response.status_code == 200
    assert response.json()["turns"] == 4
    row = engine.db.conn.execute(
        "SELECT messages_json,tools_json,approved_by FROM adapter_training_example "
        "WHERE id=?", (response.json()["training_example_id"],),
    ).fetchone()
    assert json.loads(row["messages_json"]) == messages
    assert json.loads(row["tools_json"]) == tools
    assert row["approved_by"] == "user"


def test_owner_can_withdraw_and_restore_checked_tool_trajectory(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "withdraw-tool-trajectory"}).json()["id"]
    tools = [{"type": "function", "function": {
        "name": "search", "parameters": {"type": "object"},
    }}]
    messages = [
        {"role": "user", "content": "Find the checked record."},
        {"role": "assistant", "tool_calls": [{
            "type": "function", "function": {"name": "search", "arguments": "{}"},
        }]},
    ]
    example_id = c.post(f"/packs/{pid}/tool-trajectories", json={
        "messages": messages, "tools": tools,
    }).json()["training_example_id"]

    listed = c.get(f"/packs/{pid}/tool-trajectories").json()
    assert listed == [{
        "training_example_id": example_id,
        "turns": 2,
        "tools": 1,
        "target_kind": "tool_call",
        "active": True,
        "withdrawn_reason": None,
        "withdrawn_at": None,
        "created_at": listed[0]["created_at"],
        "represented_by_champion": False,
    }]

    withdrawn = c.post(
        f"/packs/{pid}/tool-trajectories/{example_id}/withdraw", json={},
    )
    assert withdrawn.status_code == 200
    assert withdrawn.json() == {
        "training_example_id": example_id,
        "active": False,
        "represented_by_champion": False,
    }
    row = engine.db.conn.execute(
        "SELECT invalidated,invalidated_reason,invalidated_at "
        "FROM adapter_training_example WHERE id=?", (example_id,),
    ).fetchone()
    assert row["invalidated"] == 1
    assert row["invalidated_reason"] == "owner_withdrawn"
    assert row["invalidated_at"]
    assert c.get(f"/packs/{pid}/learning-summary").json()["practice_examples"] == 0

    restored = c.post(
        f"/packs/{pid}/tool-trajectories/{example_id}/restore", json={},
    )
    assert restored.json() == {"training_example_id": example_id, "active": True}
    assert c.get(f"/packs/{pid}/learning-summary").json()["practice_examples"] == 1


def test_tool_trajectory_rejects_unoffered_target_call(client):
    c, _ = client
    pid = c.post("/packs", json={"name": "invalid-tool-trajectory"}).json()["id"]
    response = c.post(f"/packs/{pid}/tool-trajectories", json={
        "tools": [],
        "messages": [
            {"role": "user", "content": "Search."},
            {"role": "assistant", "tool_calls": [{
                "type": "function", "function": {"name": "search", "arguments": "{}"},
            }]},
        ],
    })
    assert response.status_code == 422


def test_owner_can_lock_native_tool_trajectory_as_eval_only(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "tool-trajectory-challenge"}).json()["id"]
    tools = [{"type": "function", "function": {
        "name": "search", "parameters": {"type": "object"},
    }}]
    messages = [
        {"role": "user", "content": "Find payment terms."},
        {"role": "assistant", "tool_calls": [{
            "type": "function",
            "function": {"name": "search", "arguments": '{"keywords":"payment"}'},
        }]},
    ]
    response = c.post(f"/packs/{pid}/tool-trajectory-challenges", json={
        "messages": messages, "tools": tools,
    })
    assert response.status_code == 200
    task = engine.db.conn.execute(
        "SELECT rubric_json FROM gdpval_task WHERE id=?", (response.json()["task_id"],),
    ).fetchone()
    rubric = json.loads(task["rubric_json"])
    assert rubric["tool_trajectory"]["messages"] == messages[:-1]
    assert rubric["tool_trajectory"]["target"] == messages[-1]
    assert rubric["max_new_tokens"] == engine.settings.model.max_new_tokens


def test_tool_trajectory_challenge_sizes_budget_for_large_checked_answer(client):
    c, engine = client
    engine.settings.model.max_new_tokens = 2048
    pid = c.post("/packs", json={"name": "large-tool-answer"}).json()["id"]
    expected = json.dumps({"report": "verified " * 160}, separators=(",", ":"))
    response = c.post(f"/packs/{pid}/tool-trajectory-challenges", json={
        "tools": [],
        "messages": [
            {"role": "user", "content": "Return the complete checked report."},
            {"role": "assistant", "content": expected},
        ],
    })

    assert response.status_code == 200
    assert 512 < response.json()["max_new_tokens"] <= 2048
    row = engine.db.conn.execute(
        "SELECT rubric_json FROM gdpval_task WHERE id=?",
        (response.json()["task_id"],),
    ).fetchone()
    assert json.loads(row["rubric_json"])["max_new_tokens"] == response.json()["max_new_tokens"]
    assert engine.db.conn.execute(
        "SELECT COUNT(*) c FROM adapter_training_example WHERE domain_pack_id=?", (pid,),
    ).fetchone()["c"] == 0


def test_openai_capture_is_explicitly_disabled_by_default(client, tmp_path, monkeypatch):
    c, _engine = client
    monkeypatch.delenv("LEARNING_CORE_CAPTURE_CHAT_DIR", raising=False)
    pid = c.post("/packs", json={"name": "no-implicit-capture"}).json()["id"]
    response = c.post("/v1/chat/completions", json={
        "model": f"learning-core-pack-{pid}",
        "messages": [{"role": "user", "content": "hello"}],
    })
    assert response.status_code == 409  # stub runtime has no native chat surface
    assert not (tmp_path / "captures").exists()


def test_ui_distinguishes_scoped_specialist_from_base_in_closed_book(client):
    c, _ = client
    html = c.get("/").text
    assert "From practiced memory" in html
    assert "General model · no matching practiced ability" in html


def test_ui_uses_plain_learning_states_and_preserves_not_measured(client):
    c, _ = client
    html = c.get("/").text

    assert "Saved to your workspace" in html
    assert "Correction active" in html
    assert "Practice what you&rsquo;ve taught" in html
    assert "What it can use now" in html
    assert "Not measured" in html
    assert "On its own (weights only)" not in html
    assert "Save as separate challenge" in html
    assert "Wrong claims that must fail" in html
    assert "Saved separate challenges" in html


def test_workspace_list_comes_from_server_database(client):
    c, _ = client
    first = c.post("/packs", json={"name": "First", "occupation": "invented-a"}).json()
    second = c.post("/packs", json={"name": "Second", "occupation": "invented-b"}).json()

    listed = c.get("/packs")

    assert listed.status_code == 200
    assert [(item["id"], item["name"], item["occupation"]) for item in listed.json()] == [
        (first["id"], "First", "invented-a"),
        (second["id"], "Second", "invented-b"),
    ]


def test_learning_summary_separates_notes_corrections_checks_and_practice(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "learning-ledger"}).json()["id"]

    empty = c.get(f"/packs/{pid}/learning-summary").json()
    assert empty == {
        "saved_notes": 0, "active_corrections": 0, "saved_checks": 0,
        "checked_tools": 0, "practice_examples": 0, "practice_attempts": 0,
        "kept_versions": 0, "independent_checks": 0,
        "latest_practice_outcome": None,
    }

    taught = c.post(f"/packs/{pid}/ask", json={
        "question": "Our premium plan is called AuroraCare.", "mode": "teach",
    })
    assert taught.status_code == 200
    corrected = c.post(f"/packs/{pid}/correct", json={
        "question": "What is our premium plan called?",
        "correction": "Our premium plan is called AuroraCare.",
    })
    assert corrected.status_code == 200
    engine.db.conn.execute(
        "INSERT INTO learned_tool(domain_pack_id,name,kind,spec_json,triggers,enabled) "
        "VALUES (?,?, 'formula_expr', '{}', 'aurora', 1)",
        (pid, "Aurora checker"),
    )
    engine.db.conn.commit()

    summary = c.get(f"/packs/{pid}/learning-summary").json()
    assert summary["saved_notes"] >= 1
    assert summary["active_corrections"] == 1
    assert summary["saved_checks"] == 1
    assert summary["checked_tools"] == 1
    assert summary["practice_examples"] == 1
    assert summary["practice_attempts"] == 0
    assert summary["kept_versions"] == 0
    assert summary["independent_checks"] == 0


def test_learning_summary_rejects_unknown_workspace(client):
    c, _ = client
    assert c.get("/packs/999/learning-summary").status_code == 404


def test_latest_practice_job_recovers_background_status(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "recover-practice"}).json()["id"]

    assert c.get(f"/packs/{pid}/practice-job").json() == {"job": None}
    started = c.post(f"/packs/{pid}/learn").json()

    queued = c.get(f"/packs/{pid}/practice-job").json()["job"]
    assert queued["id"] == started["job_id"]
    assert queued["type"] == "train"
    assert queued["status"] == "queued"

    assert engine.runner.process_one() == started["job_id"]
    finished = c.get(f"/packs/{pid}/practice-job").json()["job"]
    assert finished["id"] == started["job_id"]
    assert finished["status"] == "done"
    assert finished["result_json"]
    assert c.get("/packs/999/practice-job").status_code == 404


def test_correction_drops_failed_model_restatement(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "clean-correction"}).json()["id"]

    result = c.post(f"/packs/{pid}/correct", json={
        "question": "What is our premium plan called?",
        "correction": "Our premium plan is called AuroraCare.",
    }).json()

    chunk = engine.db.conn.execute(
        "SELECT text FROM document_chunk WHERE id=?", (result["retrievable_chunk_id"],),
    ).fetchone()["text"]
    assert "AuroraCare" in chunk
    assert "don't know" not in chunk.lower()
    assert "haven't studied" not in chunk.lower()


def test_complete_sentence_correction_does_not_wait_for_model_restatement(client, monkeypatch):
    c, engine = client
    pid = c.post("/packs", json={"name": "immediate-correction"}).json()["id"]

    def should_not_run(*_args, **_kwargs):
        raise AssertionError("complete owner answers must be stored verbatim")

    monkeypatch.setattr(engine.llm, "generate", should_not_run)
    response = c.post(f"/packs/{pid}/correct", json={
        "question": "Is the inspection mandatory?",
        "correction": "No. The signed non-inspection declaration makes it optional.",
    })

    assert response.status_code == 200
    chunk = engine.db.conn.execute(
        "SELECT text FROM document_chunk WHERE id=?",
        (response.json()["retrievable_chunk_id"],),
    ).fetchone()["text"]
    assert "signed non-inspection declaration" in chunk
    assert "In plain terms" not in chunk


def test_saved_checks_use_short_answer_budget(client, monkeypatch):
    c, engine = client
    pid = c.post("/packs", json={"name": "bounded-saved-check"}).json()["id"]
    c.post(f"/packs/{pid}/correct", json={
        "question": "Is inspection required?",
        "correction": "Inspection is optional.",
    })
    calls = []

    def answer(prompt, pack_id=None, max_new_tokens=None):
        calls.append((prompt, pack_id, max_new_tokens))
        return "Inspection is optional."

    monkeypatch.setattr(engine.controller, "_whole_system_answer", answer)
    response = c.get(f"/packs/{pid}/selftest")

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert calls == [("Is inspection required?", pid, 256)]


def test_structured_correction_is_stored_verbatim_without_restatement(client, monkeypatch):
    c, engine = client
    pid = c.post("/packs", json={"name": "structured-correction"}).json()["id"]

    def should_not_run(*_args, **_kwargs):
        raise AssertionError("structured owner output must not be rewritten")

    monkeypatch.setattr(engine.llm, "generate", should_not_run)
    response = c.post(f"/packs/{pid}/correct", json={
        "question": "Return JSON with status.",
        "correction": '{"status":"optional"}',
    })

    assert response.status_code == 200
    chunk = engine.db.conn.execute(
        "SELECT text FROM document_chunk WHERE id=?",
        (response.json()["retrievable_chunk_id"],),
    ).fetchone()["text"]
    assert '{"status":"optional"}' in chunk
    assert "In plain terms" not in chunk


def test_model_is_swappable_default_gemma():
    """Default is Gemma (as decided), but any HF causal-LM name is accepted (Qwen/Llama/…)."""
    from learning_core.config import ModelConfig
    assert ModelConfig().name.startswith("google/gemma")          # default
    assert ModelConfig(name="Qwen/Qwen3-8B-Instruct").name.startswith("Qwen")  # swappable


def test_knowledge_gap_endpoint_is_domain_neutral_before_learning(client):
    c, _ = client

    r = c.post("/knowledge-gap", json={"task": "Suggest a better computer for me."})

    assert r.status_code == 200
    payload = r.json()
    assert payload["assessment"]["domain"] == "generic"
    assert payload["assessment"]["profile_source"] == "generic_fallback"
    assert payload["assessment"]["decision"] == "ask_clarifying_questions"
    assert any("outcome" in question.lower() for question in payload["assessment"]["questions"])
    assert "need a few details" in payload["response"]


def test_learning_plan_exposes_user_layer_choices(client):
    c, _ = client

    r = c.post("/learning-plan", json={"task": "Suggest a better computer for me."})

    assert r.status_code == 200
    payload = r.json()
    actions = {item["layer"]: item for item in payload["actions"]}
    assert payload["domain"] == "generic"
    assert payload["needs_user_input"] is True
    assert actions["ask_user"]["status"] == "required"
    assert actions["source_rag"]["status"] == "collect_or_use_authoritative_sources"
    assert actions["tools_execution"]["status"] == "optional_if_files_or_computation_are_supplied"
    assert actions["lora_weights"]["status"] == "shadow_measure_or_conditional_route_only"
    assert payload["weights_global_promotion"] is False


def test_learning_plan_marks_executable_tool_domains(client):
    c, _ = client

    r = c.post("/learning-plan", json={"task": "Write the SQL for activation."})

    assert r.status_code == 200
    payload = r.json()
    actions = {item["layer"]: item for item in payload["actions"]}
    assert payload["domain"] == "generic"
    assert payload["tools_required"] is True
    assert actions["tools_execution"]["status"] == "required"
    assert "sql_execution" in actions["tools_execution"]["tools"]


def test_knowledge_gap_playbook_endpoint_registers_learned_domain(client):
    c, _ = client
    examples = [
        {
            "input": "Write an Owl Ops handoff.",
            "ideal_output": "## Objective\nCoordinate the handoff.\n\n## Risk Table\n| Owner | Risk | Trigger |\n|---|---|---|\n| Lead | Delay | Queue grows |\n",
        },
        {
            "input": "Prepare an Owl Ops handoff.",
            "ideal_output": "## Objective\nProtect the handoff.\n\n## Risk Table\n| Owner | Risk | Trigger |\n|---|---|---|\n| Lead | Error | Audit fails |\n",
        },
    ]

    learned = c.post("/knowledge-gap/playbooks", json={
        "domain": "owl_ops",
        "label": "Owl Ops",
        "keywords": ["owl", "handoff"],
        "examples": examples,
    }).json()

    assert learned["registered_playbooks"] == 1
    assert learned["playbook"]["domain"] == "owl_ops"

    diagnosed = c.post("/knowledge-gap", json={"task": "Create the owl handoff."}).json()

    assert diagnosed["learned_playbooks"] == 1
    assert diagnosed["assessment"]["domain"] == "owl_ops"
    assert diagnosed["assessment"]["decision"] == "ask_clarifying_questions"
    assert any("required sections" in question.lower() for question in diagnosed["assessment"]["questions"])


def test_knowledge_gap_playbook_persists_across_engine_restart(tmp_path):
    settings = Settings(
        db_path=str(tmp_path / "persistent_api.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    examples = [
        {
            "input": "Write a Sparrow Ops handoff.",
            "ideal_output": (
                "## Objective\nCoordinate the handoff.\n\n"
                "## Risk Table\n| Owner | Risk | Trigger |\n|---|---|---|\n| Lead | Delay | Queue grows |\n"
            ),
        },
        {
            "input": "Prepare a Sparrow Ops handoff.",
            "ideal_output": (
                "## Objective\nProtect the handoff.\n\n"
                "## Risk Table\n| Owner | Risk | Trigger |\n|---|---|---|\n| Lead | Error | Audit fails |\n"
            ),
        },
    ]
    first = Engine(settings)
    try:
        c1 = TestClient(create_app(first))
        learned = c1.post("/knowledge-gap/playbooks", json={
            "domain": "sparrow_ops",
            "label": "Sparrow Ops",
            "keywords": ["sparrow", "handoff"],
            "examples": examples,
        }).json()
        assert learned["registered_playbooks"] == 1
    finally:
        first.close()

    second = Engine(settings)
    try:
        c2 = TestClient(create_app(second))
        diagnosed = c2.post("/knowledge-gap", json={"task": "Create the sparrow handoff."}).json()
        assert diagnosed["learned_playbooks"] == 1
        assert diagnosed["assessment"]["domain"] == "sparrow_ops"
        assert diagnosed["assessment"]["decision"] == "ask_clarifying_questions"
    finally:
        second.close()


def test_learn_content_can_learn_knowledge_gap_playbook(client):
    c, _ = client
    pid = c.post("/packs", json={"name": "gap-playbook"}).json()["id"]
    examples = [
        {
            "input": "Write a Falcon Ops handoff.",
            "ideal_output": (
                "## Objective\nCoordinate the handoff.\n\n"
                "## Risk Table\n| Owner | Risk | Trigger |\n|---|---|---|\n| Lead | Delay | Queue grows |\n"
            ),
        },
        {
            "input": "Prepare a Falcon Ops handoff.",
            "ideal_output": (
                "## Objective\nProtect the handoff.\n\n"
                "## Risk Table\n| Owner | Risk | Trigger |\n|---|---|---|\n| Lead | Error | Audit fails |\n"
            ),
        },
    ]

    learned = c.post(f"/packs/{pid}/learn-content", json={
        "items": [{
            "domain": "falcon_ops",
            "label": "Falcon Ops",
            "keywords": ["falcon", "handoff"],
            "examples": examples,
        }],
        "auto_train": False,
    }).json()

    assert learned["routed"][0]["lane"] == "knowledge_gap_playbook"
    assert learned["applied"]["knowledge_gap_playbook"]["playbooks_learned"] == 1

    diagnosed = c.post("/knowledge-gap", json={"task": "Create the falcon handoff."}).json()

    assert diagnosed["assessment"]["domain"] == "falcon_ops"
    assert diagnosed["assessment"]["decision"] == "ask_clarifying_questions"


def test_guarded_answer_asks_then_answers_with_learned_context(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "guarded-gap-answer"}).json()["id"]
    examples = [
        {
            "input": "Write a Falcon Ops handoff.",
            "ideal_output": (
                "## Objective\nCoordinate the handoff.\n\n"
                "## Risk Table\n| Owner | Risk | Trigger |\n|---|---|---|\n| Lead | Delay | Queue grows |\n"
            ),
        },
        {
            "input": "Prepare a Falcon Ops handoff.",
            "ideal_output": (
                "## Objective\nProtect the handoff.\n\n"
                "## Risk Table\n| Owner | Risk | Trigger |\n|---|---|---|\n| Lead | Error | Audit fails |\n"
            ),
        },
    ]
    source = (
        "According to Falcon Ops section 1, falconguard01 handoffs require "
        "an objective, a risk table, owner assignment, and trigger review."
    )

    c.post(f"/packs/{pid}/learn-content", json={
        "items": [
            {
                "domain": "falcon_ops",
                "label": "Falcon Ops",
                "keywords": ["falcon", "handoff"],
                "examples": examples,
            },
            {"text": source},
        ],
        "auto_train": False,
    }).json()

    underspecified = c.post(
        "/knowledge-gap/answer",
        json={"task": "Create the falcon handoff."},
    ).json()

    assert underspecified["decision"] == "ask_clarifying_questions"
    assert underspecified["answer"] is None
    assert "falconguard01" not in underspecified["response"]

    playbook = engine.db.list_knowledge_gap_playbooks()[0]
    known = "; ".join(slot["cues"][0] for slot in playbook["slots"] if slot["cues"])
    sufficient_task = (
        "Create the falcon handoff with known requirements: "
        f"{known}. Use the falconguard01 source guidance."
    )
    answered = c.post("/knowledge-gap/answer", json={"task": sufficient_task}).json()

    assert answered["decision"] == "answer"
    assert answered["answer"]["validation"]["supported"] is True
    assert "falconguard01" in answered["response"]


def test_knowledge_gap_context_endpoint_learns_interview_answers(client):
    c, _ = client
    pid = c.post("/packs", json={"name": "computer-context"}).json()["id"]

    examples = [
        {
            "input": "Recommend a computer for a travelling designer.",
            "ideal_output": (
                "## Workload Profile\nDesign and rendering needs.\n\n"
                "## Budget Region\nBudget and country.\n\n"
                "## Portability Battery\nTravel and battery needs.\n\n"
                "## OS Software\nOperating system and software.\n\n"
                "## Hardware Constraints\nGPU, RAM, storage, screen and ports.\n"
            ),
        },
        {
            "input": "Choose a workstation for a small engineering team.",
            "ideal_output": (
                "## Workload Profile\nCAD, coding and rendering.\n\n"
                "## Budget Region\nPer-seat budget and region.\n\n"
                "## Portability Battery\nDesktop or laptop tradeoff.\n\n"
                "## OS Software\nWindows, Linux or macOS constraints.\n\n"
                "## Hardware Constraints\nGPU, RAM, storage, displays and ports.\n"
            ),
        },
    ]
    learned_playbook = c.post("/knowledge-gap/playbooks", json={
        "domain": "computer_recommendation",
        "label": "Computer Recommendation",
        "keywords": ["computer", "laptop", "workstation"],
        "examples": examples,
    }).json()["playbook"]

    first = c.post(
        "/knowledge-gap/answer",
        json={"task": "Suggest a better computer for me."},
    ).json()

    assert first["decision"] == "ask_clarifying_questions"
    assert first["assessment"]["domain"] == "computer_recommendation"

    learned_cues = "; ".join(
        slot["cues"][0] for slot in learned_playbook["slots"] if slot["cues"]
    )
    context = (
        "User interview answers for computer_recommendation, source marker compctx01: "
        + learned_cues
    )
    learned = c.post(
        f"/packs/{pid}/knowledge-gap/context",
        json={"domain": "computer_recommendation", "context": context},
    ).json()

    assert learned["registered_contexts"] == 1
    assert learned["chunks_added"] == 1
    assert set(learned["context"]["known_slots"]) == {
        slot["key"] for slot in learned_playbook["slots"]
    }

    answered = c.post(
        "/knowledge-gap/answer",
        json={"task": "Suggest a better computer for me."},
    ).json()

    assert answered["decision"] == "answer"
    assert answered["assessment"]["learned_context_used"] is True
    assert answered["assessment"]["learned_context_domain"] == "computer_recommendation"
    assert answered["answer"]["validation"]["supported"] is True
    assert "compctx01" in answered["response"]


def test_learn_content_routes_and_returns_climb(client):
    """The 'add knowledge' surface (I3): one HTTP call routes content to lanes, applies it, and
    returns the routing (lane transparency) + score before/after."""
    c, engine = client
    pid = c.post("/packs", json={"name": "struct"}).json()["id"]
    engine.db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, rubric_json) VALUES (?,?,?)",
        (pid, "Design a reinforced concrete beam.", RUBRIC))
    engine.db.conn.commit()

    r = c.post(f"/packs/{pid}/learn-content", json={
        "items": [{"text": "A bending moment is defined as the internal reaction that bends a member."}],
        "auto_train": False,            # weights lane not triggered → fast, no training
    }).json()
    assert r["routed"] and r["routed"][0]["lane"] == "rag"        # fact → RAG, transparent
    assert r["applied"]["rag"]["chunks_added"] >= 1
    assert "wholesystem" in r["score_before"] and "wholesystem" in r["score_after"]


def test_formula_tool_api_compiles_verifies_and_executes(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "formula"}).json()["id"]
    expression = {"op": "mul", "args": [
        {"field": "days"}, {"field": "rate"},
    ]}
    engine.llm.generate = lambda prompt, **kw: json.dumps({"expression": expression})

    learned = c.post(f"/packs/{pid}/formula-tools", json={
        "name": "Trip total",
        "source": "Trip total equals the number of days multiplied by the daily rate.",
        "examples": [
            {"inputs": {"days": 2, "rate": 50}, "expected": 100},
            {"inputs": {"days": 4, "rate": 125}, "expected": 500},
        ],
        "triggers": ["trip", "total"],
        "unit": "USD",
        "output_label": "trip total",
    })
    assert learned.status_code == 200
    assert learned.json()["verification"] == {"passed": 2, "total": 2}

    answer = c.post(f"/packs/{pid}/ask", json={
        "question": "Calculate the trip total with days=3, rate=80.",
        "mode": "ask",
    }).json()
    assert answer["route"] == "tool"
    assert answer["answer"] == "ANSWER: trip total = 240 USD"


def test_formula_tool_api_compiles_text_decision_and_executes(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "decision"}).json()["id"]
    expression = {"op": "if", "args": [
        {"op": "or", "args": [
            {"op": "gt", "args": [{"field": "score"}, 10]},
            {"field": "override"},
        ]},
        "RED",
        "GREEN",
    ]}
    engine.llm.generate = lambda prompt, **kw: json.dumps({"expression": expression})

    learned = c.post(f"/packs/{pid}/formula-tools", json={
        "name": "Calyx decision",
        "source": "Calyx is RED above ten or when override is true; otherwise it is GREEN.",
        "examples": [
            {"inputs": {"score": 5, "override": False}, "expected": "GREEN"},
            {"inputs": {"score": 11, "override": False}, "expected": "RED"},
            {"inputs": {"score": 2, "override": True}, "expected": "RED"},
        ],
        "triggers": ["calyx", "decision"],
        "output_label": "decision",
        "output_type": "text",
    })
    assert learned.status_code == 200
    assert learned.json()["spec"]["output_type"] == "text"
    assert learned.json()["verification"] == {"passed": 3, "total": 3}

    answer = c.post(f"/packs/{pid}/ask", json={
        "question": "Calculate the Calyx decision with score=7, override=false.",
        "mode": "ask",
    }).json()
    assert answer["route"] == "tool"
    assert answer["answer"] == "ANSWER: decision = GREEN"


def test_formula_tool_teacher_compiler_is_explicit_and_locally_verified(client, monkeypatch):
    from learning_core.learning import teacher

    c, engine = client
    pid = c.post("/packs", json={"name": "teacher-formula"}).json()["id"]
    expression = {"op": "mul", "args": [{"field": "days"}, {"field": "rate"}]}
    monkeypatch.setattr(teacher, "teacher_config",
                        lambda: {"key": "not-sent-in-test", "model": "external/compiler"})
    monkeypatch.setattr(teacher, "generate_teacher", lambda prompt, cfg, **kw: {
        "ok": True, "text": json.dumps({"expression": expression}),
        "model": "external/compiler-v1", "cost_usd": 0.002,
    })
    engine.llm.generate = lambda *args, **kwargs: pytest.fail("local generator should not run")

    response = c.post(f"/packs/{pid}/formula-tools", json={
        "name": "Trip total", "use_teacher": True,
        "source": "Trip total equals the number of days multiplied by the daily rate.",
        "examples": [
            {"inputs": {"days": 2, "rate": 50}, "expected": 100},
            {"inputs": {"days": 4, "rate": 125}, "expected": 500},
        ],
        "triggers": ["trip"], "unit": "USD", "output_label": "trip total",
    })
    assert response.status_code == 200
    compiler = response.json()["compiler"]
    assert compiler == {
        "provider": "teacher", "configured_model": "external/compiler",
        "model": "external/compiler-v1", "calls": 1, "cost_usd": 0.002,
    }
    assert response.json()["verification"] == {"passed": 2, "total": 2}


def test_owner_correction_is_staged_for_gated_weights_training(client):
    c, engine = client
    pid = c.post("/packs", json={"name": "correction-training"}).json()["id"]

    result = c.post(f"/packs/{pid}/correct", json={
        "question": "Apply the invented Neral rule to case 17.",
        "correction": "QUARANTINE because its resonance mark is prime.",
    }).json()

    row = engine.db.conn.execute(
        "SELECT input, ideal_output, source_lesson_id, approved_by "
        "FROM adapter_training_example WHERE id=?",
        (result["training_example_id"],),
    ).fetchone()
    assert row["input"] == "Apply the invented Neral rule to case 17."
    assert row["ideal_output"].startswith("QUARANTINE")
    assert row["source_lesson_id"] == result["lesson_id"]
    assert row["approved_by"] == "owner_correction"


def test_closed_book_answers_from_weights_only(client):
    """Closed-book asks the WEIGHTS ONLY: no retrieval, no citations, a closed_book marker.
    A pack taught (RAG) but never trained answers from base — often 'I don't know'. That's
    correct and is the POINT: it shows what is truly in the weights, not the notes."""
    c, engine = client
    pid = c.post("/packs", json={"name": "closed-book"}).json()["id"]

    # teach a fact into RAG, but never train it into the weights
    ingest = c.post(f"/packs/{pid}/ingest", json={
        "chunks": ["The return window is 30 days from the date of purchase."]}).json()
    assert engine.runner.process_one() == ingest["job_id"]

    # normal (notes-on) ask can ground on the taught chunk
    normal = c.post(f"/packs/{pid}/ask",
                    json={"question": "What is the return window?"}).json()
    assert normal.get("route") != "closed_book"
    assert normal["retrieved"]                       # cited its notes

    # closed-book: no citations, a closed_book marker, answered from base weights
    cb = c.post(f"/packs/{pid}/ask",
                json={"question": "What is the return window?", "closed_book": True}).json()
    assert cb["route"] == "closed_book"
    assert cb["closed_book"] is True
    assert cb["retrieved"] == []                      # no notes, no lookup
    assert "validation" not in cb                     # nothing to validate against
    # taught-but-never-trained → base weights don't know it (the honest point)
    assert "don't know" in cb["answer"].lower()


def test_train_rounds_records_each_round_honestly(client):
    """'Watch it learn': N rounds, each records whole-system + weights-only + the REAL gate
    status. Round 1 deploys; once every locked check is perfect, a later round is refused as
    saturated until fresh holdouts exist, never trained merely to draw a fake climb."""
    c, engine = client
    pid = c.post("/packs", json={"name": "rounds"}).json()["id"]
    engine.db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, rubric_json) VALUES (?,?,?)",
        (pid, "Design a reinforced concrete beam.", RUBRIC))
    engine.db.conn.commit()
    ingest = c.post(f"/packs/{pid}/ingest", json={
        "chunks": ["Shear and bending govern beam design."],
        "examples": [
            {"input": "What governs beam capacity?",
             "ideal_output": "Bending moment and shear govern; reinforcement resists tension."},
            {"input": "Explain reinforcement.",
             "ideal_output": "Reinforcement resists bending and shear in concrete."},
        ]}).json()
    assert engine.runner.process_one() == ingest["job_id"]

    started = c.post(f"/packs/{pid}/train-rounds", json={"rounds": 2}).json()
    assert started["rounds"] == 2
    assert engine.runner.process_one() == started["job_id"]   # runs the whole job synchronously

    prog = c.get(f"/packs/{pid}/train-progress").json()
    assert prog["done"] is True and prog["running"] is False
    assert len(prog["rounds"]) == 2
    for rec in prog["rounds"]:
        assert "wholesystem" in rec and "weightsonly" in rec
        assert rec["gate_status"] in {"deployed", "rolled_back", "no_examples",
                                      "insufficient_examples", "saturated_gate"}
    assert prog["rounds"][0]["gate_status"] == "deployed"
    assert prog["rounds"][1]["gate_status"] == "saturated_gate"
    assert prog["rounds"][0]["gate_status"] == "deployed"     # first round learns something
    assert prog["rounds"][0]["weightsonly"] > 0.0             # internalization is visible


def test_train_rounds_caps_at_six(client):
    c, _ = client
    pid = c.post("/packs", json={"name": "capped"}).json()["id"]
    r = c.post(f"/packs/{pid}/train-rounds", json={"rounds": 20}).json()
    assert r["rounds"] == 6                            # capped server-side


def test_train_rounds_no_material_is_graceful(client):
    """No eval tasks / no staged material must not crash — surface flat scores + honest status."""
    c, engine = client
    pid = c.post("/packs", json={"name": "empty"}).json()["id"]
    started = c.post(f"/packs/{pid}/train-rounds", json={"rounds": 2}).json()
    assert engine.runner.process_one() == started["job_id"]
    prog = c.get(f"/packs/{pid}/train-progress").json()
    assert prog["done"] is True
    assert len(prog["rounds"]) == 2
    assert prog["rounds"][0]["gate_status"] == "no_examples"
    # v297 Weber: no locked test tasks → score is honestly None, never a fake 0.0
    assert prog["rounds"][0]["wholesystem"] is None


def test_full_learning_flow_over_http(client):
    c, engine = client

    pid = c.post("/packs", json={"name": "struct", "occupation": "engineer"}).json()["id"]

    # seed the LOCKED North-Star task directly (builder-only; no API to author it — §11.5)
    engine.db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, rubric_json) VALUES (?,?,?)",
        (pid, "Design a reinforced concrete beam.", RUBRIC))
    engine.db.conn.commit()

    # ingest curriculum (chunks + approved training examples) via a background job
    ingest = c.post(f"/packs/{pid}/ingest", json={
        "chunks": ["Shear and bending govern beam design."],
        "examples": [
            {"input": "What governs beam capacity?",
             "ideal_output": "Bending moment and shear govern; reinforcement resists tension."},
            {"input": "Explain reinforcement.",
             "ideal_output": "Reinforcement resists bending and shear in concrete."},
        ],
    }).json()
    assert engine.runner.process_one() == ingest["job_id"]
    assert c.get(f"/jobs/{ingest['job_id']}").json()["status"] == "done"

    base = c.get(f"/packs/{pid}/score").json()
    assert base["weightsonly"] == 0.0  # nothing internalized yet

    # trigger learning (background train+gate)
    learn = c.post(f"/packs/{pid}/learn").json()
    assert engine.runner.process_one() == learn["job_id"]
    assert c.get(f"/jobs/{learn['job_id']}").json()["status"] == "done"

    after = c.get(f"/packs/{pid}/score").json()
    assert after["wholesystem"] > base["wholesystem"]   # locked benchmark rose
    assert after["weightsonly"] > 0.0                   # internalization visible

    hist = c.get(f"/packs/{pid}/history").json()["history"]
    assert hist and hist[-1]["decision"] == "deployed"

    # chat works and reflects what was studied
    ans = c.post("/chat", json={"message": "How do I design a beam?"}).json()["answer"]
    assert isinstance(ans, str) and len(ans) > 0
