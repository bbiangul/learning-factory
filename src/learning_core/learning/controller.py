"""Self-Improvement Controller (PRD §6.5) — the outer loop that makes the model better.

measure → (acquire/distill happen via ingestion) → train → re-measure → GATE on the LOCKED
GDPval North-Star → keep champion or roll back. Reports whole-system AND weights-only so
internalization is visible and never conflated with retrieval scaffolding (PRD §12.2)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from .evaluator import (GdpvalGrader, Judge, catastrophic_task_regression_guard,
                        score_gate)
from ..llm.gateway import generate_tool_policy_chat
from .skills import run_inner_suite
from .trainer import (get_trainer, merge_adapters, record_scores, register_adapter,
                      rollback_adapter, promote_champion)

IMPROVE_EPS = 1e-6


def next_adapter_name(registry_dir: Path, pack_id: int,
                      registered_count: int) -> str:
    """Choose a monotonic artifact name without reusing failed-run output.

    A trainer can fail before adapter registration, leaving useful checkpoints
    on disk. Registry row count alone would then select the same directory on
    retry and mix two runs' evidence. Filesystem existence is the only extra
    input; no task or model content affects the choice.
    """
    number = int(registered_count) + 1
    while (Path(registry_dir) / f"pack{int(pack_id)}-adapter{number}").exists():
        number += 1
    return f"pack{int(pack_id)}-adapter{number}"

# Replay/rehearsal anchors (PRD §15 forgetting mitigation): a few general examples mixed
# into every training run so the adapter keeps general ability instead of overfitting to the
# domain set — the catastrophic-forgetting fix the real-Gemma run motivated.
GENERAL_ANCHORS = [
    {"input": "Return exactly: RETENTION_GAMMA", "ideal_output": "RETENTION_GAMMA"},
    {"input": "What is 6 + 7?", "ideal_output": "13"},
    {"input": "Name the opposite of east in one word.", "ideal_output": "west"},
    {"input": "Complete 3, 6, 9 with one number.", "ideal_output": "12"},
    {"input": "Which is larger, 0.8 or 0.08?", "ideal_output": "0.8"},
    {"input": "Return JSON with key ready and boolean false.",
     "ideal_output": '{"ready": false}'},
    {"input": "What color results from mixing red and blue?", "ideal_output": "purple"},
    {"input": "How many hours are in a day?", "ideal_output": "24"},
    {"input": "Return exactly the lowercase word: stable", "ideal_output": "stable"},
    {"input": "What is 8 multiplied by 7?", "ideal_output": "56"},
    {"input": "Name the planet nearest the Sun.", "ideal_output": "Mercury"},
    {"input": "Which comes first alphabetically: banana or orange?",
     "ideal_output": "banana"},
    {"input": "Return exactly: RETENTION_DELTA", "ideal_output": "RETENTION_DELTA"},
    {"input": "What is 20 minus 6?", "ideal_output": "14"},
    {"input": "Name the opposite of up in one word.", "ideal_output": "down"},
    {"input": "Complete 5, 10, 15 with one number.", "ideal_output": "20"},
    {"input": "Which is smaller, 0.04 or 0.4?", "ideal_output": "0.04"},
    {"input": "Return JSON with key valid and boolean true.",
     "ideal_output": '{"valid": true}'},
    {"input": "What color results from mixing black and white?", "ideal_output": "gray"},
    {"input": "How many minutes are in an hour?", "ideal_output": "60"},
    {"input": "Return exactly the lowercase word: retained", "ideal_output": "retained"},
    {"input": "What is 11 multiplied by 3?", "ideal_output": "33"},
    {"input": "Name Earth's natural satellite.", "ideal_output": "Moon"},
    {"input": "Which comes first alphabetically: cedar or maple?", "ideal_output": "cedar"},
]

# Disjoint from GENERAL_ANCHORS: these are promotion-time collateral controls,
# never training rows. A domain adapter may improve its own locked tasks only if
# it preserves the ordinary capabilities the current champion already passes.
GENERAL_RETENTION_PROBES = (
    ("Return exactly: GENERAL_ALPHA", "GENERAL_ALPHA"),
    ("What is 7 + 8?", "15"),
    ("Name the opposite of north in one word.", "south"),
    ("Complete 2, 4, 6, 8 with one number.", "10"),
    ("Which is larger, 0.7 or 0.07?", "0.7"),
    ("Return JSON with key ok and boolean true.", '"ok"'),
    ("What color results from mixing blue and yellow?", "green"),
    ("How many days are in a week?", "7"),
    ("Return exactly the lowercase word: ordinary", "ordinary"),
    ("What is 9 multiplied by 6?", "54"),
    ("Name the planet humans live on.", "earth"),
    ("Which comes first alphabetically: apple or pear?", "apple"),
)


def select_incremental_rows(rows, champion_example_ids: set[int],
                            replay_count: int, max_new_examples: int = 0,
                            attempt_counts: Optional[dict[int, int]] = None,
                            retry_priority_ids: Optional[set[int]] = None):
    """Choose unseen examples plus deterministic structural replay rows.

    The selection is domain- and model-agnostic. Plain, initial-tool,
    continuation-tool, and final-answer states are sampled before immutable-ID
    spread within each state. This prevents an answer-heavy update from retaining
    an initial call while silently forgetting how to continue after a tool result.
    Corpora without trajectories retain the historical evenly-spaced behavior.
    """
    ordered = sorted(rows, key=lambda row: int(row["id"]))
    new_rows = [row for row in ordered if int(row["id"]) not in champion_example_ids]
    if int(max_new_examples) > 0:
        limit = int(max_new_examples)
        if attempt_counts is None:
            new_rows = new_rows[:limit]
        else:
            # A rejected bounded cohort must not monopolize every retry. Prefer
            # pending examples with the fewest failed attempts and, within a
            # tie, sample evenly by immutable ID. This rotates owner-approved
            # lessons without inspecting their content, domain, or answer.
            buckets: dict[int, list] = {}
            for row in new_rows:
                attempts = int(attempt_counts.get(int(row["id"]), 0))
                buckets.setdefault(attempts, []).append(row)
            chosen = []
            for attempts in sorted(buckets):
                bucket = buckets[attempts]
                priority_ids = retry_priority_ids or set()
                priority = [
                    row for row in bucket if int(row["id"]) in priority_ids
                ]
                ordinary = [
                    row for row in bucket if int(row["id"]) not in priority_ids
                ]
                # Give the latest rejected cohort one deterministic retry when
                # it ties the lowest attempt count. If it fails again, its count
                # rises above untouched pending lessons and rotation resumes.
                for candidates in (priority, ordinary):
                    remaining = limit - len(chosen)
                    if remaining <= 0:
                        break
                    if not candidates:
                        continue
                    take = min(remaining, len(candidates))
                    if take == len(candidates):
                        chosen.extend(candidates)
                    elif take == 1:
                        chosen.append(candidates[0])
                    else:
                        indexes = {
                            round(index * (len(candidates) - 1) / (take - 1))
                            for index in range(take)
                        }
                        chosen.extend(
                            candidates[index] for index in sorted(indexes)
                        )
                if len(chosen) >= limit:
                    break
            new_rows = sorted(chosen, key=lambda row: int(row["id"]))
    old_rows = [row for row in ordered if int(row["id"]) in champion_example_ids]
    requested_replay = int(replay_count)
    count = len(old_rows) if requested_replay < 0 else max(
        0, min(requested_replay, len(old_rows))
    )
    if count == 0:
        replay_rows = []
    elif count == 1:
        replay_rows = [old_rows[-1]]
    elif count == len(old_rows):
        replay_rows = old_rows
    else:
        replay_rows = select_fresh_balanced_rows(old_rows, count)
    selected = sorted(replay_rows + new_rows, key=lambda row: int(row["id"]))
    return selected, new_rows, replay_rows


def _even_sample(rows, count: int):
    """Take a deterministic spread by immutable ID, including both ends."""
    ordered = sorted(rows, key=lambda row: int(row["id"]))
    count = max(0, min(int(count), len(ordered)))
    if count == 0:
        return []
    if count == 1:
        return [ordered[0]]
    if count == len(ordered):
        return ordered
    indexes = {
        round(index * (len(ordered) - 1) / (count - 1))
        for index in range(count)
    }
    return [ordered[index] for index in sorted(indexes)]


def _trajectory_stage(row) -> str:
    """Classify one training row using conversation structure only."""
    try:
        messages = json.loads(row["messages_json"] or "[]")
        tools = json.loads(row["tools_json"] or "[]")
    except (KeyError, TypeError, json.JSONDecodeError):
        return "plain"
    if not messages or not tools or messages[-1].get("role") != "assistant":
        return "plain"
    if not messages[-1].get("tool_calls"):
        return "final_answer"
    has_prior_tool_state = any(
        message.get("role") == "tool"
        or (message.get("role") == "assistant" and message.get("tool_calls"))
        for message in messages[:-1]
    )
    return "continuation_tool_call" if has_prior_tool_state else "initial_tool_call"


def select_fresh_balanced_rows(rows, max_examples: int):
    """Bound a first adapter while preserving generic conversation-state coverage.

    The natural plain-vs-tool proportion is retained. Within tool-offered rows,
    tool targets and final targets receive equal budgets; tool targets are split
    as evenly as possible between first calls and continuation calls. Sampling
    uses immutable IDs only and never reads prompt, answer, tool name, arguments,
    domain, or evaluation results.
    """
    ordered = sorted(rows, key=lambda row: int(row["id"]))
    limit = int(max_examples)
    if limit <= 0 or len(ordered) <= limit:
        return ordered

    groups = {
        "plain": [],
        "initial_tool_call": [],
        "continuation_tool_call": [],
        "final_answer": [],
    }
    for row in ordered:
        groups[_trajectory_stage(row)].append(row)

    tool_offered = (
        len(groups["initial_tool_call"])
        + len(groups["continuation_tool_call"])
        + len(groups["final_answer"])
    )
    offered_budget = round(limit * tool_offered / len(ordered))
    offered_budget = max(0, min(offered_budget, tool_offered, limit))
    plain_budget = min(limit - offered_budget, len(groups["plain"]))
    offered_budget = min(limit - plain_budget, tool_offered)

    tool_budget = offered_budget // 2
    final_budget = offered_budget - tool_budget
    initial_budget = tool_budget // 2
    continuation_budget = tool_budget - initial_budget
    budgets = {
        "plain": plain_budget,
        "initial_tool_call": initial_budget,
        "continuation_tool_call": continuation_budget,
        "final_answer": final_budget,
    }
    selected = []
    for name, budget in budgets.items():
        selected.extend(_even_sample(groups[name], budget))

    # Sparse corpora may not contain every state. Fill any unused capacity from
    # the remaining immutable-ID spread without manufacturing repetitions.
    selected_ids = {int(row["id"]) for row in selected}
    remaining = [row for row in ordered if int(row["id"]) not in selected_ids]
    selected.extend(_even_sample(remaining, limit - len(selected)))
    return sorted(selected, key=lambda row: int(row["id"]))


def balance_tool_trajectory_action_rows(
    rows, *, preferred_rows=None, minority_pool=None,
):
    """Deterministically balance tool-call vs final-answer trajectory targets.

    The decision is structural and domain-agnostic: only examples with non-empty
    offered tools participate, and the minority action class is repeated until
    both classes have equal row counts. Plain chat rows and target text are not
    inspected. The returned copies are training repetitions, not new lineage.
    """
    groups = {"tool_call": [], "final_answer": []}
    for row in rows:
        try:
            messages = json.loads(row["messages_json"] or "[]")
            tools = json.loads(row["tools_json"] or "[]")
        except (KeyError, TypeError, json.JSONDecodeError):
            continue
        if not messages or not tools or messages[-1].get("role") != "assistant":
            continue
        action = "tool_call" if messages[-1].get("tool_calls") else "final_answer"
        groups[action].append(row)

    tool_rows = groups["tool_call"]
    final_rows = groups["final_answer"]
    if not tool_rows or not final_rows or len(tool_rows) == len(final_rows):
        return list(rows), []
    minority_action = (
        "tool_call" if len(tool_rows) < len(final_rows) else "final_answer"
    )
    minority = groups[minority_action]
    copies_needed = abs(len(tool_rows) - len(final_rows))
    # During an incremental update, a newly verified example can introduce the
    # underrepresented action while older replay rows already contain examples
    # of that same class. Prefer the new rows for the balancing repetitions so
    # the update actually rehearses the new behavior. This remains structural:
    # preference is used only when those rows belong to the minority action,
    # and neither message text nor tool/domain identity is inspected.
    preferred_ids = {
        int(row["id"]) for row in (preferred_rows or []) if "id" in row
    }
    preferred_minority = [
        row for row in minority if int(row["id"]) in preferred_ids
    ]

    # A bounded replay sample can contain only one representative of a stage
    # even when the accepted champion has several. Repeating that one row to
    # repair a large action imbalance turns structural replay into accidental
    # prompt/tool memorization. Let callers expose the complete approved replay
    # pool, then spread repetitions over every eligible minority-action row.
    # Selection remains domain-agnostic: only message roles, offered tools and
    # immutable IDs are inspected.
    pooled_minority = list(minority)
    pooled_ids = {int(row["id"]) for row in pooled_minority}
    for row in minority_pool or []:
        try:
            messages = json.loads(row["messages_json"] or "[]")
            tools = json.loads(row["tools_json"] or "[]")
        except (KeyError, TypeError, json.JSONDecodeError):
            continue
        if not messages or not tools or messages[-1].get("role") != "assistant":
            continue
        action = (
            "tool_call" if messages[-1].get("tool_calls") else "final_answer"
        )
        row_id = int(row["id"])
        if action == minority_action and row_id not in pooled_ids:
            pooled_minority.append(row)
            pooled_ids.add(row_id)

    # For tool-call replay, alternate first-call and continuation-call rows so
    # a small prefix of the repetitions cannot collapse to only one stage.
    if minority_action == "tool_call" and len(pooled_minority) > 1:
        stage_groups = {"initial_tool_call": [], "continuation_tool_call": []}
        for row in sorted(pooled_minority, key=lambda item: int(item["id"])):
            stage_groups[_trajectory_stage(row)].append(row)
        if all(stage_groups.values()):
            pooled_minority = []
            for index in range(max(map(len, stage_groups.values()))):
                for stage in ("initial_tool_call", "continuation_tool_call"):
                    values = stage_groups[stage]
                    if index < len(values):
                        pooled_minority.append(values[index])

    copy_source = preferred_minority or pooled_minority
    copies = [copy_source[index % len(copy_source)] for index in range(copies_needed)]
    return list(rows) + copies, copies


def balance_tool_trajectory_stage_rows(rows):
    """Balance first-tool and continuation-tool targets by conversation state.

    Tool-vs-final balance alone can hide a curriculum with many reads after tool
    results and too few first actions. The model then learns to read an invented
    member before listing an unknown collection. This classifier is structural:
    it inspects only message roles and whether assistant turns contain tool calls,
    never tool names, arguments, text, domains, or task identities.
    """
    groups = {"initial_tool_call": [], "continuation_tool_call": []}
    for row in rows:
        try:
            messages = json.loads(row["messages_json"] or "[]")
            tools = json.loads(row["tools_json"] or "[]")
        except (KeyError, TypeError, json.JSONDecodeError):
            continue
        if (not messages or not tools
                or messages[-1].get("role") != "assistant"
                or not messages[-1].get("tool_calls")):
            continue
        has_prior_tool_state = any(
            message.get("role") == "tool"
            or (message.get("role") == "assistant" and message.get("tool_calls"))
            for message in messages[:-1]
        )
        stage = (
            "continuation_tool_call" if has_prior_tool_state
            else "initial_tool_call"
        )
        groups[stage].append(row)

    initial_rows = groups["initial_tool_call"]
    continuation_rows = groups["continuation_tool_call"]
    if (not initial_rows or not continuation_rows
            or len(initial_rows) == len(continuation_rows)):
        return list(rows), []
    minority = (
        initial_rows if len(initial_rows) < len(continuation_rows)
        else continuation_rows
    )
    copies_needed = abs(len(initial_rows) - len(continuation_rows))
    copies = [minority[index % len(minority)] for index in range(copies_needed)]
    return list(rows) + copies, copies


def balance_incremental_tool_trajectory_action_rows(
    replay_rows, new_rows, *, replay_pool=None,
):
    """Balance new tool stages/actions before balancing the complete train batch.

    Global action balance can still hide a tool-heavy incremental update by
    satisfying the final-answer count with old replay rows. Rehearse the bounded
    new cohort's minority first/continuation stage and minority action, then apply
    the existing whole-batch invariant. Every pass inspects structure only; plain
    examples are ignored.
    """
    stage_balanced_new, stage_copies = balance_tool_trajectory_stage_rows(new_rows)
    balanced_new, action_copies = balance_tool_trajectory_action_rows(
        stage_balanced_new
    )
    new_copies = list(stage_copies) + list(action_copies)
    combined = sorted(
        list(replay_rows) + list(new_rows), key=lambda row: int(row["id"]),
    ) + list(new_copies)
    balanced, global_copies = balance_tool_trajectory_action_rows(
        combined, preferred_rows=stage_balanced_new,
        minority_pool=replay_pool,
    )
    new_ids = {int(row["id"]) for row in new_rows}
    global_new_copies = [
        row for row in global_copies if int(row["id"]) in new_ids
    ]
    global_replay_copies = [
        row for row in global_copies if int(row["id"]) not in new_ids
    ]
    return (
        balanced,
        new_copies + global_new_copies,
        global_replay_copies,
    )


def maybe_trigger_training(db, runner, pack_id: int, threshold_n: int) -> Optional[int]:
    """Accumulation-triggered cadence (PRD §13): when ≥N approved training examples have
    accrued that no adapter has trained on yet, enqueue a background train job. Returns the
    job id, or None. Never per-interaction; gated by accumulation."""
    all_ids = {r["id"] for r in db.conn.execute(
        "SELECT id FROM adapter_training_example WHERE domain_pack_id=?", (pack_id,))}
    used: set = set()
    for r in db.conn.execute(
            "SELECT train_example_ids_json FROM adapter WHERE domain_pack_id=?", (pack_id,)):
        used |= set(json.loads(r["train_example_ids_json"] or "[]"))
    if len(all_ids - used) >= threshold_n:
        return runner.enqueue("train", domain_pack_id=pack_id)
    return None


class SelfImprovementController:
    def __init__(self, db, llm, embedder, settings, judge: Optional[Judge] = None):
        self.db = db
        self.llm = llm
        self.embedder = embedder
        self.settings = settings
        self.grader = GdpvalGrader(judge or Judge())
        self.trainer = get_trainer(settings)
        # F42 (v292, root-caused in v291 D2): the merit gate scores aggregate
        # whole-system / weights-only numbers and is BLIND to per-LANE / per-ROUTE
        # quality — at v291 domain-2 iter4 it DEPLOYED an adapter that raised the
        # aggregate score while turning 8/8 held-out compute tasks into
        # compute_failed (the recall-optimizing weights broke code-generation the
        # compute lane depends on). The route-quality guard below refuses to promote
        # a candidate that REGRESSES a working lane. It is opt-in: a caller wires
        # `route_probes` (mechanically-scored tasks disjoint from the held-out eval,
        # e.g. this iteration's practice instances) and, optionally, a `route_answer_fn`
        # `(prompt, pack_id) -> (answer, route)`. With no probes the guard is a clean
        # no-op, so every existing gate path is unchanged.
        self.route_probes = None            # list[task] | callable(pack_id)->list | None
        self.route_answer_fn = None         # optional (prompt, pack_id) -> (answer, route)
        self.retention_answer_fn = None     # optional scope-aware weights answer
        self._policy_adapter_path = None    # set only inside a composed measurement

    # ── answer functions: whole-system (retrieval ON) vs weights-only (OFF) ──
    def _whole_system_answer(self, prompt: str, pack_id=None,
                             max_new_tokens: Optional[int] = None) -> str:
        q_emb = self.embedder.embed([prompt], kind="query")[0]
        # v297 Weber: measure retrieval must be TENANT-SCOPED like every answer
        # path (F13/F29 family — this was the last unscoped hybrid_search)
        chunks = self.db.hybrid_search(prompt, q_emb, k=4, domain_pack_id=pack_id)
        ctx = "\n".join(f"- {c['text']}" for c in chunks)
        full = f"QUESTION: {prompt}\nCONTEXT:\n{ctx}" if ctx else f"QUESTION: {prompt}"
        return self.llm.generate(full, max_new_tokens=max_new_tokens)

    def _weights_only_answer(self, prompt: str,
                             max_new_tokens: Optional[int] = None) -> str:
        # retrieval/skills OFF — proves what the weights internalized (PRD §12.2)
        return self.llm.generate(
            f"QUESTION: {prompt}", max_new_tokens=max_new_tokens,
        )

    def _native_trajectory_answer(self, messages: list[dict], tools: list[dict],
                                  max_new_tokens: Optional[int] = None) -> dict:
        generate_chat = getattr(self.llm, "generate_chat", None)
        if generate_chat is None:
            raise ValueError("configured runtime cannot evaluate native tool trajectories")
        if self._policy_adapter_path:
            return generate_tool_policy_chat(
                self.llm, messages, tools, self._policy_adapter_path,
                max_new_tokens=max_new_tokens, restore_adapter=False,
                max_tool_calls_before_recovery=(
                    self.settings.adapter.max_tool_calls_before_recovery
                ),
                learned_tool_stop_signal=(
                    self.settings.adapter.learned_tool_stop_signal
                ),
                learned_tool_stop_return_adapter_final=(
                    self.settings.adapter.learned_tool_stop_return_adapter_final
                ),
                learned_tool_stop_validate_adapter_final=(
                    self.settings.adapter.learned_tool_stop_validate_adapter_final
                ),
                learned_tool_stop_require_tool_support=(
                    self.settings.adapter.learned_tool_stop_require_tool_support
                ),
                learned_tool_stop_min_prior_calls=(
                    self.settings.adapter.learned_tool_stop_min_prior_calls
                ),
            )
        return generate_chat(messages, tools=tools, max_new_tokens=max_new_tokens)

    def _policy_measurement_path(self) -> Optional[str]:
        if not getattr(self.settings.adapter, "tool_policy_only", False):
            return None
        return self.llm.active_adapter

    def _begin_policy_measurement(self) -> Optional[str]:
        path = self._policy_measurement_path()
        if path:
            self._policy_adapter_path = path
            self.llm.set_adapter(None)
        return path

    def _end_policy_measurement(self, path: Optional[str]) -> None:
        if path:
            self.llm.set_adapter(path)
        self._policy_adapter_path = None

    def _has_pack_sources(self, pack_id: int) -> bool:
        return self.db.conn.execute(
            "SELECT 1 FROM document_chunk WHERE domain_pack_id=? AND superseded=0 LIMIT 1",
            (pack_id,),
        ).fetchone() is not None

    def _retention_quality(self) -> dict:
        policy_path = self._begin_policy_measurement()
        rows = []
        answer_fn = self.retention_answer_fn or self._weights_only_answer
        try:
            for index, (prompt, expected) in enumerate(GENERAL_RETENTION_PROBES):
                answer = answer_fn(prompt, max_new_tokens=128)
                passed = expected.casefold() in answer.casefold()
                rows.append({"id": index + 1, "prompt": prompt, "expected": expected,
                             "answer": answer[:4000], "passed": passed})
            return {"n": len(rows), "passed": sum(row["passed"] for row in rows),
                    "rows": rows}
        finally:
            self._end_policy_measurement(policy_path)

    def measure(self, pack_id: int) -> dict:
        def _ws(prompt, max_new_tokens=None):
            return self._whole_system_answer(
                prompt, pack_id=pack_id, max_new_tokens=max_new_tokens,
            )
        policy_path = self._begin_policy_measurement()
        try:
            wo = self.grader.score(
                self.db, pack_id, self._weights_only_answer,
                trajectory_answer_fn=self._native_trajectory_answer,
            )
            if policy_path:
                # A successful final tool-policy task may leave the adapter
                # resident. Reset before the next grader starts its plain tasks.
                self.llm.set_adapter(None)
            # With no pack-scoped sources, whole-system and weights-only construct the
            # identical `QUESTION: ...` prompt. Greedy decoding makes a second pass pure
            # duplication (especially expensive for executable coding gates), so reuse
            # the authoritative per-task measurements. Sources in another tenant do not
            # count; the gate must remain pack-scoped.
            ws = wo if not self._has_pack_sources(pack_id) \
                else self.grader.score(
                    self.db, pack_id, _ws,
                    trajectory_answer_fn=self._native_trajectory_answer,
                )
        finally:
            self._end_policy_measurement(policy_path)
        # v297 Weber: with NO locked test tasks, 0.0 reads as a real (terrible)
        # score in the UI — report null + the reason instead of a fake number.
        if ws["n"] == 0:
            return {"wholesystem": None, "weightsonly": None, "n_tasks": 0,
                    "note": "no locked test tasks for this workspace yet"}
        return {"wholesystem": ws["score"], "weightsonly": wo["score"], "n_tasks": ws["n"]}

    def _measure_detailed(self, pack_id: int) -> dict:
        policy_path = self._begin_policy_measurement()
        try:
            wo = self.grader.score(
                self.db, pack_id, self._weights_only_answer,
                trajectory_answer_fn=self._native_trajectory_answer,
            )
            if policy_path:
                self.llm.set_adapter(None)
            if self._has_pack_sources(pack_id):
                # F29/F297: detailed gate measurement must be tenant-scoped just like
                # the public measure path; passing the bare method leaked other packs'
                # retrieval context into promotion decisions.
                ws = self.grader.score(
                    self.db, pack_id,
                    lambda prompt, max_new_tokens=None: self._whole_system_answer(
                        prompt, pack_id=pack_id, max_new_tokens=max_new_tokens,
                    ),
                    trajectory_answer_fn=self._native_trajectory_answer,
                )
            else:
                ws = wo
        finally:
            self._end_policy_measurement(policy_path)
        return {
            "wholesystem": ws["score"],
            "weightsonly": wo["score"],
            "wholesystem_tasks": ws["per_task"],
            "weightsonly_tasks": wo["per_task"],
        }

    # ── level-2 self-improvement: diagnose composition gaps, stage bridges ──
    # v272/v272b: a composed task can score 0 while the knowledge probe and the
    # skill probe both pass — the missing link is the COMPOSITION, and it is
    # repaired by a curriculum whose worked outputs demonstrate it (write the
    # knowledge, then apply it). This controller automates that diagnosis; the
    # domain pack supplies the probes and the bridge-example generator, and the
    # verified examples flow into the ordinary gated training path.
    def diagnose_composition_gap(self, probes: dict, threshold: float = 0.5) -> dict:
        """probes: {'knowledge': [(prompt, checker)], 'skill': [...], 'composed': [...]}
        where checker(answer_text) -> bool. Returns the diagnosis dict."""
        def rate(items):
            if not items:
                return None
            ok = sum(1 for prompt, check in items
                     if check(self._weights_only_answer(prompt)))
            return round(ok / len(items), 3)
        k, s, c = rate(probes.get("knowledge")), rate(probes.get("skill")), rate(probes.get("composed"))
        if c is not None and c < threshold:
            if (k or 0) >= threshold and (s or 0) >= threshold:
                gap = "composition"      # both links present -> bridge curriculum (v272b)
            elif (k or 0) < threshold:
                gap = "knowledge"        # -> internalization recipe (v256)
            else:
                gap = "skill"            # -> tool lane / prerequisite curriculum
        else:
            gap = "none"
        return {"knowledge": k, "skill": s, "composed": c, "gap": gap}

    def stage_bridge_examples(self, pack_id: int, examples: list[dict],
                              verify) -> dict:
        """Stage bridge-curriculum examples for gated training. Every example must
        pass verify(example) -> bool (e.g. executes to mechanical ground truth);
        unverified examples never reach the weights (the factory's core rule)."""
        accepted = 0
        for ex in examples:
            if not verify(ex):
                continue
            self.db.conn.execute(
                "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, "
                "approved_by) VALUES (?,?,?,'bridge_curriculum')",
                (pack_id, ex["input"], ex["ideal_output"]))
            accepted += 1
        self.db.conn.commit()
        return {"staged": accepted, "rejected": len(examples) - accepted}

    def diagnose_and_bridge(self, pack_id: int, probes: dict,
                            bridge_generator, verify) -> dict:
        """The level-2 loop: probe -> diagnose -> (if composition gap) generate the
        bridge curriculum -> verify each example -> stage -> gated training."""
        diagnosis = self.diagnose_composition_gap(probes)
        result = {"diagnosis": diagnosis}
        if diagnosis["gap"] != "composition":
            result["action"] = f"no_bridge ({diagnosis['gap']})"
            return result
        staged = self.stage_bridge_examples(pack_id, bridge_generator(), verify)
        result["staged"] = staged
        result["gate"] = self.train_and_gate(pack_id)
        result["action"] = "bridge_trained"
        return result

    # ── internalization trigger (v277): WHEN should knowledge move into weights? ──
    # Measured policy: HOT (repeatedly retrieved — weights pay off) + STABLE (no recent
    # corrections — v271/F16: internalizing before corrections settle bakes in wrong
    # values) + FEASIBLE (>= the v258 factorial volume of verified examples, else
    # training provably does nothing). The merit gate stays the final arbiter.
    def should_internalize(self, pack_id: int, *, min_hits: int = 10,
                           stability_window: int = 5, min_examples: int = 200) -> dict:
        hot = self.db.conn.execute(
            "SELECT COALESCE(SUM(json_extract(metadata_json,'$.hits')),0) h FROM document_chunk "
            "WHERE domain_pack_id=? AND superseded=0", (pack_id,)).fetchone()["h"]
        recent_corrections = self.db.conn.execute(
            "SELECT COUNT(*) c FROM (SELECT id FROM document_chunk WHERE domain_pack_id=? "
            "AND source_file='owner_correction' ORDER BY id DESC LIMIT ?)",
            (pack_id, stability_window)).fetchone()["c"]
        last_chunk = self.db.conn.execute(
            "SELECT MAX(id) m FROM document_chunk WHERE domain_pack_id=?", (pack_id,)).fetchone()["m"] or 0
        last_corr = self.db.conn.execute(
            "SELECT MAX(id) m FROM document_chunk WHERE domain_pack_id=? AND "
            "source_file='owner_correction'", (pack_id,)).fetchone()["m"] or 0
        # stable = the newest activity is NOT a correction (corrections still settling)
        stable = (last_corr == 0) or (last_chunk - last_corr >= stability_window)
        # FEASIBLE (M2 fix): the internalization curriculum is GENERATED on demand from
        # this pack's own source chunks (build_extractive_curriculum), then amplified — it
        # is NOT read from staged adapter_training_example rows. The old gate counted those
        # staged rows and then neutralized itself with a dead `or True`, so min_examples
        # never bound. The real trigger-time question is whether there is source material to
        # generate a curriculum from at all: with none, training provably does nothing.
        # We gate on the PROJECTED generated curriculum (source chunks the builder can draw
        # on); the EXACT volume floor is enforced downstream on the actual build
        # (maybe_internalize: len(facts) >= 10, then min_train_examples).
        source_chunks = self.db.conn.execute(
            "SELECT COUNT(*) c FROM document_chunk WHERE domain_pack_id=? AND superseded=0 "
            "AND COALESCE(source_file,'') != 'owner_correction'", (pack_id,)).fetchone()["c"]
        # build_extractive_curriculum caps at 40 source chunks, ~per_chunk (6) QA pairs each,
        # then _amplify multiplies by the template count (5). This is the honest upper bound.
        projected_curriculum = min(source_chunks, 40) * 6 * 5
        feasible = source_chunks > 0
        decision = bool(hot >= min_hits and stable and feasible)
        return {"hot_hits": hot, "stable": stable, "recent_corrections": recent_corrections,
                "source_chunks": source_chunks, "projected_curriculum": projected_curriculum,
                "min_examples": min_examples, "feasible": feasible, "trigger": decision}

    def build_extractive_curriculum(self, pack_id: int, generate_fn=None,
                                    per_chunk: int = 6, amplify: bool = True) -> list[dict]:
        """Generic verified curriculum from a pack's own taught chunks: QA pairs whose
        ANSWER must appear literally in the source chunk (extractive => mechanically
        verifiable without a domain scorer). generate_fn(prompt)->str proposes questions;
        default uses the pack's LLM."""
        gen = generate_fn or (lambda p: self.llm.generate(p, max_new_tokens=400))
        rows = self.db.conn.execute(
            "SELECT id, text FROM document_chunk WHERE domain_pack_id=? AND superseded=0 "
            "AND COALESCE(source_file,'') != 'owner_correction' ORDER BY "
            "COALESCE(json_extract(metadata_json,'$.hits'),0) DESC LIMIT 40", (pack_id,)).fetchall()
        out = []
        for r in rows:
            prompt = ("From the following text, write " + str(per_chunk) + " question-answer "
                      "pairs. Each answer must be a SHORT phrase copied EXACTLY from the text. "
                      "Format strictly, one per line: Q: <question> || A: <exact phrase>\n\nTEXT:\n"
                      + r["text"])
            for line in gen(prompt).splitlines():
                if "||" not in line or "Q:" not in line:
                    continue
                q, _, a = line.partition("||")
                q = q.split("Q:", 1)[-1].strip()
                a = a.split("A:", 1)[-1].strip().strip(".")
                # the generic verifier: extractive answers only — nothing unverifiable trains
                if q and a and len(a) > 1 and a.lower() in r["text"].lower():
                    out.append({"input": q, "ideal_output": a})
        # dedupe by question
        seen, dedup = set(), []
        for e in out:
            if e["input"] not in seen:
                seen.add(e["input"])
                dedup.append(e)
        return self._amplify(dedup) if amplify else dedup

    @staticmethod
    def _amplify(facts: list[dict]) -> list[dict]:
        # AMPLIFY (v277 live test: 81 raw facts -> gate correctly rolled back; the
        # v258 factorial needs ~10^2+ aligned examples). Multiple question phrasings
        # per verified fact — the ANSWER stays the identical extractive phrase, so
        # verification integrity is untouched. 5x gets a small pack past the floor.
        templates = ("{q}",
                     "According to my notes, {q_lower}",
                     "Quick check: {q_lower}",
                     "Remind me — {q_lower}",
                     "From the docs we saved: {q_lower}")
        amplified = []
        for e in facts:
            q = e["input"].rstrip("?").strip()
            # sentence-form target (v277 pass-3: bare-phrase answers trained weakly —
            # 1/8 holdout facts internalized; longer aligned sequences carry more signal.
            # The verified phrase stays verbatim inside the sentence.)
            # F57 (v297 Weber): the old wrapper "According to your saved docs:" taught
            # a FALSE claim into the weights — closed-book answers cited docs that were
            # not in the prompt. The wrapper must be honest about where the knowledge
            # lives once internalized: in the model itself.
            target = f"{e['ideal_output']} — that is what I have learned."
            for t in templates:
                amplified.append({"input": t.format(q=e["input"], q_lower=q[0].lower() + q[1:] + "?"),
                                  "ideal_output": target})
        return amplified

    def maybe_internalize(self, pack_id: int, **kw) -> dict:
        """The wired trigger: if should_internalize fires, build the extractive
        curriculum, stage it, and run the ordinary merit gate. Closes F21 (sessions
        never staged examples, so usage alone never reached the weights tier)."""
        import json as _json
        import random as _random
        decision = self.should_internalize(pack_id, **kw)
        if not decision["trigger"]:
            return {"decision": decision, "action": "not_triggered"}
        facts = self.build_extractive_curriculum(pack_id, amplify=False)
        if len(facts) < 10:
            return {"decision": decision, "action": "insufficient_curriculum",
                    "facts": len(facts)}
        # F25 (v277 live test): with no held-out gate tasks the gate can never see an
        # improvement and rolls back everything. Split at FACT level: ~10% become
        # self-authored gdpval_task holdouts (exact extractive answer = discriminative
        # rubric keyword) and NEVER enter training; the rest amplify and train.
        _random.Random(pack_id * 7919).shuffle(facts)
        n_hold = max(3, len(facts) // 10)
        holdout, train_facts = facts[:n_hold], facts[n_hold:]
        existing = self.db.conn.execute(
            "SELECT COUNT(*) c FROM gdpval_task WHERE domain_pack_id=?",
            (pack_id,)).fetchone()["c"]
        if existing == 0:
            for h in holdout:
                self.db.conn.execute(
                    "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, "
                    "rubric_json) VALUES (?,?,?,?)",
                    (pack_id, h["input"], h["ideal_output"],
                     _json.dumps({"keywords": [h["ideal_output"]],
                                  "author": "internalization_trigger"})))
        examples = self._amplify(train_facts)
        for e in examples:
            self.db.conn.execute(
                "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, "
                "approved_by) VALUES (?,?,?,'internalization_trigger')",
                (pack_id, e["input"], e["ideal_output"]))
        self.db.conn.commit()
        result = {"decision": decision, "facts": len(facts), "holdout_tasks": n_hold,
                  "curriculum": len(examples)}
        min_n = getattr(self.settings.adapter, "min_train_examples", 0)
        if len(examples) < max(min_n, 1):
            result["action"] = "insufficient_curriculum"
            return result
        result["gate"] = self.train_and_gate(pack_id)
        result["action"] = "trained"
        return result

    # ── F42 route-quality guard ─────────────────────────────────────────────
    def _resolve_route_probes(self, pack_id: int) -> list:
        rp = self.route_probes
        if rp is None:
            return []
        if callable(rp):
            return list(rp(pack_id) or [])
        return list(rp)

    def _default_route_answer(self, prompt: str, pack_id: int):
        """Route-aware answer mirroring the product compute lane (engine.chat_as):
        computational asks go to the verified compute tool (or a LOUD compute_failed),
        everything else to pack-scoped RAG chat. Returns (answer, route). Used by the
        F42 guard when no explicit route_answer_fn is wired."""
        from .production import (compute_failed_answer, compute_via_code,
                                 computational_request, run_sandboxed_compute)
        q_emb = self.embedder.embed([prompt], kind="query")[0]
        chunks = self.db.hybrid_search(prompt, q_emb, k=4, domain_pack_id=pack_id)
        ctx = "\n".join(c["text"] for c in chunks)
        if computational_request(prompt):
            tool = compute_via_code(prompt, ctx, self.llm.generate, run_sandboxed_compute)
            if tool and tool.get("answer"):
                return tool["answer"], "compute_tool"
            return compute_failed_answer(prompt), "compute_failed"
        full = f"QUESTION: {prompt}\nCONTEXT:\n{ctx}" if ctx else f"QUESTION: {prompt}"
        return self.llm.generate(full), "chat"

    @staticmethod
    def _probe_passed(task: dict, text: str) -> bool:
        """Mechanical pass/fail for a route probe. Rejects refusals / compute_failed
        outright (F41 discipline: a letter/number that appears inside a refusal is not
        an answer), then exact-label or tolerance-numeric match."""
        import re
        low = (text or "").lower()
        refusals = ("do not have", "don't have", "no context", "cannot provide",
                    "can't provide", "could not compute", "not able to", "unable to",
                    "haven't studied", "i don't know", "i'm sorry", "i am sorry")
        if any(r in low for r in refusals):
            return False
        if task.get("kind") == "label":
            m = re.findall(r"answer:\s*(.+)", low)
            line = (m[-1] if m else (low.splitlines()[-1] if low.strip() else "")).strip()
            line = re.sub(r"^(tier|answer:)\s*", "", line).strip().strip(".").strip()
            cands = {str(task["expected"]).lower().strip()}
            for a in task.get("aliases", ()):
                cands.add(re.sub(r"^(tier|answer:)\s*", "", str(a).lower()).strip())
            return line in cands or any(line == c or line.startswith(c + " ") for c in cands)
        nums = re.findall(r"-?\d[\d,]*\.?\d*", low.replace(",", ""))
        if not nums:
            return False
        try:
            got = float(nums[-1].rstrip("."))
        except ValueError:
            return False
        return abs(got - float(task["expected"])) <= float(task.get("tol", 0.5))

    def _route_quality(self, pack_id: int, probes: list, answer_fn) -> dict:
        """Per-probe (route, passed) under the CURRENTLY active adapter."""
        out = {}
        for i, p in enumerate(probes):
            ans, route = answer_fn(p["prompt"], pack_id)
            out[p.get("id", i)] = {"route": route, "passed": self._probe_passed(p, ans),
                                   "prompt": p["prompt"]}
        return out

    # ── the gated training step ─────────────────────────────────────────────
    def _inner_passed(self, pack_id: int) -> dict:
        def answer(prompt: str) -> str:
            return self._whole_system_answer(
                prompt, pack_id=pack_id, max_new_tokens=256,
            )
        policy_path = self._begin_policy_measurement()
        try:
            return run_inner_suite(self.db, pack_id, answer, self.grader.judge)
        finally:
            self._end_policy_measurement(policy_path)

    def train_and_gate(self, pack_id: int) -> dict:
        # F19: serialize the whole train cycle (DB writes + adapter swaps + measurement)
        # against concurrent tenant reads, which share one SQLite connection and one model.
        import contextlib
        lock = getattr(self.llm, "exclusive", None)
        with (lock or contextlib.nullcontext()):
            return self._train_and_gate_locked(pack_id)

    def _set_train_job_progress(self, pack_id: int, progress: float) -> None:
        """Expose coarse, truthful phases for the nontechnical Practice UI."""
        self.db.conn.execute(
            "UPDATE learning_job SET progress=?, updated_at=datetime('now') "
            "WHERE id=(SELECT MAX(id) FROM learning_job WHERE domain_pack_id=? "
            "AND type='train' AND status='running')",
            (max(0.0, min(float(progress), 0.99)), pack_id),
        )
        self.db.conn.commit()

    def _train_and_gate_locked(self, pack_id: int) -> dict:
        prev_adapter = self.llm.active_adapter
        self._set_train_job_progress(pack_id, 0.05)
        baseline_detail = self._measure_detailed(pack_id)
        self._set_train_job_progress(pack_id, 0.18)
        baseline = {k: baseline_detail[k] for k in ("wholesystem", "weightsonly")}
        baseline_inner = self._inner_passed(pack_id)
        self._set_train_job_progress(pack_id, 0.24)
        baseline_retention = self._retention_quality()
        self._set_train_job_progress(pack_id, 0.30)

        # Internalization pipeline defaults (v256/v261): dedupe staged examples by input
        # keeping the newest (F5 — sessions accumulated 100+ duplicates of few prompts),
        # and optionally skip training below the volume the format x data factorial showed
        # is required for weights to move (min_train_examples, 0 = off).
        self.db.conn.execute(
            "DELETE FROM adapter_training_example WHERE domain_pack_id = ? "
            "AND invalidated=0 AND id NOT IN "
            "(SELECT MAX(id) FROM adapter_training_example WHERE domain_pack_id = ? "
            "AND invalidated=0 "
            "GROUP BY CASE WHEN messages_json IS NOT NULL THEN messages_json ELSE input END)",
            (pack_id, pack_id))
        self.db.conn.commit()
        rows = self.db.conn.execute(
            "SELECT id, input, ideal_output, messages_json, tools_json "
            "FROM adapter_training_example "
            "WHERE domain_pack_id = ? AND invalidated=0 ORDER BY id", (pack_id,)).fetchall()
        if not rows:
            return {"status": "no_examples", "baseline": baseline}
        min_n = getattr(self.settings.adapter, "min_train_examples", 0)
        if min_n and len(rows) < min_n:
            return {"status": "insufficient_examples", "baseline": baseline,
                    "examples_unique": len(rows), "min_required": min_n}

        # A perfect locked promotion set has no headroom: score_gate requires a
        # positive mean and median delta, so another domain-training run cannot
        # earn deployment authority. Training anyway can consume hours and then
        # only roll back (v332 repository round 1 saturated 18/18). Fail closed
        # until fresh independent holdouts are added. Replay repair remains
        # eligible because its explicit objective is collateral retention.
        gate_tasks = baseline_detail.get("weightsonly_tasks") or []
        if gate_tasks and not self.settings.adapter.replay_anchors and all(
                float(task.get("score", 0.0)) >= 1.0 - IMPROVE_EPS for task in gate_tasks):
            return {
                "status": "saturated_gate", "baseline": baseline,
                "examples_unique": len(rows), "gate_tasks": len(gate_tasks),
                "reason": (
                    "Every locked promotion task already scores 1.0; add fresh independent "
                    "holdouts before training more corrections."
                ),
                "requires_new_holdout": True,
            }

        # MLX can continue one accepted LoRA directly. In incremental mode, train
        # only unseen approved examples plus a bounded replay sample from the
        # champion lineage. The registered lineage still records the complete
        # approved set represented by the resulting self-contained adapter.
        training_rows = list(rows)
        training_mode = "fresh_cumulative"
        resume_paths = []
        new_rows = list(rows)
        replay_rows = []
        represented_ids = {int(row["id"]) for row in rows}
        pending_examples = 0
        replay_pool = []
        if (self.settings.model.runtime == "mlx"
                and self.settings.adapter.incremental_from_champion):
            champion = self.db.conn.execute(
                "SELECT path, train_example_ids_json FROM adapter "
                "WHERE domain_pack_id=? AND status='champion' AND path IS NOT NULL "
                "ORDER BY id DESC LIMIT 1", (pack_id,),
            ).fetchone()
            if champion is not None:
                champion_ids = {
                    int(value) for value in
                    json.loads(champion["train_example_ids_json"] or "[]")
                }
                unseen_count = sum(
                    int(row["id"]) not in champion_ids for row in rows
                )
                attempt_counts: dict[int, int] = {}
                retry_priority_ids: set[int] = set()
                rejected = self.db.conn.execute(
                    "SELECT train_example_ids_json FROM adapter "
                    "WHERE domain_pack_id=? AND status='rolled_back' "
                    "ORDER BY id DESC",
                    (pack_id,),
                ).fetchall()
                for attempt_index, attempt in enumerate(rejected):
                    for value in json.loads(attempt["train_example_ids_json"] or "[]"):
                        example_id = int(value)
                        if example_id not in champion_ids:
                            attempt_counts[example_id] = (
                                attempt_counts.get(example_id, 0) + 1
                            )
                            if attempt_index == 0:
                                retry_priority_ids.add(example_id)
                training_rows, new_rows, replay_rows = select_incremental_rows(
                    rows, champion_ids,
                    self.settings.adapter.incremental_replay_examples,
                    self.settings.adapter.incremental_max_new_examples,
                    attempt_counts,
                    retry_priority_ids,
                )
                replay_pool = [
                    row for row in rows if int(row["id"]) in champion_ids
                ]
                if not new_rows:
                    return {
                        "status": "no_new_examples", "baseline": baseline,
                        "examples_unique": len(rows),
                    }
                training_mode = "incremental_champion"
                resume_paths = [champion["path"]]
                represented_ids = champion_ids | {
                    int(row["id"]) for row in new_rows
                }
                pending_examples = unseen_count - len(new_rows)
            else:
                fresh_max = int(getattr(
                    self.settings.adapter, "fresh_max_examples", 0,
                ))
                if fresh_max > 0 and len(rows) > fresh_max:
                    training_rows = select_fresh_balanced_rows(rows, fresh_max)
                    new_rows = list(training_rows)
                    represented_ids = {int(row["id"]) for row in training_rows}
                    pending_examples = len(rows) - len(training_rows)
                    training_mode = "fresh_bounded"

        balanced_action_copies = []
        balanced_new_action_copies = []
        if self.settings.adapter.balance_tool_trajectory_actions:
            if training_mode == "incremental_champion":
                training_rows, balanced_new_action_copies, global_copies = (
                    balance_incremental_tool_trajectory_action_rows(
                        replay_rows, new_rows, replay_pool=replay_pool,
                    )
                )
                balanced_action_copies = balanced_new_action_copies + global_copies
            else:
                training_rows, balanced_action_copies = balance_tool_trajectory_action_rows(
                    training_rows
                )

        # A final-answer-heavy or tool-heavy cohort can expand during structural
        # balancing. Keep the user's verified new rows, but shrink optional
        # champion replay deterministically when that expansion would exceed the
        # frozen MLX update ceiling before one complete pass. This turns a
        # predictable safe-batch mismatch into a smaller practice round instead
        # of a late internal-looking failure.
        update_ceiling = int(getattr(
            self.settings.adapter, "mlx_max_train_updates", 0,
        ))
        if (self.settings.model.runtime == "mlx"
                and training_mode == "incremental_champion"
                and update_ceiling > 0
                and len(training_rows) > update_ceiling):
            for replay_keep in range(len(replay_rows) - 1, -1, -1):
                # Preserve trajectory-state coverage while shrinking optional
                # replay for the update ceiling. An ID-only resample can undo the
                # structural selection above by dropping every continuation call.
                smaller_replay = select_fresh_balanced_rows(
                    replay_rows, replay_keep,
                )
                candidate_rows, candidate_new_copies, candidate_global_copies = (
                    balance_incremental_tool_trajectory_action_rows(
                        smaller_replay, new_rows, replay_pool=replay_pool,
                    )
                )
                if len(candidate_rows) <= update_ceiling:
                    replay_rows = list(smaller_replay)
                    training_rows = candidate_rows
                    balanced_new_action_copies = candidate_new_copies
                    balanced_action_copies = (
                        candidate_new_copies + candidate_global_copies
                    )
                    break

        # F11 last mile: the product's answer paths all prompt as "QUESTION: {x}" (see
        # _whole_system_answer/_weights_only_answer) — train in the same frame
        examples = []
        for row in training_rows:
            if row["messages_json"]:
                item = {"messages": json.loads(row["messages_json"])}
                tools = json.loads(row["tools_json"] or "[]")
                if tools:
                    item["tools"] = tools
                examples.append(item)
            else:
                examples.append({"input": f"QUESTION: {row['input']}",
                                 "ideal_output": row["ideal_output"]})
        # The registered lineage must describe what the resulting weights have
        # actually represented. With a bounded unseen cohort, recording every
        # approved row here would falsely mark deferred examples as learned.
        ex_ids = sorted(represented_ids)
        # replay/rehearsal anchors to preserve general ability (forgetting mitigation, §15)
        n_anchor = self.settings.adapter.replay_anchors
        if n_anchor > 0:
            # Match the deployed weights-only frame exactly. Domain examples are
            # already wrapped above; replay anchors must not silently train under
            # a different prompt shape or their retention signal is weakened.
            anchors = [{"input": f"QUESTION: {item['input']}",
                        "ideal_output": item["ideal_output"]}
                       for item in GENERAL_ANCHORS[:n_anchor]]
            examples = anchors + examples

        n_existing = self.db.conn.execute("SELECT COUNT(*) c FROM adapter").fetchone()["c"]
        name = next_adapter_name(
            self.settings.abs_registry_dir(), pack_id, n_existing,
        )
        out_dir = self.settings.abs_registry_dir() / name
        # O-LoRA: train orthogonal to existing champions to reduce forgetting (PRD §17b)
        prev_paths = [r["path"] for r in self.db.conn.execute(
            "SELECT path FROM adapter WHERE status='champion' AND path IS NOT NULL")]
        if self.settings.model.runtime == "mlx":
            # One-pack incremental MLX resumes a single accepted champion.
            # Otherwise keep the established fresh-from-base cumulative path.
            prev_paths = resume_paths
        # memory sharing: reuse the gateway's loaded base so a 2nd copy isn't loaded (12B fits)
        reuse_base = reuse_tok = None
        if hasattr(self.llm, "clean_base"):
            reuse_base = self.llm.clean_base()      # baseline already measured above
            reuse_tok = self.llm.tokenizer
        elif hasattr(self.llm, "tokenizer"):
            # MLX trains in a subprocess but the parent tokenizer is sufficient
            # to preflight/shorten chat rows without loading a second model.
            reuse_tok = self.llm.tokenizer
        self._set_train_job_progress(pack_id, 0.34)
        path = self.trainer.train(examples, Path(out_dir), self.settings.model.name,
                                  prev_adapter_paths=prev_paths,
                                  reuse_base=reuse_base, reuse_tok=reuse_tok,
                                  mask_prompt=self.settings.adapter.completion_only_loss)
        self._set_train_job_progress(pack_id, 0.58)

        adapter_id = register_adapter(
            self.db, domain_pack_id=pack_id, name=name, path=path,
            base_model=self.settings.model.name, train_example_ids=ex_ids)

        # hot-swap the candidate, re-measure
        self.llm.set_adapter(path)
        candidate_detail = self._measure_detailed(pack_id)
        self._set_train_job_progress(pack_id, 0.80)
        candidate = {k: candidate_detail[k] for k in ("wholesystem", "weightsonly")}
        candidate_inner = self._inner_passed(pack_id)
        self._set_train_job_progress(pack_id, 0.86)
        candidate_retention = self._retention_quality()
        self._set_train_job_progress(pack_id, 0.92)
        record_scores(self.db, adapter_id, candidate["wholesystem"], candidate["weightsonly"])

        # GATE (PRD §12.4, §11.1, §12.2): whole-system is the optimization target and must
        # never regress; the inner suite must not regress; and we deploy on EITHER a
        # whole-system gain OR an internalization gain (weights-only) that doesn't cost
        # whole-system — so internalization still sticks when retrieval has saturated the score.
        whole_gate = score_gate(baseline_detail["wholesystem_tasks"],
                                candidate_detail["wholesystem_tasks"],
                                eps=IMPROVE_EPS)
        weights_gate = score_gate(baseline_detail["weightsonly_tasks"],
                                  candidate_detail["weightsonly_tasks"],
                                  eps=IMPROVE_EPS)
        working_task_guard = {
            "wholesystem": catastrophic_task_regression_guard(
                baseline_detail["wholesystem_tasks"],
                candidate_detail["wholesystem_tasks"],
                eps=IMPROVE_EPS,
            ),
            "weightsonly": catastrophic_task_regression_guard(
                baseline_detail["weightsonly_tasks"],
                candidate_detail["weightsonly_tasks"],
                eps=IMPROVE_EPS,
            ),
        }
        working_task_guard["passed"] = (
            working_task_guard["wholesystem"]["passed"]
            and working_task_guard["weightsonly"]["passed"]
        )
        north_star_up = whole_gate["passed"]
        internalization_up = weights_gate["passed"]
        no_ws_regression = candidate["wholesystem"] >= baseline["wholesystem"] - IMPROVE_EPS
        # The adapter *is* the cognitive core exposed to external harnesses. A
        # retrieval-assisted whole-system gain must never hide a weaker
        # weights-only model (v354 round 6: WS rose while weights fell 0.190→0.169).
        no_weights_regression = (
            candidate["weightsonly"] >= baseline["weightsonly"] - IMPROVE_EPS
        )
        retention_regressions = [
            {"prompt": base["prompt"], "expected": base["expected"],
             "baseline_answer": base["answer"],
             "candidate_answer": candidate_retention["rows"][index]["answer"]}
            for index, base in enumerate(baseline_retention["rows"])
            if base["passed"] and not candidate_retention["rows"][index]["passed"]
        ]
        retention_up = candidate_retention["passed"] > baseline_retention["passed"]
        retention_guard = {
            "baseline_passed": baseline_retention["passed"],
            "candidate_passed": candidate_retention["passed"],
            "improved": retention_up,
            "regressions": retention_regressions,
            "baseline_rows": baseline_retention["rows"],
            "candidate_rows": candidate_retention["rows"],
        }
        no_regression = (candidate_inner["passed"] >= baseline_inner["passed"]
                         and no_ws_regression and no_weights_regression
                         and not retention_regressions
                         and working_task_guard["passed"])
        # Replay repair is a legitimate promotion objective: if ordinary
        # capability rises, domain score is not lower, and no previously passing
        # collateral task is lost, the candidate is better even when the saturated
        # domain median cannot rise further.
        improved = no_regression and (north_star_up or internalization_up or retention_up)

        # F42 ROUTE-QUALITY GUARD: the aggregate gate above can pass while a WORKING
        # LANE silently breaks (v291 D2: recall-optimizing weights turned the compute
        # lane's 8/8 held-out into compute_failed, yet the aggregate rose). Before we
        # promote, re-answer the route probes with the candidate (currently active) and
        # with the baseline adapter; if any probe the BASELINE answered correctly (via a
        # real route — compute_tool / chat) the CANDIDATE now fails, that is a lane
        # regression the aggregate is blind to → veto the promotion (roll back).
        route_guard = None
        if improved:
            probes = self._resolve_route_probes(pack_id)
            if probes:
                answer_fn = self.route_answer_fn or self._default_route_answer
                cand_rq = self._route_quality(pack_id, probes, answer_fn)  # candidate active
                self.llm.set_adapter(prev_adapter)
                base_rq = self._route_quality(pack_id, probes, answer_fn)  # baseline
                self.llm.set_adapter(path)                                 # restore candidate
                regressions = []
                for key, b in base_rq.items():
                    c = cand_rq.get(key, {})
                    if b["passed"] and not c.get("passed"):
                        regressions.append({"probe": b["prompt"],
                                            "baseline_route": b["route"], "baseline_passed": True,
                                            "candidate_route": c.get("route"),
                                            "candidate_passed": c.get("passed")})
                route_guard = {"n_probes": len(probes),
                               "baseline_passed": sum(v["passed"] for v in base_rq.values()),
                               "candidate_passed": sum(v["passed"] for v in cand_rq.values()),
                               "lane_regressions": regressions}
                if regressions:
                    improved = False   # a working lane regressed — refuse promotion

        if improved:
            promote_champion(self.db, adapter_id)
            decision = "deployed"
        else:
            rollback_adapter(self.db, adapter_id)
            self.llm.set_adapter(prev_adapter)   # restore previous champion/base
            decision = "rolled_back"
        self._set_train_job_progress(pack_id, 0.98)

        # append to the pack's score history (what the UI graphs)
        hist = json.loads(self.db.conn.execute(
            "SELECT score_history_json FROM domain_pack WHERE id=?", (pack_id,)
        ).fetchone()["score_history_json"])
        hist.append({"adapter": name, "decision": decision, **candidate})
        self.db.conn.execute("UPDATE domain_pack SET score_history_json=? WHERE id=?",
                             (json.dumps(hist), pack_id))
        self.db.conn.commit()

        return {"status": decision, "adapter_id": adapter_id, "adapter": name,
                "training_mode": training_mode,
                "trained_examples": len(training_rows),
                "new_examples": len(new_rows),
                "replay_examples": len(replay_rows),
                "balanced_action_copies": len(balanced_action_copies),
                "balanced_new_action_copies": len(balanced_new_action_copies),
                "pending_examples": pending_examples,
                "baseline": baseline, "candidate": candidate,
                "north_star_up": north_star_up, "internalization_up": internalization_up,
                "retention_up": retention_up,
                "no_regression": no_regression,
                "no_weights_regression": no_weights_regression,
                "retention_guard": retention_guard,
                "working_task_guard": working_task_guard,
                "route_guard": route_guard,
                "score_gates": {"wholesystem": whole_gate, "weightsonly": weights_gate},
                "task_measurements": {"baseline": baseline_detail,
                                      "candidate": candidate_detail},
                "inner": {"baseline": baseline_inner["passed"],
                          "candidate": candidate_inner["passed"]}}

    # ── adapter merging / composition (PRD §17b) ─────────────────────────────
    def merge_and_evaluate(self, adapter_ids: list[int], deploy: bool = True) -> dict:
        """Compose several domain adapters into ONE and score it across ALL their domains —
        demonstrating multi-domain retention (the continual-learning payoff). With O-LoRA-
        orthogonal adapters + 'cat' merge, domains stack without interference."""
        rows = self.db.conn.execute(
            "SELECT id, path, domain_pack_id, train_example_ids_json FROM adapter "
            "WHERE id IN (%s)" % ",".join("?" * len(adapter_ids)), adapter_ids).fetchall()
        if len(rows) < 2:
            raise ValueError("need ≥2 adapters to merge")
        paths = [r["path"] for r in rows]
        pack_ids = sorted({r["domain_pack_id"] for r in rows if r["domain_pack_id"]})
        ex_ids: list[int] = []
        for r in rows:
            ex_ids += json.loads(r["train_example_ids_json"] or "[]")

        name = "merged-" + "-".join(str(i) for i in adapter_ids)
        out_dir = self.settings.abs_registry_dir() / name
        merged_path = merge_adapters(self.settings, paths, out_dir)
        merged_id = register_adapter(self.db, domain_pack_id=None, name=name,
                                     path=merged_path, base_model=self.settings.model.name,
                                     train_example_ids=ex_ids)

        # hot-swap the merged adapter and score every source domain
        self.llm.set_adapter(merged_path)
        per_pack = {pid: self.measure(pid) for pid in pack_ids}
        # store mean whole-system across domains on the merged adapter
        mean_ws = sum(s["wholesystem"] for s in per_pack.values()) / max(1, len(per_pack))
        mean_wo = sum(s["weightsonly"] for s in per_pack.values()) / max(1, len(per_pack))
        record_scores(self.db, merged_id, mean_ws, mean_wo)
        if deploy:
            promote_champion(self.db, merged_id)
        return {"merged_adapter_id": merged_id, "path": merged_path,
                "per_pack": per_pack, "mean_wholesystem": mean_ws, "mean_weightsonly": mean_wo}
