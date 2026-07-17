"""FastAPI skeleton (PRD §8): chat + Domain Packs + learn (study) + jobs + scores.

UI is low-priority; this exposes the core so a thin HTMX page (or any client / external
agent via API) can drive it. Learning runs in the background; chat stays live."""
from __future__ import annotations

import json
import os
import re
import time
import uuid
from typing import Literal, Optional

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from ..engine import Engine
from ..llm.gateway import generate_tool_policy_chat

INDEX_HTML = Path(__file__).resolve().parent / "index.html"


class ChatIn(BaseModel):
    message: str


class OpenAIChatIn(BaseModel):
    """Subset of Chat Completions required by external agent harnesses.

    Messages and tools remain ordinary OpenAI-compatible dictionaries so this
    surface does not acquire application-specific function schemas.
    """
    model: str
    messages: list[dict]
    tools: list[dict] = []
    max_tokens: Optional[int] = None
    temperature: Optional[float] = None


class PackIn(BaseModel):
    name: str
    occupation: str = ""
    instructions: str = ""


class IngestIn(BaseModel):
    documents: list[dict] = []   # [{source_file, text}] — chunked/deduped/versioned
    chunks: list[str] = []       # raw pre-chunked text
    examples: list[dict] = []    # [{input, ideal_output}]


class AskIn(BaseModel):
    question: str
    k: int = 4
    # closed-book: answer from the WEIGHTS ONLY (bind the pack's champion adapter,
    # NO retrieval, no notes) — proves what the model has truly internalized.
    closed_book: bool = False
    # UNIFIED CHAT (suggest-only, v296.1): "auto" ALWAYS answers — the classifier
    # only attaches a teach_suggestion the UI shows as a "learn it?" chip. Learning
    # happens ONLY on an explicit mode:"teach" (the user's click). "ask" answers
    # with no suggestion. Nothing is ever learned without a click.
    mode: str = "auto"


class TrainRoundsIn(BaseModel):
    rounds: int = 3              # number of learn→gate→measure rounds (capped at 6 server-side)


class NightShiftIn(BaseModel):
    rounds: int = 8                    # practice attempts (capped at 32 server-side)
    teacher_budget_usd: float = 0.0    # explicit consent for teacher-tail spend; 0 = off


class CorrectIn(BaseModel):
    question: str
    correction: str


class ChallengeIn(BaseModel):
    question: str
    reference_answer: str
    essential_terms: list[str]
    wrong_claims: list[str] = []


class ToolTrajectoryIn(BaseModel):
    messages: list[dict]
    tools: list[dict] = []


def _trajectory_target_budget(engine: Engine, target: dict) -> int:
    """Size an eval-only generation cap from its locked assistant target.

    A fixed 512-token cap made large checked JSON answers impossible to pass.
    Prefer the configured runtime tokenizer and retain a conservative fallback
    for stubs/other runtimes. Fail before locking when even the deployment's
    configured maximum cannot contain the reference response.
    """
    content = str(target.get("content") or "")
    if target.get("tool_calls"):
        content = json.dumps(
            target["tool_calls"], ensure_ascii=False, separators=(",", ":"),
        )
    tokenizer = getattr(engine.llm, "tokenizer", None)
    try:
        target_tokens = len(tokenizer.encode(content)) if tokenizer else 0
    except (AttributeError, TypeError, ValueError):
        target_tokens = 0
    if target_tokens <= 0:
        # UTF-8 bytes / 2 intentionally overestimates ordinary JSON and prose.
        target_tokens = max(1, (len(content.encode("utf-8")) + 1) // 2)
    required = target_tokens + 64  # assistant protocol/EOS and small variance
    configured_max = int(engine.settings.model.max_new_tokens)
    if required > configured_max:
        raise HTTPException(
            422,
            "expected assistant action is too long for this model's configured "
            f"output limit ({required} needed, {configured_max} available)",
        )
    return min(configured_max, max(512, required))


class SkillIn(BaseModel):
    text: str
    name: str = "extracted-skill"


class ValidatorIn(BaseModel):
    question_or_task: str
    pass_criteria: dict
    author: str = "model"


class LearnRequestIn(BaseModel):
    topics: list[str] = []
    documents: list[dict] = []   # [{source_file, text}]
    approved: bool = False


class LearnContentIn(BaseModel):
    items: list[dict] = []       # [{text}] or [{domain,label,keywords,examples}] to route+learn
    auto_train: bool = True      # run train+gate for the weights lane (synchronous)
    # v304: content provenance — "owner" (default) or "frontier_teacher"; teacher
    # content is ranked below the owner's documents/corrections (F10)
    provenance: str = "owner"


class AskTeacherIn(BaseModel):
    question: str


class GapIn(BaseModel):
    task: str


class GapAnswerIn(BaseModel):
    task: str
    k: int = 4


class GapPlaybookIn(BaseModel):
    domain: str
    label: str = ""
    keywords: list[str] = []
    examples: list[dict] = []


class GapContextIn(BaseModel):
    domain: str
    context: str
    label: str = ""
    keywords: list[str] = []
    source: str = "interview_response"


class FormulaToolIn(BaseModel):
    name: str
    source: str
    examples: list[dict]       # [{"inputs": {field: value}, "expected": scalar}]
    triggers: list[str]
    unit: str = ""
    output_label: str = "result"
    output_type: Literal["number", "text", "bool"] = "number"
    tolerance: float = 1e-6
    use_teacher: bool = False   # explicit consent: sends source/examples out, may cost money


# F48: the acknowledgment a stated fact gets INSTEAD of a hallucination-prone
# retrieval answer, in the user's language (F51 — Rosa can't read English hints)
_ACK = {
    "en": "Noted.",
    "pt": "Anotado.",
    "es": "Anotado.",
    "de": "Notiert.",
    "fr": "Noté.",
}

# Plain-language names for where explicitly saved material lives. These labels
# appear in owner-facing receipts, so they describe what the person can expect
# rather than exposing the implementation lane.
_LANE_NAMES = {
    "rag": "workspace notes", "rag_reference": "workspace notes",
    "agentic_rag": "live references", "skill": "checked skills",
    "weights": "practice queue", "knowledge_gap_playbook": "answering guidance",
    "tool": "checked tools", "tool_refused": "not saved because it contained a secret",
}


def _learn_lane_summary(learned: dict) -> list[str]:
    """Human-readable list of the lanes engine.learn() actually applied content to."""
    applied = (learned or {}).get("applied") or {}
    seen, out = set(), []
    for lane in applied:
        name = _LANE_NAMES.get(lane, lane)
        if name not in seen:
            seen.add(name)
            out.append(name)
    if not out:                        # nothing applied (e.g. empty) — fall back to routing
        for d in (learned or {}).get("routed") or []:
            name = _LANE_NAMES.get(d.get("lane"), d.get("lane"))
            if name and name not in seen:
                seen.add(name)
                out.append(name)
    return out


_PACK_MODEL = re.compile(r"^learning-core-pack-(\d+)$")


def _pack_id_from_model(model: str) -> int:
    """Decode the generic pack-qualified model name used by external clients."""
    match = _PACK_MODEL.fullmatch(model or "")
    if not match:
        raise ValueError("model must be learning-core-pack-<numeric-pack-id>")
    return int(match.group(1))


def create_app(engine: Optional[Engine] = None, *, start_worker: Optional[bool] = None) -> FastAPI:
    # F28 (v276 live session): `uvicorn create_app --factory` served the product with
    # start_worker=False, so ingest/train jobs queued forever. When WE construct the
    # engine (real serving via the factory) the worker now defaults ON; tests that pass
    # their own engine keep the old default (no background side effects).
    if start_worker is None:
        start_worker = engine is None
    engine = engine or Engine()
    app = FastAPI(title="Learning Core", version="0.0.1")
    app.state.engine = engine
    if start_worker:                       # real serving: run the background job worker
        engine.runner.start()

    @app.get("/")
    def index():
        return FileResponse(str(INDEX_HTML))

    @app.get("/health")
    def health():
        return {"status": "ok", "model": engine.settings.model.name,
                "runtime": engine.settings.model.runtime}

    @app.post("/chat")
    def chat(body: ChatIn):
        return {"answer": engine.chat(body.message)}

    @app.post("/v1/chat/completions")
    def openai_chat_completions(body: OpenAIChatIn):
        """OpenAI-compatible, weights-only model surface for external harnesses.

        A pack-qualified model name is explicit authorization to bind that
        pack's promoted adapter.  Retrieval, tool execution, prompts, and task
        schemas remain the caller's responsibility, which lets an evaluator
        swap only the model while preserving its own harness.
        """
        try:
            pack_id = _pack_id_from_model(body.model)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        pack = engine.db.conn.execute(
            "SELECT id FROM domain_pack WHERE id=?", (pack_id,),
        ).fetchone()
        if pack is None:
            raise HTTPException(404, "pack not found")

        generate_chat = getattr(engine.llm, "generate_chat", None)
        if generate_chat is None:
            raise HTTPException(
                409, "configured model runtime does not support multi-turn tool chat",
            )

        # Optional development evidence capture. This records the exact generic
        # OpenAI messages/tools the external harness supplied, allowing a user to
        # review and import a corrected trajectory through the UI. It is disabled
        # unless an explicit directory is configured and contains no API headers.
        capture_path = None
        capture_dir = os.environ.get("LEARNING_CORE_CAPTURE_CHAT_DIR", "").strip()
        if capture_dir:
            capture_root = Path(capture_dir).expanduser().resolve()
            capture_root.mkdir(parents=True, exist_ok=True)
            capture_path = capture_root / f"{time.time_ns()}_{uuid.uuid4().hex}.json"
            capture_path.write_text(json.dumps({
                "request": body.model_dump(mode="json"), "result": None,
            }, ensure_ascii=False, indent=2))

        import contextlib
        lock = getattr(engine.llm, "exclusive", None)
        with (lock or contextlib.nullcontext()), engine.gate:
            previous = engine.llm.active_adapter
            champion_path = engine._pack_champion_path(pack_id)
            try:
                if (engine.settings.adapter.tool_policy_only
                        and champion_path and body.tools):
                    result = generate_tool_policy_chat(
                        engine.llm, body.messages, body.tools, champion_path,
                        max_new_tokens=body.max_tokens,
                        restore_adapter=False,
                        max_tool_calls_before_recovery=(
                            engine.settings.adapter.max_tool_calls_before_recovery
                        ),
                        learned_tool_stop_signal=(
                            engine.settings.adapter.learned_tool_stop_signal
                        ),
                        learned_tool_stop_return_adapter_final=(
                            engine.settings.adapter.learned_tool_stop_return_adapter_final
                        ),
                        learned_tool_stop_validate_adapter_final=(
                            engine.settings.adapter.learned_tool_stop_validate_adapter_final
                        ),
                        learned_tool_stop_require_tool_support=(
                            engine.settings.adapter.learned_tool_stop_require_tool_support
                        ),
                        learned_tool_stop_min_prior_calls=(
                            engine.settings.adapter.learned_tool_stop_min_prior_calls
                        ),
                    )
                else:
                    # A tool-policy adapter has no authority on ordinary prose.
                    # Other adapter modes preserve the historical full-adapter path.
                    engine.llm.set_adapter(
                        None if engine.settings.adapter.tool_policy_only
                        else champion_path
                    )
                    result = generate_chat(
                        body.messages,
                        tools=body.tools,
                        max_new_tokens=body.max_tokens,
                    )
            except (RuntimeError, ValueError, TypeError) as exc:
                raise HTTPException(422, str(exc)) from exc
            finally:
                if getattr(engine.llm, "restore_adapter_after_request", True):
                    engine.llm.set_adapter(previous)

        if capture_path is not None:
            capture_path.write_text(json.dumps({
                "request": body.model_dump(mode="json"), "result": result,
            }, ensure_ascii=False, indent=2))

        prompt_tokens = int(result.get("prompt_tokens") or 0)
        completion_tokens = int(result.get("completion_tokens") or 0)
        message = {
            "role": "assistant",
            "content": result.get("content") or "",
        }
        if result.get("tool_calls"):
            message["tool_calls"] = result["tool_calls"]
        now = int(time.time())
        return {
            "id": f"chatcmpl-lc-{pack_id}-{now}",
            "object": "chat.completion",
            "created": now,
            "model": body.model,
            "choices": [{
                "index": 0,
                "message": message,
                "finish_reason": result.get("finish_reason") or "stop",
            }],
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
            },
        }

    @app.post("/knowledge-gap")
    def knowledge_gap(body: GapIn):
        return engine.diagnose_knowledge_gap(body.task)

    @app.post("/learning-plan")
    def learning_plan(body: GapIn):
        return engine.plan_learning_layers(body.task)

    @app.post("/knowledge-gap/answer")
    def knowledge_gap_answer(body: GapAnswerIn):
        return engine.answer_with_knowledge_gap_guard(body.task, k=body.k)

    @app.post("/knowledge-gap/playbooks")
    def learn_knowledge_gap_playbook(body: GapPlaybookIn):
        return engine.learn_knowledge_gap_playbook(
            domain=body.domain,
            label=body.label or None,
            keywords=body.keywords,
            examples=body.examples,
        )

    @app.post("/packs/{pack_id}/knowledge-gap/context")
    def learn_knowledge_gap_context(pack_id: int, body: GapContextIn):
        return engine.learn_knowledge_gap_context(
            domain=body.domain,
            label=body.label or None,
            keywords=body.keywords,
            context=body.context,
            pack_id=pack_id,
            source=body.source,
        )

    @app.post("/packs")
    def create_pack(body: PackIn):
        import sqlite3
        try:
            pid = engine.db.create_domain_pack(body.name, body.occupation, body.instructions)
        except sqlite3.IntegrityError:
            raise HTTPException(409, f"A workspace named '{body.name}' already exists — pick another name.")
        return {"id": pid}

    @app.get("/packs")
    def list_packs():
        """Server-authoritative workspace list.

        Browser-local workspace ids become stale after a fresh database or
        when another browser creates a pack. Returning the database view keeps
        tenant selection aligned with the actual learning state.
        """
        rows = engine.db.conn.execute(
            "SELECT id, name, target_gdpval_occupation AS occupation, instructions, "
            "status, created_at FROM domain_pack ORDER BY id"
        ).fetchall()
        return [dict(row) for row in rows]

    @app.get("/packs/{pack_id}/score")
    def score(pack_id: int):
        return engine.controller.measure(pack_id)

    @app.get("/packs/{pack_id}/history")
    def history(pack_id: int):
        row = engine.db.conn.execute(
            "SELECT score_history_json FROM domain_pack WHERE id=?", (pack_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "pack not found")
        return {"history": json.loads(row["score_history_json"])}

    @app.get("/packs/{pack_id}/learning-summary")
    def learning_summary(pack_id: int):
        """Owner-facing capability ledger with no model call or hidden score.

        A saved note, an active correction, a checked tool, and a retained model
        version are materially different accomplishments. Report them separately
        so the UI never collapses every storage/training layer into "learned".
        """
        pack = engine.db.conn.execute(
            "SELECT score_history_json FROM domain_pack WHERE id=?", (pack_id,),
        ).fetchone()
        if pack is None:
            raise HTTPException(404, "pack not found")

        def count(sql: str, params: tuple = ()) -> int:
            row = engine.db.conn.execute(sql, params).fetchone()
            return int(row["c"] or 0)

        history_rows = json.loads(pack["score_history_json"] or "[]")
        return {
            "saved_notes": count(
                "SELECT COUNT(*) c FROM document_chunk WHERE domain_pack_id=? "
                "AND superseded=0 AND COALESCE(source_file,'') != 'owner_correction'",
                (pack_id,),
            ),
            "active_corrections": count(
                "SELECT COUNT(*) c FROM document_chunk WHERE domain_pack_id=? "
                "AND superseded=0 AND source_file='owner_correction'", (pack_id,),
            ),
            "saved_checks": count(
                "SELECT COUNT(*) c FROM eval_case WHERE domain_pack_id=? "
                "AND status != 'deprecated'", (pack_id,),
            ),
            "checked_tools": count(
                "SELECT COUNT(*) c FROM learned_tool WHERE domain_pack_id=? AND enabled=1",
                (pack_id,),
            ),
            "practice_examples": count(
                "SELECT COUNT(*) c FROM adapter_training_example "
                "WHERE domain_pack_id=? AND invalidated=0",
                (pack_id,),
            ),
            "practice_attempts": count(
                "SELECT COUNT(*) c FROM adapter WHERE domain_pack_id=?", (pack_id,),
            ),
            "kept_versions": count(
                "SELECT COUNT(*) c FROM adapter WHERE domain_pack_id=? AND status='champion'",
                (pack_id,),
            ),
            "independent_checks": count(
                "SELECT COUNT(*) c FROM gdpval_task WHERE domain_pack_id=? "
                "AND COALESCE(json_extract(rubric_json,'$.invalidated'),0) != 1",
                (pack_id,),
            ),
            "latest_practice_outcome": (
                history_rows[-1].get("decision") if history_rows else None
            ),
        }

    @app.post("/packs/{pack_id}/ingest")
    def ingest(pack_id: int, body: IngestIn):
        jid = engine.runner.enqueue("ingest", domain_pack_id=pack_id,
                                    payload_json=body.model_dump_json())
        return {"job_id": jid}

    @app.post("/packs/{pack_id}/ask")
    def ask(pack_id: int, body: AskIn):
        # F29 (v276 live session): this route ignored pack_id — retrieval was GLOBAL at
        # the HTTP surface even after the engine grew pack scoping (F13). F30: it also
        # bypassed compute routing ("broken calculator"). Now tenant-scoped and
        # compute-aware, with the citations/validation/suggestion contract intact.
        #
        # UNIFIED CHAT — suggest-only (v296.1, Bruno's call: no silent learning,
        # no overfit word lists). "auto" ALWAYS answers; if the structural
        # classifier thinks the turn stated a fact, the answer carries a
        # `teach_suggestion` the UI renders as a "Looks like a fact — learn it?"
        # chip. Learning happens ONLY on mode:"teach" — the user's explicit click
        # (the 'Learn this' button next to any turn). Classifier mistakes cost a
        # chip, never a misroute.
        mode = (body.mode or "auto").lower()
        if mode == "teach":
            learned = engine.learn(pack_id, [{"text": body.question}])
            out = {"kind": "taught", "routed": learned,
                   "filed_under": _learn_lane_summary(learned)}
            # v298: paraphrase-zone supersede is USER-CONFIRMED — the model only
            # nominates; the UI shows "This may replace: <old> — Replace / Keep both"
            cands = (learned.get("applied") or {}).get("replace_suggestions")
            if cands:
                out["replace_suggestions"] = cands
            return out

        teach_intent = None
        if mode == "auto":
            from ..learning.intent import classify_turn, guess_lang
            intent = classify_turn(body.question)
            if intent["intent"] == "teach":
                # F48 (v297 Rosa/Frank): a just-typed single FACT must not get a
                # hallucinated retrieval answer ("custa 1,10€" for a typed 1,20)
                # — it gets an ack + the learn chip. v299 regression (twice): the
                # ack short-circuit quietly re-raised the stakes of
                # classification — frozen legal task prompts (single-line,
                # multi-sentence "Clause: '...' Return a JSON verdict...") were
                # answered "Noted." and scored 0.0. The suggest-only principle
                # ("a classifier mistake costs a chip, never a misroute")
                # requires the ack to cover ONLY the narrow case it was built
                # for: ONE short declarative sentence, one line. Everything else
                # classified teach gets a REAL answer plus the chip.
                import re as _re
                q = body.question.strip()
                one_sentence = len([s for s in _re.split(r"[.!?]+", q) if s.strip()]) <= 1
                if "\n" not in q and one_sentence and len(q) <= 200:
                    return {"kind": "answer", "route": "noted",
                            "answer": _ACK[guess_lang(body.question)],
                            "retrieved": [],
                            "teach_suggestion": {"confidence": intent["confidence"],
                                                 "reason": intent["reason"]}}
                teach_intent = intent

        res = engine.ask(body.question, k=body.k, domain_pack_id=pack_id,
                         closed_book=body.closed_book)
        res["kind"] = "answer"
        if teach_intent is not None and res.get("route") != "knowledge_scope_guard":
            res["teach_suggestion"] = {"confidence": teach_intent["confidence"],
                                       "reason": teach_intent["reason"]}
        return res

    @app.post("/packs/{pack_id}/chunks/{chunk_id}/supersede")
    def supersede_chunk(pack_id: int, chunk_id: int):
        """v298: the user's click on a replace-suggestion — the ONLY authority that
        retires paraphrase-zone knowledge. Tenant-checked."""
        row = engine.db.conn.execute(
            "SELECT id FROM document_chunk WHERE id=? AND domain_pack_id=?",
            (chunk_id, pack_id)).fetchone()
        if row is None:
            raise HTTPException(404, "chunk not found in this workspace")
        engine.db.conn.execute("UPDATE document_chunk SET superseded=1 WHERE id=?", (chunk_id,))
        engine.db.conn.commit()
        return {"superseded": chunk_id}

    @app.post("/packs/{pack_id}/correct")
    def correct(pack_id: int, body: CorrectIn):
        return engine.correct(body.question, body.correction, pack_id=pack_id)

    @app.post("/packs/{pack_id}/challenges")
    def add_challenge(pack_id: int, body: ChallengeIn):
        """Add an owner-authored, locked promotion challenge.

        Challenges are evaluation-only: the training pipeline never reads their
        prompts or reference answers. This gives the nontechnical UI the missing
        independent signal promised by Practice without leaking tests into the
        curriculum.
        """
        pack = engine.db.conn.execute(
            "SELECT id FROM domain_pack WHERE id=?", (pack_id,),
        ).fetchone()
        if pack is None:
            raise HTTPException(404, "workspace not found")
        question = body.question.strip()
        reference = body.reference_answer.strip()
        terms = list(dict.fromkeys(
            term.strip() for term in body.essential_terms if term.strip()
        ))
        wrong_claims = list(dict.fromkeys(
            claim.strip() for claim in body.wrong_claims if claim.strip()
        ))
        if not question or not reference or not terms:
            raise HTTPException(
                422, "question, reference answer, and at least one essential term are required",
            )
        task_id = engine.db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id,prompt,reference_deliverable,rubric_json) "
            "VALUES (?,?,?,?)",
            (pack_id, question, reference, json.dumps({
                # Keep the legacy export field, but grade newly authored UI
                # challenges with the explicit token-aware contract. Each term
                # is one required concept; any owner-declared wrong claim is a
                # hard failure even when the answer repeats every required term.
                "keywords": terms,
                "concept_groups": [[term] for term in terms],
                "forbidden_concept_groups": [[claim] for claim in wrong_claims],
                "concept_max_gap": 1,
                "author": "owner_challenge",
                # UI-authored transfer checks are intentionally short answers.
                # Keep their generation budget separate from long document/code
                # GDP tasks that may legitimately need the model-wide cap.
                "max_new_tokens": 256,
            }, ensure_ascii=False)),
        ).lastrowid
        engine.db.conn.commit()
        return {"task_id": int(task_id), "locked": True,
                "essential_terms": terms, "wrong_claims": wrong_claims}

    @app.get("/packs/{pack_id}/challenges")
    def list_challenges(pack_id: int):
        """List locked checks without exposing their prompts or reference answers."""
        if engine.db.conn.execute(
            "SELECT 1 FROM domain_pack WHERE id=?", (pack_id,),
        ).fetchone() is None:
            raise HTTPException(404, "workspace not found")
        rows = engine.db.conn.execute(
            "SELECT id,rubric_json,created_at FROM gdpval_task "
            "WHERE domain_pack_id=? ORDER BY id DESC", (pack_id,),
        ).fetchall()
        result = []
        for row in rows:
            rubric = json.loads(row["rubric_json"] or "{}")
            result.append({
                "task_id": int(row["id"]),
                "kind": "tool_sequence" if rubric.get("tool_trajectory") else "question",
                "author": str(rubric.get("author") or "unknown"),
                "active": rubric.get("invalidated") is not True,
                "withdrawn_reason": rubric.get("invalidated_reason"),
                "withdrawn_at": rubric.get("invalidated_at"),
                "created_at": row["created_at"],
            })
        return result

    def _challenge_row(pack_id: int, task_id: int):
        row = engine.db.conn.execute(
            "SELECT id,rubric_json FROM gdpval_task WHERE id=? AND domain_pack_id=?",
            (task_id, pack_id),
        ).fetchone()
        if row is None:
            raise HTTPException(404, "separate challenge not found")
        return row

    @app.post("/packs/{pack_id}/challenges/{task_id}/withdraw")
    def withdraw_challenge(pack_id: int, task_id: int):
        """Exclude a defective or contaminated locked check while retaining its audit row."""
        row = _challenge_row(pack_id, task_id)
        rubric = json.loads(row["rubric_json"] or "{}")
        rubric.update({
            "invalidated": True,
            "invalidated_reason": "owner_withdrawn",
            "invalidated_at": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
        })
        engine.db.conn.execute(
            "UPDATE gdpval_task SET rubric_json=? WHERE id=?",
            (json.dumps(rubric, ensure_ascii=False), task_id),
        )
        engine.db.conn.commit()
        return {"task_id": task_id, "active": False}

    @app.post("/packs/{pack_id}/challenges/{task_id}/restore")
    def restore_challenge(pack_id: int, task_id: int):
        row = _challenge_row(pack_id, task_id)
        rubric = json.loads(row["rubric_json"] or "{}")
        for key in ("invalidated", "invalidated_reason", "invalidated_at"):
            rubric.pop(key, None)
        engine.db.conn.execute(
            "UPDATE gdpval_task SET rubric_json=? WHERE id=?",
            (json.dumps(rubric, ensure_ascii=False), task_id),
        )
        engine.db.conn.commit()
        return {"task_id": task_id, "active": True}

    @app.post("/packs/{pack_id}/tool-trajectories")
    def add_tool_trajectory(pack_id: int, body: ToolTrajectoryIn):
        """Stage one approved OpenAI-compatible multi-turn tool trajectory.

        The surface is intentionally application-neutral: tool definitions and
        messages are persisted verbatim after structural validation.  The last
        assistant turn is the supervised target; every earlier turn is masked
        context during completion-only training.
        """
        if engine.db.conn.execute(
            "SELECT 1 FROM domain_pack WHERE id=?", (pack_id,),
        ).fetchone() is None:
            raise HTTPException(404, "workspace not found")
        messages = body.messages
        if len(messages) < 2 or messages[-1].get("role") != "assistant":
            raise HTTPException(422, "messages must end with the correct assistant action")
        if not any(message.get("role") == "user" for message in messages[:-1]):
            raise HTTPException(422, "trajectory requires a user request before the target")
        for message in messages:
            if message.get("role") not in {"system", "user", "assistant", "tool"}:
                raise HTTPException(422, "unsupported message role")
        offered = {
            str((tool.get("function") or {}).get("name") or "")
            for tool in body.tools if isinstance(tool, dict)
        }
        if "tool_calls" in messages[-1]:
            for call in messages[-1].get("tool_calls") or []:
                name = str(((call.get("function") or {}).get("name")) or "")
                if not name or name not in offered:
                    raise HTTPException(422, "target tool call must match an offered tool")
        first_user = next(
            str(message.get("content") or "") for message in messages
            if message.get("role") == "user"
        )
        final = messages[-1]
        target = str(final.get("content") or "")
        if final.get("tool_calls"):
            target = json.dumps(final["tool_calls"], ensure_ascii=False, separators=(",", ":"))
        cur = engine.db.conn.execute(
            "INSERT INTO adapter_training_example(domain_pack_id,input,ideal_output,approved_by,"
            "messages_json,tools_json) VALUES (?,?,?,'user',?,?)",
            (pack_id, first_user, target,
             json.dumps(messages, ensure_ascii=False),
             json.dumps(body.tools, ensure_ascii=False)),
        )
        engine.db.conn.commit()
        return {"training_example_id": int(cur.lastrowid),
                "turns": len(messages), "tools": len(body.tools), "approved": True}

    @app.get("/packs/{pack_id}/tool-trajectories")
    def list_tool_trajectories(pack_id: int):
        """List checked native trajectories without exposing their private text."""
        if engine.db.conn.execute(
            "SELECT 1 FROM domain_pack WHERE id=?", (pack_id,),
        ).fetchone() is None:
            raise HTTPException(404, "workspace not found")
        champion = engine.db.conn.execute(
            "SELECT train_example_ids_json FROM adapter WHERE domain_pack_id=? "
            "AND status='champion' ORDER BY id DESC LIMIT 1", (pack_id,),
        ).fetchone()
        champion_ids = {
            int(value) for value in json.loads(
                champion["train_example_ids_json"] or "[]",
            )
        } if champion is not None else set()
        rows = engine.db.conn.execute(
            "SELECT id,messages_json,tools_json,invalidated,invalidated_reason,"
            "invalidated_at,created_at FROM adapter_training_example "
            "WHERE domain_pack_id=? AND messages_json IS NOT NULL "
            "ORDER BY id DESC", (pack_id,),
        ).fetchall()
        result = []
        for row in rows:
            messages = json.loads(row["messages_json"] or "[]")
            tools = json.loads(row["tools_json"] or "[]")
            final = messages[-1] if messages else {}
            calls = final.get("tool_calls") or []
            result.append({
                "training_example_id": int(row["id"]),
                "turns": len(messages),
                "tools": len(tools),
                "target_kind": "tool_call" if calls else "final_answer",
                "active": not bool(row["invalidated"]),
                "withdrawn_reason": row["invalidated_reason"],
                "withdrawn_at": row["invalidated_at"],
                "created_at": row["created_at"],
                "represented_by_champion": int(row["id"]) in champion_ids,
            })
        return result

    @app.post("/packs/{pack_id}/tool-trajectories/{example_id}/withdraw")
    def withdraw_tool_trajectory(pack_id: int, example_id: int):
        row = engine.db.conn.execute(
            "SELECT id FROM adapter_training_example WHERE id=? AND domain_pack_id=? "
            "AND messages_json IS NOT NULL", (example_id, pack_id),
        ).fetchone()
        if row is None:
            raise HTTPException(404, "checked sequence not found")
        engine.db.conn.execute(
            "UPDATE adapter_training_example SET invalidated=1,"
            "invalidated_reason='owner_withdrawn',invalidated_at=datetime('now') "
            "WHERE id=?", (example_id,),
        )
        engine.db.conn.commit()
        champion = engine.db.conn.execute(
            "SELECT train_example_ids_json FROM adapter WHERE domain_pack_id=? "
            "AND status='champion' ORDER BY id DESC LIMIT 1", (pack_id,),
        ).fetchone()
        champion_ids = {
            int(value) for value in json.loads(
                champion["train_example_ids_json"] or "[]",
            )
        } if champion is not None else set()
        return {"training_example_id": example_id, "active": False,
                "represented_by_champion": example_id in champion_ids}

    @app.post("/packs/{pack_id}/tool-trajectories/{example_id}/restore")
    def restore_tool_trajectory(pack_id: int, example_id: int):
        row = engine.db.conn.execute(
            "SELECT id FROM adapter_training_example WHERE id=? AND domain_pack_id=? "
            "AND messages_json IS NOT NULL", (example_id, pack_id),
        ).fetchone()
        if row is None:
            raise HTTPException(404, "checked sequence not found")
        engine.db.conn.execute(
            "UPDATE adapter_training_example SET invalidated=0,"
            "invalidated_reason=NULL,invalidated_at=NULL WHERE id=?", (example_id,),
        )
        engine.db.conn.commit()
        return {"training_example_id": example_id, "active": True}

    @app.post("/packs/{pack_id}/tool-trajectory-challenges")
    def add_tool_trajectory_challenge(pack_id: int, body: ToolTrajectoryIn):
        """Lock a native next-action trace for evaluation only, never training."""
        if engine.db.conn.execute(
            "SELECT 1 FROM domain_pack WHERE id=?", (pack_id,),
        ).fetchone() is None:
            raise HTTPException(404, "workspace not found")
        messages = body.messages
        if len(messages) < 2 or messages[-1].get("role") != "assistant":
            raise HTTPException(422, "messages must end with the expected assistant action")
        if not any(message.get("role") == "user" for message in messages[:-1]):
            raise HTTPException(422, "trajectory requires a user request before the target")
        offered = {
            str((tool.get("function") or {}).get("name") or "")
            for tool in body.tools if isinstance(tool, dict)
        }
        for call in messages[-1].get("tool_calls") or []:
            name = str(((call.get("function") or {}).get("name")) or "")
            if not name or name not in offered:
                raise HTTPException(422, "expected tool call must match an offered tool")
        first_user = next(
            str(message.get("content") or "") for message in messages
            if message.get("role") == "user"
        )
        target = messages[-1]
        max_new_tokens = _trajectory_target_budget(engine, target)
        rubric = {
            "author": "owner_tool_challenge",
            "max_new_tokens": max_new_tokens,
            "tool_trajectory": {
                "messages": messages[:-1], "tools": body.tools, "target": target,
            },
        }
        task_id = engine.db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id,prompt,reference_deliverable,rubric_json) "
            "VALUES (?,?,?,?)",
            (pack_id, first_user,
             json.dumps(target, ensure_ascii=False),
             json.dumps(rubric, ensure_ascii=False)),
        ).lastrowid
        engine.db.conn.commit()
        return {"task_id": int(task_id), "locked": True,
                "turns": len(messages) - 1, "tools": len(body.tools),
                "max_new_tokens": max_new_tokens}

    @app.post("/packs/{pack_id}/skills")
    def add_skill(pack_id: int, body: SkillIn):
        return engine.extract_skill(pack_id, body.text, name=body.name)

    @app.post("/packs/{pack_id}/validators")
    def add_validator(pack_id: int, body: ValidatorIn):
        """Model/user/agent authors an inner-loop test (PRD §11.5)."""
        return engine.propose_validator(pack_id, body.question_or_task,
                                        body.pass_criteria, author=body.author)

    @app.post("/packs/{pack_id}/formula-tools")
    def add_formula_tool(pack_id: int, body: FormulaToolIn):
        """Compile a bounded expression, verify every supplied example, then install.

        The local model may propose the JSON tree; deterministic verification is the
        only deployment authority. No arbitrary code is accepted or executed.
        """
        compiler = None
        compiler_meta = None
        if body.use_teacher:
            from ..learning.teacher import generate_teacher, teacher_config
            cfg = teacher_config()
            if cfg is None:
                raise HTTPException(409, "No teacher configured — set "
                                         "LEARNING_TEACHER_API_KEY first.")
            calls = []
            def compiler(prompt: str, **kwargs) -> str:
                result = generate_teacher(
                    prompt, cfg, max_tokens=int(kwargs.get("max_new_tokens", 1800)),
                )
                if not result.get("ok"):
                    raise ValueError(f"teacher compiler failed: {result.get('error')}")
                calls.append(result)
                return result["text"]
            compiler_meta = {"provider": "teacher", "configured_model": cfg["model"],
                             "calls": calls}
        try:
            result = engine.learn_formula_tool(
                pack_id, name=body.name, source=body.source,
                examples=body.examples, triggers=body.triggers, unit=body.unit,
                output_label=body.output_label, tolerance=body.tolerance,
                output_type=body.output_type, generate_fn=compiler,
            )
            if compiler_meta is None:
                result["compiler"] = {"provider": "local_model"}
            else:
                calls = compiler_meta.pop("calls")
                result["compiler"] = {
                    **compiler_meta,
                    "model": calls[-1]["model"] if calls else cfg["model"],
                    "calls": len(calls),
                    "cost_usd": round(sum(float(call.get("cost_usd") or 0)
                                          for call in calls), 6),
                }
            return result
        except (ValueError, ArithmeticError) as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.get("/packs/{pack_id}/selftest")
    def selftest(pack_id: int):
        return engine.self_test(pack_id)

    @app.post("/packs/{pack_id}/request_learning")
    def request_learning_ep(pack_id: int, body: LearnRequestIn):
        """Self-directed 'study these' (PRD §10.3). Background only after approval."""
        return engine.request_learning(pack_id, body.topics, documents=body.documents,
                                       approved=body.approved)

    @app.post("/packs/{pack_id}/learn")
    def learn(pack_id: int):
        """The 'study these' / train-and-gate trigger (PRD §6.5, §10.3). Background."""
        jid = engine.runner.enqueue("train", domain_pack_id=pack_id)
        return {"job_id": jid}

    @app.get("/packs/{pack_id}/practice-job")
    def latest_practice_job(pack_id: int):
        """Return the latest single-round practice job for durable UI recovery.

        The browser's in-memory poller disappears on a reload or workspace
        switch, while the background job correctly keeps running.  Exposing the
        latest server-side row lets a nontechnical user recover that status
        without needing to remember a job id.
        """
        pack = engine.db.conn.execute(
            "SELECT id FROM domain_pack WHERE id=?", (pack_id,),
        ).fetchone()
        if pack is None:
            raise HTTPException(404, "workspace not found")
        row = engine.db.conn.execute(
            "SELECT id, type, status, progress, result_json, error, created_at, updated_at "
            "FROM learning_job WHERE domain_pack_id=? AND type='train' "
            "ORDER BY id DESC LIMIT 1",
            (pack_id,),
        ).fetchone()
        return {"job": dict(row) if row is not None else None}

    @app.post("/packs/{pack_id}/train-rounds")
    def train_rounds(pack_id: int, body: TrainRoundsIn):
        """'Watch it learn' — run N iterative learn→gate→measure rounds in the background,
        recording EACH round's whole-system + weights-only score and the honest gate decision
        (deployed / rolled_back / no_examples). Poll GET /train-progress to watch it climb."""
        rounds = max(1, min(int(body.rounds), 6))     # cap at 6 rounds
        engine.train_progress[pack_id] = {"requested": rounds, "rounds": [],
                                          "running": False, "queued": True, "done": False}
        jid = engine.runner.enqueue("train_rounds", domain_pack_id=pack_id,
                                    payload_json=json.dumps({"rounds": rounds}))
        return {"job_id": jid, "rounds": rounds}

    @app.post("/packs/{pack_id}/night-shift")
    def night_shift(pack_id: int, body: NightShiftIn):
        """F54: queue an idle-time self-practice round. The model mutates the
        owner's recent self-specified requests and runs the production loop on
        them; verified repairs accumulate as 'experience' training examples
        (F53). teacher_budget_usd > 0 is the explicit consent for the
        teacher-tail (it spends money and sends tasks to a third party)."""
        payload = {"rounds": max(1, min(int(body.rounds), 32)),
                   "teacher_budget_usd": max(0.0, float(body.teacher_budget_usd))}
        jid = engine.runner.enqueue("night_shift", domain_pack_id=pack_id,
                                    payload_json=json.dumps(payload))
        return {"job_id": jid, **payload}

    @app.get("/packs/{pack_id}/train-progress")
    def train_progress(pack_id: int):
        """Ordered per-round records + running/done flags for the live 'watch it learn' view."""
        prog = engine.train_progress.get(pack_id)
        if prog is None:
            return {"requested": 0, "rounds": [], "running": False, "queued": False, "done": False}
        return prog

    @app.post("/packs/{pack_id}/learn-content")
    def learn_content(pack_id: int, body: LearnContentIn):
        """Add knowledge in one call (Engine.learn): ROUTE each item → PREPARE → APPLY →
        TRAIN+GATE the weights lane → RE-MEASURE. Returns routing (lane transparency), what was
        applied, the gate decision, and the score before/after (the climb). Synchronous: training
        blocks until the gate decides (fine for small/4B; background it for production)."""
        prov = body.provenance if body.provenance in ("owner", "frontier_teacher") else "owner"
        return engine.learn(pack_id, body.items, auto_train=body.auto_train, provenance=prov)

    @app.post("/packs/{pack_id}/ask-teacher")
    def ask_teacher_ep(pack_id: int, body: AskTeacherIn):
        """v304 mode 2: the user's CLICK on the teacher suggestion — the only way an
        escalation ever happens (it spends their API key and sends the question to a
        third-party model). Returns the teacher's answer + a self-contained teachable
        restatement the UI offers to learn (provenance frontier_teacher)."""
        from ..learning.teacher import ask_teacher, teacher_config
        cfg = teacher_config()
        if cfg is None:
            raise HTTPException(409, "No teacher configured — set LEARNING_TEACHER_API_KEY "
                                     "(and optionally LEARNING_TEACHER_MODEL).")
        out = ask_teacher(body.question, cfg)
        if not out.get("ok"):
            raise HTTPException(502, f"teacher call failed: {out.get('error')}")
        out["grounding"] = {"level": "teacher"}
        return out

    @app.post("/adapters/merge")
    def merge(adapter_ids: list[int], deploy: bool = True):
        """Compose domain adapters into one model (PRD §17b)."""
        return engine.merge_adapters(adapter_ids, deploy=deploy)

    @app.get("/jobs/{job_id}")
    def job(job_id: int):
        row = engine.db.conn.execute(
            "SELECT id, type, status, progress, result_json, error FROM learning_job WHERE id=?",
            (job_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "job not found")
        return dict(row)

    return app


def serve_app() -> FastAPI:
    """Factory for real serving (starts the background worker).
    Run: uvicorn learning_core.api.app:serve_app --factory"""
    return create_app(start_worker=True)
