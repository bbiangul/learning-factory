"""The P0 capstone (PRD §6.5, §12): the locked GDPval score rises when the model studies
the curriculum — WITHOUT training on the benchmark — and the gate deploys/rolls back."""
import pytest

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.db import Database
from learning_core.llm.embedder import StubEmbedder
from learning_core.llm.gateway import StubLLM
from learning_core.learning.controller import (SelfImprovementController,
                                                balance_incremental_tool_trajectory_action_rows,
                                                balance_tool_trajectory_action_rows,
                                                next_adapter_name,
                                                select_fresh_balanced_rows,
                                                select_incremental_rows)
from learning_core.learning.evaluator import score_tool_trajectory_response

DIM = 64

# Domain = structural engineering. Rubric keywords are domain terms the curriculum teaches,
# but the GDPval PROMPTS are never used as training inputs (anti-leak, PRD §11.5).
RUBRIC_KWS = ["shear", "bending", "moment", "reinforcement"]


def test_next_adapter_name_never_reuses_failed_artifact_directory(tmp_path):
    (tmp_path / "pack1-adapter8").mkdir()
    assert next_adapter_name(tmp_path, pack_id=1, registered_count=7) == (
        "pack1-adapter9"
    )


def test_incremental_rows_are_unseen_plus_even_lineage_replay():
    rows = [{"id": value} for value in range(1, 11)]
    selected, new_rows, replay_rows = select_incremental_rows(
        rows, set(range(1, 9)), replay_count=3,
    )
    assert [row["id"] for row in new_rows] == [9, 10]
    assert [row["id"] for row in replay_rows] == [1, 5, 8]
    assert [row["id"] for row in selected] == [1, 5, 8, 9, 10]


def test_incremental_replay_preserves_tool_conversation_states():
    tools = '[{"type":"function","function":{"name":"opaque"}}]'

    def row(row_id, state):
        messages = [{"role": "user", "content": f"opaque-{row_id}"}]
        offered_tools = tools
        if state == "plain":
            messages.append({"role": "assistant", "content": "opaque"})
            offered_tools = "[]"
        elif state == "initial":
            messages.append({"role": "assistant", "tool_calls": [{}]})
        elif state == "continuation":
            messages.extend([
                {"role": "assistant", "tool_calls": [{}]},
                {"role": "tool", "content": "opaque-result"},
                {"role": "assistant", "tool_calls": [{}]},
            ])
        else:
            messages.append({"role": "assistant", "content": "opaque-final"})
        return {
            "id": row_id,
            "messages_json": __import__("json").dumps(messages),
            "tools_json": offered_tools,
        }

    rows = (
        [row(value, "plain") for value in range(1, 5)]
        + [row(value, "initial") for value in range(5, 7)]
        + [row(value, "continuation") for value in range(7, 9)]
        + [row(value, "final") for value in range(9, 13)]
        + [row(13, "final")]
    )
    selected, new_rows, replay_rows = select_incremental_rows(
        rows, set(range(1, 13)), replay_count=6,
    )

    assert [item["id"] for item in new_rows] == [13]
    assert [item["id"] for item in replay_rows] == [1, 4, 5, 7, 9, 12]
    assert [item["id"] for item in selected] == [1, 4, 5, 7, 9, 12, 13]


def test_incremental_rows_can_replay_complete_accepted_lineage():
    rows = [{"id": value} for value in range(1, 8)]
    selected, new_rows, replay_rows = select_incremental_rows(
        rows, set(range(1, 6)), replay_count=-1, max_new_examples=1,
    )
    assert [row["id"] for row in new_rows] == [6]
    assert [row["id"] for row in replay_rows] == [1, 2, 3, 4, 5]
    assert [row["id"] for row in selected] == [1, 2, 3, 4, 5, 6]


def test_fresh_seed_is_bounded_and_balanced_across_tool_states():
    tools = '[{"type":"function","function":{"name":"opaque"}}]'

    def rows(kind, count, start):
        result = []
        for offset in range(count):
            row_id = start + offset
            messages = [{"role": "user", "content": f"opaque-{row_id}"}]
            offered_tools = tools
            if kind == "plain":
                messages.append({"role": "assistant", "content": "opaque"})
                offered_tools = "[]"
            elif kind == "initial":
                messages.append({"role": "assistant", "tool_calls": [{}]})
            elif kind == "continuation":
                messages.extend([
                    {"role": "assistant", "tool_calls": [{}]},
                    {"role": "tool", "content": "opaque-result"},
                    {"role": "assistant", "tool_calls": [{}]},
                ])
            else:
                messages.append({"role": "assistant", "content": "opaque-final"})
            result.append({
                "id": row_id,
                "kind": kind,
                "messages_json": __import__("json").dumps(messages),
                "tools_json": offered_tools,
            })
        return result

    corpus = (
        rows("plain", 70, 1)
        + rows("initial", 8, 71)
        + rows("continuation", 44, 79)
        + rows("final", 25, 123)
    )
    selected = select_fresh_balanced_rows(corpus, max_examples=64)

    assert len(selected) == 64
    assert {kind: sum(row["kind"] == kind for row in selected) for kind in (
        "plain", "initial", "continuation", "final",
    )} == {"plain": 30, "initial": 8, "continuation": 9, "final": 17}
    assert [row["id"] for row in selected] == sorted(row["id"] for row in selected)


def test_tool_trajectory_action_balance_is_structural_and_deterministic():
    tools = '[{"type":"function","function":{"name":"search"}}]'

    def row(row_id, target, offered_tools=tools):
        return {
            "id": row_id,
            "messages_json": __import__("json").dumps([
                {"role": "user", "content": f"opaque-{row_id}"},
                {"role": "assistant", **target},
            ]),
            "tools_json": offered_tools,
        }

    rows = [
        row(1, {"tool_calls": [{"function": {"name": "search"}}]}),
        row(2, {"tool_calls": [{"function": {"name": "search"}}]}),
        row(3, {"tool_calls": [{"function": {"name": "read"}}]}),
        row(4, {"content": "opaque final"}),
        row(5, {"content": "plain chat"}, offered_tools="[]"),
    ]
    balanced, copies = balance_tool_trajectory_action_rows(rows)
    assert [item["id"] for item in copies] == [4, 4]
    assert [item["id"] for item in balanced] == [1, 2, 3, 4, 5, 4, 4]


def test_incremental_action_balance_protects_new_cohort_before_global_batch():
    tools = '[{"type":"function","function":{"name":"search"}}]'

    def row(row_id, calls):
        target = {"tool_calls": [{"function": {"name": "search"}}]} \
            if calls else {"content": "opaque final"}
        return {
            "id": row_id,
            "messages_json": __import__("json").dumps([
                {"role": "user", "content": f"opaque-{row_id}"},
                {"role": "assistant", **target},
            ]),
            "tools_json": tools,
        }

    replay = [row(1, True), row(2, False)]
    new = [row(3, True), row(4, True), row(5, True), row(6, False)]
    balanced, new_copies, global_copies = (
        balance_incremental_tool_trajectory_action_rows(replay, new)
    )

    assert [item["id"] for item in new_copies] == [6, 6]
    assert global_copies == []
    assert [item["id"] for item in balanced] == [1, 2, 3, 4, 5, 6, 6, 6]


def test_incremental_global_balance_prefers_new_minority_action():
    tools = '[{"type":"function","function":{"name":"opaque_tool"}}]'

    def row(row_id, calls):
        target = {"tool_calls": [{"function": {"name": "opaque_tool"}}]} \
            if calls else {"content": "opaque final"}
        return {
            "id": row_id,
            "messages_json": __import__("json").dumps([
                {"role": "user", "content": f"opaque-{row_id}"},
                {"role": "assistant", **target},
            ]),
            "tools_json": tools,
        }

    # Replay already has both actions, but tool calls dominate. The single new
    # verified final answer must receive the balancing repetitions; otherwise
    # old replay answers can consume the whole balancing budget.
    replay = [
        row(1, True), row(2, True), row(3, True), row(4, True),
        row(5, True), row(6, True), row(7, True), row(8, False),
    ]
    new = [row(177, False)]
    balanced, new_copies, global_copies = (
        balance_incremental_tool_trajectory_action_rows(replay, new)
    )

    assert [item["id"] for item in new_copies] == [177] * 5
    assert global_copies == []
    assert [item["id"] for item in balanced].count(177) == 6
    assert len(balanced) == 14


def test_incremental_global_balance_spreads_champion_tool_replay():
    tools = '[{"type":"function","function":{"name":"opaque_tool"}}]'

    def row(row_id, stage):
        messages = [{"role": "user", "content": f"opaque-{row_id}"}]
        if stage == "continuation":
            messages.extend([
                {"role": "assistant", "tool_calls": [
                    {"function": {"name": "opaque_tool"}},
                ]},
                {"role": "tool", "content": "opaque-result"},
            ])
        target = (
            {"tool_calls": [{"function": {"name": "opaque_tool"}}]}
            if stage in {"initial", "continuation"}
            else {"content": "opaque final"}
        )
        messages.append({"role": "assistant", **target})
        return {
            "id": row_id,
            "messages_json": __import__("json").dumps(messages),
            "tools_json": tools,
        }

    replay = [row(1, "initial"), row(2, "final")]
    new = [row(value, "final") for value in range(10, 14)]
    champion_pool = [
        row(1, "initial"), row(3, "continuation"),
        row(4, "initial"), row(5, "continuation"), row(2, "final"),
    ]

    balanced, new_copies, global_copies = (
        balance_incremental_tool_trajectory_action_rows(
            replay, new, replay_pool=champion_pool,
        )
    )

    assert new_copies == []
    assert [item["id"] for item in global_copies] == [1, 3, 4, 5]
    assert [item["id"] for item in balanced[-4:]] == [1, 3, 4, 5]


def test_incremental_balance_protects_initial_and_continuation_tool_states():
    tools = '[{"type":"function","function":{"name":"opaque_tool"}}]'

    def row(row_id, action):
        messages = [{"role": "user", "content": f"opaque-{row_id}"}]
        if action == "continuation":
            messages.extend([
                {"role": "assistant", "tool_calls": [{
                    "function": {"name": "opaque_index"},
                }]},
                {"role": "tool", "content": "opaque-result"},
            ])
        target = (
            {"role": "assistant", "content": "opaque-final"}
            if action == "final" else
            {"role": "assistant", "tool_calls": [{
                "function": {"name": "opaque_target"},
            }]}
        )
        messages.append(target)
        return {
            "id": row_id,
            "messages_json": __import__("json").dumps(messages),
            "tools_json": tools,
        }

    replay = [row(1, "initial"), row(2, "final")]
    new = [
        row(3, "initial"), row(4, "initial"),
        row(5, "continuation"), row(6, "continuation"),
        row(7, "continuation"),
        row(8, "final"), row(9, "final"), row(10, "final"),
    ]
    balanced, new_copies, global_copies = (
        balance_incremental_tool_trajectory_action_rows(replay, new)
    )

    assert [item["id"] for item in new_copies] == [3, 8, 9, 10]
    assert global_copies == []
    assert [item["id"] for item in balanced] == [
        1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 3, 8, 9, 10,
    ]


def test_incremental_rows_bound_unseen_without_losing_deferred_examples():
    rows = [{"id": value} for value in range(1, 13)]
    selected, new_rows, replay_rows = select_incremental_rows(
        rows, set(range(1, 7)), replay_count=3, max_new_examples=2,
    )
    assert [row["id"] for row in new_rows] == [7, 8]
    assert [row["id"] for row in replay_rows] == [1, 3, 6]
    assert [row["id"] for row in selected] == [1, 3, 6, 7, 8]


def test_incremental_rows_rotate_least_attempted_and_sample_ties_evenly():
    rows = [{"id": value} for value in range(1, 13)]
    selected, new_rows, replay_rows = select_incremental_rows(
        rows, set(range(1, 5)), replay_count=2, max_new_examples=3,
        attempt_counts={5: 3, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: 1},
    )
    assert [row["id"] for row in new_rows] == [6, 9, 12]
    assert [row["id"] for row in replay_rows] == [1, 4]
    assert [row["id"] for row in selected] == [1, 4, 6, 9, 12]


def test_incremental_retry_prioritizes_latest_rejected_tied_cohort_once():
    rows = [{"id": value} for value in range(1, 21)]
    champion = set(range(1, 5))
    attempts = {value: 1 for value in range(5, 21)}

    _, new_rows, _ = select_incremental_rows(
        rows, champion, replay_count=0, max_new_examples=4,
        attempt_counts=attempts, retry_priority_ids={17, 18, 19, 20},
    )
    assert [row["id"] for row in new_rows] == [17, 18, 19, 20]

    # A second rejection lifts only that cohort above untouched pending rows,
    # so normal least-attempted rotation wins despite the retry hint.
    attempts.update({value: 2 for value in range(17, 21)})
    _, new_rows, _ = select_incremental_rows(
        rows, champion, replay_count=0, max_new_examples=4,
        attempt_counts=attempts, retry_priority_ids={17, 18, 19, 20},
    )
    assert [row["id"] for row in new_rows] == [5, 9, 12, 16]


def test_native_tool_trajectory_score_is_structural():
    target = {"role": "assistant", "tool_calls": [{"type": "function", "function": {
        "name": "read_lines",
        "arguments": '{"doc_id":"draft-B","start_line":410,"end_line":438}',
    }}]}
    exact = {"content": "", "tool_calls": [{"type": "function", "function": {
        "name": "read_lines",
        "arguments": {"doc_id": "draft-B", "start_line": 410, "end_line": 438},
    }}]}
    wrong_args = {"content": "read_lines draft-B 410 438", "tool_calls": [{
        "type": "function", "function": {
            "name": "read_lines", "arguments": '{"file":"draft-B","start":410,"end":438}',
        },
    }]}
    assert score_tool_trajectory_response(exact, target) == 1.0
    assert score_tool_trajectory_response(wrong_args, target) == 0.5
    assert score_tool_trajectory_response({"content": "read_lines draft-B 410 438"}, target) == 0.0


def test_native_final_json_trajectory_accepts_cosmetic_markdown_fences():
    target = {"role": "assistant", "content": (
        '{"event_id":"evt-8","value":6.42,"verified":true}'
    )}
    closed_fence = {"content": (
        '```json\n{"event_id":"evt-8","value":6.42,"verified":true}\n```'
    )}
    open_fence_stopped_after_json = {"content": (
        '```json\n{"event_id":"evt-8","value":6.42,"verified":true}'
    )}
    wrong_value = {"content": (
        '```json\n{"event_id":"evt-8","value":6.41,"verified":true}\n```'
    )}

    assert score_tool_trajectory_response(closed_fence, target) == 1.0
    assert score_tool_trajectory_response(open_fence_stopped_after_json, target) == 1.0
    assert score_tool_trajectory_response(wrong_value, target) == 2 / 3


@pytest.fixture
def setup(tmp_path):
    db = Database(tmp_path / "t.db", embed_dim=DIM)
    emb = StubEmbedder(dim=DIM)
    llm = StubLLM()
    settings = Settings(
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    pack = db.create_domain_pack("structural-eng", occupation="structural engineer")

    # LOCKED North-Star task (NOT in the training set)
    db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, rubric_json) "
        "VALUES (?,?,?,?)",
        (pack, "Design a reinforced concrete beam for the given span.", "",
         '{"keywords": %s}' % str(RUBRIC_KWS).replace("'", '"')),
    )
    # Curriculum chunks (for whole-system retrieval) — partial keyword coverage
    db.add_chunk(text="Shear and bending govern beam design.",
                 embedding=emb.embed(["shear bending beam"])[0], domain_pack_id=pack)
    # Approved training examples distilled from the curriculum (teach the vocabulary)
    examples = [
        ("What governs beam capacity?",
         "Bending moment and shear force govern; reinforcement resists tension."),
        ("Explain reinforcement in concrete.",
         "Steel reinforcement resists bending and shear in reinforced concrete."),
    ]
    for inp, out in examples:
        db.conn.execute(
            "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, approved_by) "
            "VALUES (?,?,?, 'user')", (pack, inp, out))
    db.conn.commit()

    ctrl = SelfImprovementController(db, llm, emb, settings)
    yield db, llm, ctrl, pack
    db.close()


def test_baseline_is_weak_and_uninternalized(setup):
    db, llm, ctrl, pack = setup
    base = ctrl.measure(pack)
    # weights-only ~0: base model hasn't internalized anything
    assert base["weightsonly"] == 0.0
    # whole-system > weights-only: retrieval scaffolding alone gives some signal (the gap)
    assert base["wholesystem"] > base["weightsonly"]


def test_source_free_gate_reuses_identical_greedy_lane_and_stays_pack_scoped(tmp_path):
    db = Database(tmp_path / "source-free.db", embed_dim=DIM)
    emb = StubEmbedder(dim=DIM)
    llm = StubLLM()
    settings = Settings(
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
        adapter=AdapterConfig(registry_dir=str(tmp_path / "adapters")),
    )
    pack = db.create_domain_pack("source-free")
    other = db.create_domain_pack("other-tenant")
    db.add_chunk(text="private material from another tenant",
                 embedding=emb.embed(["private material"])[0], domain_pack_id=other)
    db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id,prompt,reference_deliverable,rubric_json) "
        "VALUES (?,?,?,?)", (pack, "Return ALPHA.", "", '{"keywords":["alpha"]}'),
    )
    db.conn.commit()
    calls = {"n": 0}
    original = llm.generate

    def counted(prompt, **kwargs):
        calls["n"] += 1
        return original(prompt, **kwargs)

    llm.generate = counted
    ctrl = SelfImprovementController(db, llm, emb, settings)
    measured = ctrl.measure(pack)
    assert calls["n"] == 1
    assert measured["wholesystem"] == measured["weightsonly"]
    detailed = ctrl._measure_detailed(pack)
    assert calls["n"] == 2
    assert detailed["wholesystem_tasks"] == detailed["weightsonly_tasks"]
    db.close()


def test_studying_raises_the_locked_benchmark_and_deploys(setup):
    db, llm, ctrl, pack = setup
    base = ctrl.measure(pack)
    result = ctrl.train_and_gate(pack)

    assert result["status"] == "deployed"
    # the LOCKED North-Star went up
    assert result["candidate"]["wholesystem"] > base["wholesystem"]
    # internalization is real: weights-only rose from 0
    assert result["candidate"]["weightsonly"] > base["weightsonly"]
    assert result["candidate"]["weightsonly"] > 0.0
    # an adapter is now champion
    champ = db.conn.execute("SELECT status FROM adapter WHERE id=?",
                            (result["adapter_id"],)).fetchone()
    assert champ["status"] == "champion"
    # score history recorded for the UI
    hist = db.conn.execute("SELECT score_history_json FROM domain_pack WHERE id=?",
                           (pack,)).fetchone()["score_history_json"]
    assert "deployed" in hist


def test_saturated_gate_refuses_unmeasurable_retraining(setup):
    db, llm, ctrl, pack = setup
    ctrl.train_and_gate(pack)              # first run deploys, score saturates at 1.0
    champ_before = llm.active_adapter
    adapters_before = db.conn.execute("SELECT COUNT(*) c FROM adapter").fetchone()["c"]
    result = ctrl.train_and_gate(pack)
    assert result["status"] == "saturated_gate"
    assert result["requires_new_holdout"] is True
    assert result["gate_tasks"] == 1
    # No unpromotable candidate is trained or registered.
    assert llm.active_adapter == champ_before
    assert db.conn.execute("SELECT COUNT(*) c FROM adapter").fetchone()["c"] == adapters_before


def test_general_retention_regression_vetoes_domain_improvement(setup):
    db, llm, ctrl, pack = setup

    def retention():
        passed = llm.active_adapter is None
        return {"n": 1, "passed": int(passed), "rows": [{
            "id": 1, "prompt": "general invariant", "expected": "OK",
            "answer": "OK" if passed else "BROKEN", "passed": passed,
        }]}

    ctrl._retention_quality = retention
    result = ctrl.train_and_gate(pack)
    assert result["candidate"]["wholesystem"] > result["baseline"]["wholesystem"]
    assert result["status"] == "rolled_back"
    assert result["retention_guard"]["regressions"]


def test_weights_only_regression_vetoes_retrieval_assisted_gain(setup):
    db, _llm, ctrl, pack = setup
    baseline_detail = {
        "wholesystem": 0.4, "weightsonly": 0.4,
        "wholesystem_tasks": [{"task_id": 1, "score": 0.4}],
        "weightsonly_tasks": [{"task_id": 1, "score": 0.4}],
    }
    candidate_detail = {
        "wholesystem": 0.8, "weightsonly": 0.2,
        "wholesystem_tasks": [{"task_id": 1, "score": 0.8}],
        "weightsonly_tasks": [{"task_id": 1, "score": 0.2}],
    }
    measurements = iter((baseline_detail, candidate_detail))
    ctrl._measure_detailed = lambda _pack: next(measurements)
    ctrl._inner_passed = lambda _pack: {"passed": 1}
    ctrl._retention_quality = lambda: {"passed": 1, "rows": [{
        "prompt": "general", "expected": "ok", "answer": "ok", "passed": True,
    }]}
    result = ctrl.train_and_gate(pack)
    assert result["north_star_up"] is True
    assert result["no_weights_regression"] is False
    assert result["status"] == "rolled_back"


def test_catastrophic_matched_task_loss_vetoes_aggregate_gain(setup):
    db, _llm, ctrl, pack = setup
    baseline_detail = {
        "wholesystem": 0.2, "weightsonly": 0.2,
        "wholesystem_tasks": [
            {"task_id": 1, "score": 1.0},
            {"task_id": 2, "score": 0.0},
            {"task_id": 3, "score": 0.0},
            {"task_id": 4, "score": 0.0},
            {"task_id": 5, "score": 0.0},
        ],
        "weightsonly_tasks": [
            {"task_id": 1, "score": 1.0},
            {"task_id": 2, "score": 0.0},
            {"task_id": 3, "score": 0.0},
            {"task_id": 4, "score": 0.0},
            {"task_id": 5, "score": 0.0},
        ],
    }
    candidate_detail = {
        "wholesystem": 0.8, "weightsonly": 0.8,
        "wholesystem_tasks": [
            {"task_id": 1, "score": 0.0},
            {"task_id": 2, "score": 1.0},
            {"task_id": 3, "score": 1.0},
            {"task_id": 4, "score": 1.0},
            {"task_id": 5, "score": 1.0},
        ],
        "weightsonly_tasks": [
            {"task_id": 1, "score": 0.0},
            {"task_id": 2, "score": 1.0},
            {"task_id": 3, "score": 1.0},
            {"task_id": 4, "score": 1.0},
            {"task_id": 5, "score": 1.0},
        ],
    }
    measurements = iter((baseline_detail, candidate_detail))
    ctrl._measure_detailed = lambda _pack: next(measurements)
    ctrl._inner_passed = lambda _pack: {"passed": 1}
    ctrl._retention_quality = lambda: {"passed": 1, "rows": [{
        "prompt": "general", "expected": "ok", "answer": "ok", "passed": True,
    }]}

    result = ctrl.train_and_gate(pack)

    assert result["candidate"]["wholesystem"] > result["baseline"]["wholesystem"]
    assert result["north_star_up"] is True
    assert result["working_task_guard"]["passed"] is False
    assert result["working_task_guard"]["wholesystem"]["regressions"] == [{
        "task_id": 1, "baseline": 1.0, "candidate": 0.0, "drop": 1.0,
    }]
    assert result["status"] == "rolled_back"


def test_replay_repair_can_deploy_on_retention_gain_without_domain_loss(setup):
    db, llm, ctrl, pack = setup
    first = ctrl.train_and_gate(pack)
    assert first["status"] == "deployed"
    champion = llm.active_adapter

    def retention():
        improved = llm.active_adapter != champion
        return {"n": 1, "passed": int(improved), "rows": [{
            "id": 1, "prompt": "general invariant", "expected": "OK",
            "answer": "OK" if improved else "UNKNOWN", "passed": improved,
        }]}

    ctrl._retention_quality = retention
    ctrl.settings.adapter.replay_anchors = 1
    repaired = ctrl.train_and_gate(pack)
    assert repaired["candidate"]["wholesystem"] >= repaired["baseline"]["wholesystem"]
    assert repaired["north_star_up"] is False
    assert repaired["retention_up"] is True
    assert repaired["status"] == "deployed"


def test_replay_anchors_use_the_same_question_frame_as_deployment(setup):
    import json
    from pathlib import Path

    db, llm, ctrl, pack = setup
    ctrl.settings.adapter.replay_anchors = 1
    result = ctrl.train_and_gate(pack)
    path = db.conn.execute("SELECT path FROM adapter WHERE id=?", (result["adapter_id"],)).fetchone()["path"]
    artifact = Path(path) if str(path).endswith(".json") else Path(path) / "adapter.json"
    pairs = json.loads(artifact.read_text())["pairs"]
    assert "QUESTION: Return exactly: RETENTION_GAMMA" in pairs


def test_internalization_deploys_even_when_retrieval_saturates_wholesystem(setup):
    """If retrieval already maxes whole-system, an adapter that raises weights-only
    (internalization) must still deploy — whole-system never regresses (PRD §12.2)."""
    db, llm, ctrl, pack = setup
    # a chunk that already covers every rubric keyword → whole-system baseline is saturated
    from learning_core.llm.embedder import StubEmbedder
    emb = StubEmbedder(dim=DIM)
    db.add_chunk(text="shear bending moment reinforcement all covered",
                 embedding=emb.embed(["shear bending moment reinforcement"])[0],
                 domain_pack_id=pack)
    base = ctrl.measure(pack)
    assert base["wholesystem"] == 1.0 and base["weightsonly"] == 0.0

    res = ctrl.train_and_gate(pack)
    assert res["status"] == "deployed"
    assert res["north_star_up"] is False          # whole-system couldn't rise (already 1.0)
    assert res["internalization_up"] is True       # but the model internalized it
    assert res["candidate"]["weightsonly"] > 0.0


def test_no_training_examples_is_a_clean_noop(setup):
    db, llm, ctrl, pack = setup
    db.conn.execute("DELETE FROM adapter_training_example WHERE domain_pack_id=?", (pack,))
    db.conn.commit()
    assert ctrl.train_and_gate(pack)["status"] == "no_examples"


def test_native_trajectory_dedup_uses_complete_conversation_state(setup):
    """Different next actions may share the same initial user request.

    Regression for the GovMachine round-4 failure: legacy input-only cleanup
    collapsed a six-state tool curriculum to its final example.
    """
    import json

    db, _llm, ctrl, pack = setup
    tools = [{"type": "function", "function": {
        "name": "search", "parameters": {"type": "object"},
    }}]
    first = [
        {"role": "user", "content": "Analyze this procurement bundle."},
        {"role": "assistant", "tool_calls": [{
            "type": "function",
            "function": {"name": "search", "arguments": '{"keywords":"identity"}'},
        }]},
    ]
    second = [
        {"role": "user", "content": "Analyze this procurement bundle."},
        {"role": "tool", "tool_call_id": "call_1", "content": "identity is known"},
        {"role": "assistant", "tool_calls": [{
            "type": "function",
            "function": {"name": "search", "arguments": '{"keywords":"guarantee"}'},
        }]},
    ]
    for messages in (first, second, first):  # third row is an exact duplicate
        db.conn.execute(
            "INSERT INTO adapter_training_example"
            "(domain_pack_id,input,ideal_output,approved_by,messages_json,tools_json) "
            "VALUES (?,?,?,'user',?,?)",
            (pack, "Analyze this procurement bundle.", "[]",
             json.dumps(messages), json.dumps(tools)),
        )
    db.conn.commit()

    class StopAfterCleanup:
        def train(self, examples, *args, **kwargs):
            raise RuntimeError("captured after cleanup")

    ctrl.trainer = StopAfterCleanup()
    with pytest.raises(RuntimeError, match="captured after cleanup"):
        ctrl.train_and_gate(pack)

    rows = db.conn.execute(
        "SELECT messages_json FROM adapter_training_example "
        "WHERE domain_pack_id=? AND messages_json IS NOT NULL ORDER BY id", (pack,),
    ).fetchall()
    assert len(rows) == 2
    assert {row["messages_json"] for row in rows} == {json.dumps(first), json.dumps(second)}


def test_gdpval_tasks_are_never_in_training_set(setup):
    """Anti-leak guard (PRD §11.5): the locked prompts must not appear as training inputs."""
    db, llm, ctrl, pack = setup
    prompts = {r["prompt"] for r in db.conn.execute("SELECT prompt FROM gdpval_task")}
    inputs = {r["input"] for r in db.conn.execute(
        "SELECT input FROM adapter_training_example")}
    assert prompts.isdisjoint(inputs)
