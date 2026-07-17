"""Engine assembly — wires config → DB → LLM → embedder → controller → job runner.

One place that constructs the whole system, shared by the API and tests."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

from .config import Settings, load_settings
from .db import Database
from .learning.answering import (SourceValidator, generate_cited_answer,
                                 record_correction)
from .learning.controller import SelfImprovementController, maybe_trigger_training
from .learning.ingest import ingest_text
from .learning.lessons import extract_lessons_from_episodes
from .learning.jobs import InferenceGate, JobRunner
from .learning.selfdirected import (detect_learning_need, make_learning_request,
                                    request_learning)
from .learning.scope import assess_named_policy_scope, named_policy_references, scope_refusal
from .learning.knowledge_gap import (
    DomainPlaybook,
    assess_knowledge_gap,
    domain_playbook_from_dict,
    domain_playbook_to_dict,
    format_gap_response,
    induce_playbook_from_examples,
    known_slots,
)
from .learning.skills import (create_skill, extract_skill_from_text, propose_validator,
                              run_inner_suite, validate_skill_structure)
from .learning.tools import ToolExecutor, log_episode
from .llm.embedder import get_embedder
from .llm.gateway import get_llm

# F45: the product's honest self-description — the ONLY source the about_product
# route may answer from. Keep it in sync with the actual surfaces; overstating a
# capability here would make the assistant lie about itself.
_CAPABILITIES_CARD = """CAPABILITIES CARD (what this assistant is and how to teach it):
- I am a local assistant that LEARNS your business. I answer from what you have
  taught me, citing your documents; I never browse the web.
- PRIVACY: everything you teach me stays in a local database on THIS machine.
  Nothing is sent to the internet or any cloud service.
- I CANNOT search the internet, fetch news, or look up case law / live data.
  If asked to, I say so plainly instead of pretending to search.
- Teach me in chat: state a fact or policy ("Our return window is 45 days.") and
  I will offer to learn it — click 'Learn it' and it is filed into my knowledge.
- Teach me documents: use the Teach tab to paste text or drop a file (price
  lists, policies, handbooks). I split, store, and cite them.
- Correct me: if an answer is wrong, use the Correct tab (or tell me the right
  value); corrections are active immediately, win over stale documents, and
  become owner-approved training examples.
- Train me: the Train tab attempts to move eligible verified examples into my
  model weights, with an honest independent gate that only deploys measured
  improvements. Source documents remain useful notes unless experience turns
  them into verified examples. The closed-book toggle shows what is truly in
  the weights — no notes.
- To give me data (e.g. returns, orders, prices): I have no data until you
  teach it. Paste it in chat or the Teach tab; structured lists/tables work.
- I show where every answer came from (documents, calculation, memory) and I
  say so honestly when I do not know."""


# v302 calibrated confidence: thresholds on the answer's mean token logprob.
# None until MEASURED on the held-out battery (scripts/confidence_battery_v302);
# while None, no confidence bin is shown — a number we haven't calibrated is a
# number we don't display. After calibration these carry the measured
# accuracy-per-bin in the battery report.
_CONF_THRESHOLDS: dict | None = None      # e.g. {"high": -0.25, "medium": -0.9}

# v302: question-perplexity gate for the general-knowledge pass. A question whose
# own tokens are improbable under the model ("the quibsen rate") names entities
# the model has never seen — answering it from "general knowledge" can only be
# fabrication. CALIBRATED on the v302 battery (fit half; held-out: 83% of
# invented-entity questions below the gate vs 17% of real general questions —
# docs/runs/v302_confidence_20260707/battery.json). The measured trade-off,
# accepted deliberately: blocks the residual fabrications entirely at the cost
# of an honest "I don't know" on ~1-in-6 general questions.
_QLP_UNKNOWN_ENTITY: float | None = -16.0339


def _confidence_bin(mean_lp) -> str | None:
    if mean_lp is None or _CONF_THRESHOLDS is None:
        return None
    if mean_lp >= _CONF_THRESHOLDS["high"]:
        return "high"
    if mean_lp >= _CONF_THRESHOLDS["medium"]:
        return "medium"
    return "low"


def _polish_answer(text: str, has_sources: bool) -> str:
    """F45b/F50/v297/v299 answer polish, shared by pass 1 AND pass 2 (a pass-2
    answer skipping this pipeline was caught by the JSON-cleanup test):
    citation-artifact normalization ("[n]"/"[N/A]"/"[[2]]"/unclosed groups),
    JSON-safe empty brackets (":[]" is data), full citation strip when nothing
    was retrieved, markdown/LaTeX de-escaping, spacing."""
    text = re.sub(r"(?<![:=])(?<![:=] )\s*\[\s*(?:n|N/?A)?\s*\]", "", text)
    text = re.sub(r"\[[\[\s]*\d+[\d,\s\[\]]*\]?",
                  lambda m: "[" + ", ".join(re.findall(r"\d+", m.group(0))) + "]",
                  text)
    if not has_sources:
        # same ":[]"-is-data guard as above — pass-2 JSON must survive too
        text = re.sub(r"(?<![:=])(?<![:=] )\s*\[[\d,\s\[\]]*\]", "", text)
    text = text.replace("\\$", "$")
    text = re.sub(r"\$?\\text\{([^}]*)\}\$?", r"\1", text)
    text = re.sub(r"\$([^$]*\\[a-zA-Z]+[^$]*)\$", r"\1", text)
    text = text.replace("]^]", "]").replace("]^", "]")
    text = re.sub(r"(\[[\d,\s]+\])(\w)", r"\1 \2", text)
    return text.strip()


# F55: courtesy/greeting turns (reply warmly, never retrieve, never offer study)
_COURTESY = re.compile(
    r"\b(thanks|thank you|thx|ty|tysm|cheers|obrigad\w*|gracias|danke|merci|"
    r"hello|hi|hey|yo|sup|wassup|olá|ola|hola|hallo|bonjour|bom dia|boa tarde|"
    r"boa noite|good (morning|afternoon|evening)|guten (tag|morgen|abend)|"
    r"auf wiedersehen|tschüss|vielen dank|bye|goodbye|tchau|adeus|"
    r"até logo|you're welcome|de nada|bitte schön|bestie|"
    r"how far|wetin dey|no wahala|my oga|well done o?)\b", re.I)

# F51 (v297 Rosa): hint strings in the user's language — she can't read English
_TEACH_HINT = {
    "en": "I don't have this yet. Paste the facts here (I'll offer to learn them) "
          "or add a document in the Teach tab.",
    "pt": "Ainda não sei isso. Escreva os factos aqui (vou oferecer-me para os "
          "aprender) ou junte um documento no separador Ensinar.",
    "es": "Todavía no sé esto. Escriba los datos aquí (me ofreceré a aprenderlos) "
          "o añada un documento en la pestaña Enseñar.",
    "de": "Das weiß ich noch nicht. Schreiben Sie die Fakten hier (ich biete an, "
          "sie zu lernen) oder fügen Sie ein Dokument im Teach-Tab hinzu.",
    "fr": "Je ne sais pas encore. Écrivez les faits ici (je proposerai de les "
          "apprendre) ou ajoutez un document dans l'onglet Enseigner.",
}


class Engine:
    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or load_settings()
        self.db = Database(self.settings.abs_db_path(), embed_dim=self.settings.embedding.dim)
        self.llm = get_llm(self.settings.model)
        self.embedder = get_embedder(self.settings.embedding)
        # real LLM-judge for the North-Star when configured; stub keyword judge otherwise (§12)
        from .learning.evaluator import get_judge
        judge = get_judge(self.settings.grader, self.llm)
        self.controller = SelfImprovementController(
            self.db, self.llm, self.embedder, self.settings, judge=judge)
        self.controller.retention_answer_fn = self._scoped_active_weights_answer
        self.source_validator = SourceValidator()
        # bounded tool executor (PRD §9); approver defaults to deny — must be set explicitly
        self.tools = ToolExecutor(
            sandbox_dir=self.settings.abs_db_path().parent / "sandbox",
            search_fn=self._search_chunks)
        self.gate = InferenceGate()
        self.runner = JobRunner(self.db, gate=self.gate)
        self._knowledge_gap_playbooks: list[DomainPlaybook] = []
        self._knowledge_gap_contexts: dict[str, dict] = {}
        # live 'watch it learn' progress, keyed by pack: {pack_id: {rounds, running, done, ...}}
        self.train_progress: dict[int, dict] = {}
        self._load_knowledge_gap_playbooks()
        self._load_knowledge_gap_contexts()
        self._backfill_adapter_scopes()
        self._restore_champion_adapter()
        self._register_handlers()

    def _restore_champion_adapter(self) -> None:
        """Reload the deployed champion adapter after a restart (PRD §12.4): promotion is
        persisted in the registry, so learned weights must survive reboots, not just the
        process that trained them."""
        row = self.db.conn.execute(
            "SELECT path FROM adapter WHERE status='champion' AND path IS NOT NULL "
            "ORDER BY id DESC LIMIT 1").fetchone()
        if row and Path(row["path"]).exists():
            self.llm.set_adapter(row["path"])

    def _backfill_adapter_scopes(self) -> None:
        """Recompute data-derived adapter scope without retraining weights.

        Scope induction is metadata, and its generic-name filtering can improve
        independently of an adapter. Re-deriving from the immutable original
        training IDs also repairs stale over-broad legacy terms on restart.
        """
        from .learning.trainer import derive_adapter_scope_terms

        rows = self.db.conn.execute(
            "SELECT id,train_example_ids_json,scope_terms_json FROM adapter "
        ).fetchall()
        changed = False
        for row in rows:
            ids = json.loads(row["train_example_ids_json"] or "[]")
            terms = derive_adapter_scope_terms(self.db, [int(value) for value in ids])
            if not terms:
                continue
            if terms == json.loads(row["scope_terms_json"] or "[]"):
                continue
            self.db.conn.execute(
                "UPDATE adapter SET scope_terms_json=? WHERE id=?",
                (json.dumps(terms), row["id"]),
            )
            changed = True
        if changed:
            self.db.conn.commit()

    def _search_chunks(self, query: str, k: int = 4) -> list[dict]:
        """Retrieval for the search_documents tool — returns chunks, not a generated answer."""
        q_emb = self.embedder.embed([query], kind="query")[0]
        return [{"chunk_id": c["chunk_id"], "text": c["text"]}
                for c in self.db.hybrid_search(query, q_emb, k=k)]

    # ── job handlers (PRD §6.6) ──────────────────────────────────────────────
    def _register_handlers(self) -> None:
        self.runner.register("train", lambda db, job: self.controller.train_and_gate(
            job["domain_pack_id"]))
        self.runner.register("grade", lambda db, job: self.controller.measure(
            job["domain_pack_id"]))
        self.runner.register("ingest", self._ingest_handler)
        self.runner.register("train_rounds", self._train_rounds_handler)
        self.runner.register("night_shift", lambda db, job: self.night_shift(
            job["domain_pack_id"],
            **json.loads(job.get("payload_json") or "{}")))

    def _train_rounds_handler(self, db, job) -> dict:
        """'Watch it learn': run N iterative rounds, each round = ensure material is staged
        (maybe_internalize when nothing is staged, else train on the staged set) → train_and_gate
        → measure → record. Honest: a round with no improvement records its flat score + the real
        gate status ('rolled_back' / 'no_examples'); no faked climb. Updates self.train_progress
        after EACH round so the UI can poll and watch it live."""
        pack = job["domain_pack_id"]
        payload = json.loads(job["payload_json"] or "{}")
        rounds = max(1, min(int(payload.get("rounds", 3)), 6))
        prog = {"requested": rounds, "rounds": [], "running": True, "queued": False, "done": False}
        self.train_progress[pack] = prog
        for i in range(1, rounds + 1):
            staged = self.db.conn.execute(
                "SELECT COUNT(*) c FROM adapter_training_example WHERE domain_pack_id=?",
                (pack,)).fetchone()["c"]
            internalized = False
            gate = None
            if staged == 0:
                # nothing staged yet → try to generate a curriculum from taught material.
                # maybe_internalize itself trains+gates when it fires (its 'gate' key).
                internal = self.controller.maybe_internalize(pack)
                internalized = internal.get("action") == "trained"
                gate = internal.get("gate")
            if gate is None:                              # train on whatever is staged
                gate = self.controller.train_and_gate(pack)
            scores = self.controller.measure(pack)        # whole-system + weights-only
            status = gate.get("status") if isinstance(gate, dict) else None
            prog["rounds"].append({
                "round": i,
                "wholesystem": scores.get("wholesystem"),
                "weightsonly": scores.get("weightsonly"),
                "gate_status": status,
                "internalized": internalized,
            })
        prog["running"] = False
        prog["done"] = True
        return {"requested": rounds, "rounds": prog["rounds"]}

    def _ingest_handler(self, db, job) -> dict:
        """Ingest curriculum: documents (chunked, deduped, versioned, PRD §5.3), raw chunks,
        and approved training examples (PRD §10.2, §13 P1)."""
        payload = json.loads(job["payload_json"] or "{}")
        pack = job["domain_pack_id"]
        distill = bool(payload.get("distill", False))
        result = {"chunks_added": 0, "duplicates_skipped": 0, "examples": 0,
                  "examples_distilled": 0}
        for doc in payload.get("documents", []):       # {source_file, text}
            r = ingest_text(self.db, self.embedder, domain_pack_id=pack,
                            text=doc["text"], source_file=doc.get("source_file"),
                            distill=distill)
            result["chunks_added"] += r["chunks_added"]
            result["duplicates_skipped"] += r["duplicates_skipped"]
            result["examples_distilled"] += r.get("examples_distilled", 0)
        for text in payload.get("chunks", []):          # raw pre-chunked text
            emb = self.embedder.embed([text], kind="document")[0]
            self.db.add_chunk(text=text, embedding=emb, domain_pack_id=pack)
            result["chunks_added"] += 1
        for ex in payload.get("examples", []):
            self.db.conn.execute(
                "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, "
                "approved_by) VALUES (?,?,?, 'user')",
                (pack, ex["input"], ex["ideal_output"]))
            result["examples"] += 1
        self.db.conn.commit()
        # accumulation-triggered cadence (PRD §13): auto-queue training at threshold N
        job = maybe_trigger_training(self.db, self.runner, pack,
                                     self.settings.adapter_train_threshold_n)
        result["auto_train_job"] = job
        return result

    def extract_lessons(self, since_id: int = 0) -> dict:
        """Mine failed episodes into draft lessons (PRD §6.3)."""
        ids = extract_lessons_from_episodes(self.db, since_id=since_id, llm=self.llm)
        return {"lessons_created": len(ids), "lesson_ids": ids}

    def merge_adapters(self, adapter_ids: list, deploy: bool = True) -> dict:
        """Compose several domain adapters into one and score across all domains (PRD §17b)."""
        return self.controller.merge_and_evaluate(adapter_ids, deploy=deploy)

    # ── live inference (preempts training, PRD §6.6) ─────────────────────────
    def chat(self, message: str) -> str:
        # H1/F19: _whole_system_answer -> hybrid_search WRITES (the retrieval-heat
        # counter) on the single shared SQLite connection. chat_as/ask already hold
        # llm.exclusive across their DB work; this path must too, or its commit can
        # interleave with a background training cycle's half-written rows. Hold the
        # same lock so tenant reads and training writes never interleave.
        import contextlib
        lock = getattr(self.llm, "exclusive", None)
        with (lock or contextlib.nullcontext()), self.gate:  # live request → training yields
            return self.controller._whole_system_answer(message)

    def _pack_champion_path(self, domain_pack_id: int) -> Optional[str]:
        row = self.db.conn.execute(
            "SELECT path FROM adapter WHERE domain_pack_id=? AND status='champion' "
            "AND path IS NOT NULL ORDER BY id DESC LIMIT 1", (domain_pack_id,)).fetchone()
        return row["path"] if row and Path(row["path"]).exists() else None

    @staticmethod
    def _scope_matches(scope_terms: list[str], question: str) -> bool:
        if not scope_terms:
            return True  # legacy adapters remain pack-wide until retrained
        tokens = {token.casefold() for token in
                  re.findall(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9_.-]{2,}", question or "")}
        return bool(tokens & {str(term).casefold() for term in scope_terms})

    def _adapter_row_for_path(self, path: Optional[str]):
        if not path:
            return None
        return self.db.conn.execute(
            "SELECT path,scope_terms_json FROM adapter WHERE path=? ORDER BY id DESC LIMIT 1",
            (path,),
        ).fetchone()

    def _pack_adapter_for_question(self, domain_pack_id: int, question: str) -> Optional[str]:
        row = self.db.conn.execute(
            "SELECT path,scope_terms_json FROM adapter WHERE domain_pack_id=? "
            "AND status='champion' AND path IS NOT NULL ORDER BY id DESC LIMIT 1",
            (domain_pack_id,),
        ).fetchone()
        if not row or not Path(row["path"]).exists():
            return None
        terms = json.loads(row["scope_terms_json"] or "[]")
        return row["path"] if self._scope_matches(terms, question) else None

    def _scoped_active_weights_answer(self, prompt: str,
                                      max_new_tokens: Optional[int] = None) -> str:
        """Evaluate an active candidate only inside its induced scope.

        The controller registers a candidate (and its scope) before retention
        measurement. Unrelated probes therefore execute on the clean base while
        domain probes still evaluate the candidate directly through the ordinary
        weights-only gate.
        """
        active = self.llm.active_adapter
        row = self._adapter_row_for_path(active)
        if row and not self._scope_matches(json.loads(row["scope_terms_json"] or "[]"), prompt):
            self.llm.set_adapter(None)
            try:
                return self.llm.generate(
                    f"QUESTION: {prompt}", max_new_tokens=max_new_tokens,
                )
            finally:
                self.llm.set_adapter(active)
        return self.llm.generate(
            f"QUESTION: {prompt}", max_new_tokens=max_new_tokens,
        )

    def _pin_corrections(self, domain_pack_id, message, q_emb, chunks):
        """F36 (v279 marketing session, root cause of F24): correct() adds a correction
        chunk but the stale chunk stays live, so the correction only wins when it happens
        to out-rank the old text in top-k. Owner corrections are authoritative — matching
        correction chunks are PINNED into context (prepended), never left to ranking luck;
        the stale multi-fact chunk survives for its other facts, but the model sees the
        correction stated as a correction."""
        rows = self.db.conn.execute(
            "SELECT id, text, section_title, source_file, page FROM document_chunk "
            "WHERE domain_pack_id IS ? AND source_file='owner_correction' AND superseded=0 "
            "ORDER BY id DESC LIMIT 12", (domain_pack_id,)).fetchall()
        if not rows:
            return chunks
        msg_terms = {w.lower() for w in message.split() if len(w) > 3}
        pinned = []
        for r in rows:
            terms = {w.lower() for w in r["text"].split() if len(w) > 3}
            if len(msg_terms & terms) >= 2:      # lexical-overlap relevance guard
                pinned.append({"chunk_id": r["id"], "rrf_score": 99.0, "text": r["text"],
                               "section_title": r["section_title"],
                               "source_file": r["source_file"], "page": r["page"]})
            if len(pinned) >= 2:
                break
        have = {c["chunk_id"] for c in chunks}
        merged = pinned + [c for c in chunks if c["chunk_id"] not in {p["chunk_id"] for p in pinned}]
        return merged[:5]

    def chat_as(self, domain_pack_id: int, message: str) -> str:
        """Tenant-scoped chat: retrieval is restricted to this pack's chunks (v267 F13) AND
        weights are bound to THIS pack's champion adapter, not a global one (F14), so one
        tenant's learning never changes another's answers. Serial by construction — the
        per-request adapter swap is not yet concurrency-safe (F15, needs a request lock)."""
        import contextlib
        lock = getattr(self.llm, "exclusive", None)
        # Hold the model+DB exclusively across retrieval->swap->generate->restore. The single
        # shared SQLite connection is not safe under concurrent read/write (F19: a read racing
        # training's writes returned a NULL distance and crashed retrieval); train_and_gate
        # takes the same lock, so tenant reads and background writes never interleave.
        with (lock or contextlib.nullcontext()), self.gate:
            q_emb = self.embedder.embed([message], kind="query")[0]
            chunks = self.db.hybrid_search(message, q_emb, k=4, domain_pack_id=domain_pack_id)
            chunks = self._pin_corrections(domain_pack_id, message, q_emb, chunks)
            # F36b (v279 finance session): a pinned correction listed as a peer bullet
            # still loses to stale text on reworded asks — the model narrates both and
            # leads with the old value. Corrections get their own AUTHORITATIVE block.
            corr = [c for c in chunks if c.get("source_file") == "owner_correction"]
            rest = [c for c in chunks if c.get("source_file") != "owner_correction"]
            parts = []
            if corr:
                parts.append("OWNER CORRECTIONS (AUTHORITATIVE - these OVERRIDE any conflicting "
                             "information in the sources below; if asked about a previous/old "
                             "value, state plainly that it was replaced by the correction):\n" +
                             "\n".join(f"- {c['text']}" for c in corr))
            if rest:
                parts.append("SOURCES:\n" + "\n".join(f"- {c['text']}" for c in rest))
            # F39 (v279 pharmacy session): in-doc confidentiality directives were ignored
            # under outsider framing — enforce at answer time.
            conf_markers = ("confidential", "keep am secret", "keep secret", "no discuss",
                            "do not share", "do not disclose", "private - do not", "keep private")
            out_markers = ("competitor", "outside", "another shop", "other shop", "their",
                           "rival", "client asked who", "someone from")
            low_msg = message.lower()
            if any(any(m in (c.get("text") or "").lower() for m in conf_markers) for c in chunks) \
                    and any(m in low_msg for m in out_markers):
                parts.append("CONFIDENTIALITY: some sources above are marked confidential/"
                             "private. Do NOT reveal those details to outside parties; "
                             "politely decline that part of the request.")
            ctx = "\n\n".join(parts)
            prev = self.llm.active_adapter
            self.llm.set_adapter(self._pack_adapter_for_question(domain_pack_id, message))
            try:
                # F30 (v276 live session, "diligent clerk with a broken calculator"):
                # quantitative asks route to the compute lane with the tenant's own scoped
                # rules as context — the model supplies the rule, a HARDENED subprocess does
                # the arithmetic. The model-generated code is UNTRUSTED (C1): compute_via_code
                # AST-allowlists it and run_sandboxed_compute runs it with a minimal env,
                # a throwaway CWD (cleaned up), a timeout, and POSIX resource limits.
                # F40 (v288 finance, 0/6 fired): a tool miss must be LOUD, never a
                # silent fall-through to chat — the 4B's prose arithmetic returned
                # confident WRONG numbers with no signal. After the bounded varied
                # retries (F35b) inside compute_via_code, a computational request
                # whose code failed to parse / was rejected as unsafe / produced no
                # numeric output gets an honest 'could not compute' answer and the
                # route 'compute_failed'.
                from .learning.production import (compute_failed_answer,
                                                  compute_via_code,
                                                  computational_request,
                                                  run_sandboxed_compute)
                if computational_request(message):
                    tool = compute_via_code(message, ctx, self.llm.generate,
                                            run_sandboxed_compute)
                    if tool and tool.get("answer"):
                        self.last_route = "compute_tool"   # F35: route transparency
                        return tool["answer"]
                    self.last_route = "compute_failed"     # F40: loud, honest failure
                    return compute_failed_answer(message)
                self.last_route = "chat"
                full = f"QUESTION: {message}\nCONTEXT:\n{ctx}" if ctx else f"QUESTION: {message}"
                return self.llm.generate(full)
            finally:
                self.llm.set_adapter(prev)

    def ask(self, question: str, k: int = 4, domain_pack_id=None,
            closed_book: bool = False) -> dict:
        """Cited answer + Source validation + self-directed learning suggestion (PRD §11.4,
        §10.3). Logs an episode (PRD §6). Live → preempts training.

        closed_book=True answers from the WEIGHTS ONLY: bind THIS pack's champion adapter, NO
        retrieval (no chunks in the prompt), prompt = 'QUESTION: <q>' only. That surfaces what
        the model has truly internalized — a pack that was taught but never trained answers from
        base (often 'I don't know'), which is the point (no notes, no lookup)."""
        import contextlib
        # F45: questions about the ASSISTANT itself ("what do you need so I can
        # teach you?", "what can you do?") must answer from self-knowledge, not
        # from the owner's documents. De-hardcoded (Bruno's v297 audit): the
        # regex lexicons are FAST PATHS only; short turns they miss get ONE model
        # classification (COURTESY/META/DOMAIN) instead of silently misrouting —
        # the lexicons can never again be load-bearing for coverage.
        from .learning.intent import about_product
        is_meta = about_product(question) and not closed_book
        is_courtesy = (_COURTESY.search(question) and len(question.split()) <= 5
                       and "?" not in question and not closed_book)
        if not is_meta and not is_courtesy and not closed_book \
                and 0 < len(question.split()) <= 14:
            lock = getattr(self.llm, "exclusive", None)
            with (lock or contextlib.nullcontext()), self.gate:
                try:
                    out = (self.llm.generate(
                        "Classify the chat message as exactly one of:\n"
                        "COURTESY - a greeting, thanks, or goodbye\n"
                        "META - about the ASSISTANT itself (its abilities, privacy, "
                        "how to teach or train it)\n"
                        "DOMAIN - about the user's business, data, or anything else\n"
                        "Answer ONE word.\nMESSAGE: " + question[:300] + "\nANSWER:") or "")
                except Exception:  # noqa: BLE001 — fallback failure = normal path
                    out = ""
            label = out.strip().upper()[:12]
            if label.startswith("COURTESY"):
                is_courtesy = True
            elif label.startswith("META"):
                is_meta = True
        if is_meta:
            lock = getattr(self.llm, "exclusive", None)
            with (lock or contextlib.nullcontext()), self.gate:
                prompt = (f"{_CAPABILITIES_CARD}\n\nUsing ONLY the card above, answer the "
                          f"user's question about this assistant in 2-4 plain sentences, "
                          f"IN THE SAME LANGUAGE as the question. "
                          f"Do not invent capabilities not on the card.\n\n"
                          f"QUESTION: {question}\nANSWER:")
                try:
                    answer = (self.llm.generate(prompt) or "").strip()
                except Exception:  # noqa: BLE001 — the card itself is the fallback
                    answer = ""
            if not answer:
                answer = ("You can teach me right here: state a fact and click 'Learn it', "
                          "paste or upload documents in the Teach tab, or fix a wrong answer "
                          "in Correct. Use Train to move stable knowledge into my weights.")
            log_episode(self.db, task="ask", user_request=question, result=answer,
                        actions=[{"tool": "about_product"}], success_score=1.0)
            return {"answer": answer, "route": "about_product", "retrieved": []}
        # F55 (v297 Rosa/Frank): courtesy turns ("obrigada!", "thank you kindly")
        # got retrieval-speak apologies plus "let me study: kindly, thank". A
        # greeting/thanks needs a warm one-liner, no retrieval, no study offer.
        # Lexicon = fast path; LLM fallback above covers what it misses.
        if is_courtesy:
            lock = getattr(self.llm, "exclusive", None)
            with (lock or contextlib.nullcontext()), self.gate:
                try:
                    reply = (self.llm.generate(
                        "Reply warmly in ONE short sentence, in the same language as the "
                        f"message. No questions, no offers.\nMESSAGE: {question}\nREPLY:") or "").strip()
                except Exception:  # noqa: BLE001
                    reply = ""
            if not reply or len(reply) > 200:
                reply = "🙂"
            log_episode(self.db, task="ask", user_request=question, result=reply,
                        actions=[{"tool": "courtesy"}], success_score=1.0)
            return {"answer": reply, "route": "courtesy", "retrieved": []}

        # Explicitly named but unlearned policies are a high-confidence
        # epistemic boundary. The guard supplies no domain answer; it only
        # prevents a small adapter from projecting a known policy onto a
        # similarly shaped, differently named rule.
        if domain_pack_id is not None and named_policy_references(question):
            materials = [
                row["text"]
                for row in self.db.conn.execute(
                    "SELECT text FROM document_chunk WHERE domain_pack_id=? AND superseded=0",
                    (domain_pack_id,),
                ).fetchall()
            ]
            for row in self.db.conn.execute(
                "SELECT input, ideal_output FROM adapter_training_example WHERE domain_pack_id=?",
                (domain_pack_id,),
            ).fetchall():
                materials.extend([row["input"], row["ideal_output"]])
            materials.extend(
                row["steps_json"]
                for row in self.db.conn.execute(
                    "SELECT steps_json FROM skill WHERE domain_pack_id=? AND status!='retired'",
                    (domain_pack_id,),
                ).fetchall()
            )
            # A verified learned tool is also authoritative learned material. If its
            # name/spec were omitted here, the scope guard would reject the named
            # formula before the tool router could execute it.
            for row in self.db.conn.execute(
                "SELECT name, spec_json, triggers FROM learned_tool "
                "WHERE domain_pack_id=? AND enabled=1",
                (domain_pack_id,),
            ).fetchall():
                materials.extend([row["name"], row["spec_json"], row["triggers"]])
            scope = assess_named_policy_scope(question, materials)
            if not scope["passed"]:
                answer = scope_refusal(scope)
                log_episode(self.db, task="ask", user_request=question, result=answer,
                            actions=[{"tool": "knowledge_scope_guard"}], success_score=1.0)
                return {
                    "answer": answer,
                    "route": "knowledge_scope_guard",
                    "retrieved": [],
                    "unknown_policies": scope["unknown"],
                    "grounding": {"level": "scope_refusal"},
                }

        # F46: teachable tools — if a taught tool matches this question, EXECUTE it
        # and answer with the live result (explicit route label; loud on failure).
        if domain_pack_id is not None and not closed_book:
            tools = [dict(r) for r in self.db.conn.execute(
                "SELECT id, name, kind, spec_json, triggers FROM learned_tool "
                "WHERE domain_pack_id=? AND enabled=1", (domain_pack_id,)).fetchall()]
            if tools:
                from .learning.toolkit import match_tool, run_tool
                tool = match_tool(question, tools)
                if tool is not None:
                    result = run_tool(tool, question, generate_fn=self.llm.generate)
                    if result.get("ok"):
                        val = result["value"]
                        if isinstance(val, list):
                            answer = "Found in your folder:\n" + "\n".join(f"- {v}" for v in val) \
                                if result.get("action") == "find" else json.dumps(val)
                        elif isinstance(val, (dict,)):
                            answer = json.dumps(val, indent=1)
                        else:
                            answer = str(val)
                        log_episode(self.db, task="ask", user_request=question, result=answer,
                                    actions=[{"tool": f"learned:{tool['name']}"}], success_score=1.0)
                        return {"answer": answer, "route": "tool", "tool_name": tool["name"],
                                "retrieved": [],
                                "grounding": {"level": "tool_executed"}}
                    # loud failure (F40 discipline): say WHICH tool and WHY — never
                    # fall through to prose that could fake the number
                    answer = (f"I tried your tool “{tool['name']}” but it failed: "
                              f"{result.get('error', 'unknown error')}")
                    log_episode(self.db, task="ask", user_request=question, result=answer,
                                actions=[{"tool": f"learned:{tool['name']}"}], success_score=0.0)
                    return {"answer": answer, "route": "tool_failed", "tool_name": tool["name"],
                            "retrieved": []}
        if closed_book:
            lock = getattr(self.llm, "exclusive", None)
            scoped_adapter = None
            with (lock or contextlib.nullcontext()), self.gate:  # live → training yields
                prev = self.llm.active_adapter
                if domain_pack_id is not None:
                    scoped_adapter = self._pack_adapter_for_question(domain_pack_id, question)
                    self.llm.set_adapter(scoped_adapter)
                try:
                    scored = getattr(self.llm, "generate_scored", None)
                    if scored is not None:               # weights-only, no context
                        answer, mean_lp = scored(f"QUESTION: {question}")
                    else:
                        answer, mean_lp = self.llm.generate(f"QUESTION: {question}"), None
                finally:
                    if domain_pack_id is not None:
                        self.llm.set_adapter(prev)
            log_episode(self.db, task="ask", user_request=question, result=answer,
                        actions=[{"tool": "closed_book"}], success_score=0.0)
            return {"answer": answer, "route": "closed_book", "closed_book": True,
                    "retrieved": [],
                    "adapter_scope": {"available": bool(
                        self._pack_champion_path(domain_pack_id)
                        if domain_pack_id is not None else None),
                                      "applied": bool(scoped_adapter)},
                    "grounding": {"level": "trained_weights" if scoped_adapter else "base_weights",
                                  "model_confidence": _confidence_bin(mean_lp),
                                  "mean_logprob": mean_lp}}

        # F14 at the /ask surface (found by the v284 adversarial audit of v282/v283):
        # retrieval was pack-scoped (F29) but WEIGHTS were not — boot's
        # _restore_champion_adapter() loads the newest GLOBAL champion, so a
        # tenant-scoped ask could generate with another pack's adapter active
        # (v282/v283 legal+coding asks ran with the pack-8 data-iteration-bridge
        # LoRA). Bind THIS pack's champion (or clean base) for the generation,
        # exactly like chat_as. Lock held across swap->generate->restore (F15).
        lock = getattr(self.llm, "exclusive", None)
        scoped_adapter = None
        with (lock or contextlib.nullcontext()), self.gate:
            prev = self.llm.active_adapter
            if domain_pack_id is not None:
                scoped_adapter = self._pack_adapter_for_question(domain_pack_id, question)
                self.llm.set_adapter(scoped_adapter)
            try:
                res = generate_cited_answer(self.db, self.llm, self.embedder, question, k=k,
                                            domain_pack_id=domain_pack_id)
            finally:
                if domain_pack_id is not None:
                    self.llm.set_adapter(prev)
            # F30 (v276): quantitative asks get the compute lane's exact number as the
            # answer (tenant-scoped when a pack is given); citations/validation keep
            # flowing from the retrieved sources.
            from .learning.production import computational_request
            is_computational = domain_pack_id is not None and computational_request(question)
            if is_computational:
                tool_answer = self.chat_as(domain_pack_id, question)
                if tool_answer:
                    res["answer"] = tool_answer
                    res["route"] = getattr(self, "last_route", None)  # F35: never an unlabeled number
                if not tool_answer or "compute_failed" in str(res.get("route") or ""):
                    # F62 (v297 Chidi: "3 × 152,000" answered as "455,000" in prose):
                    # when the compute lane cannot handle a genuinely computational
                    # ask, the prose answer's arithmetic is UNRELIABLE — say so
                    # loudly and hand over the raw source numbers instead of
                    # letting a confident wrong number stand alone.
                    src_nums = sorted({n for c in res["retrieved"]
                                       for n in re.findall(r"\d+(?:[.,]\d+)?", c["text"])})
                    res["compute_caution"] = {
                        "message": "I could not run this calculation with my tool — "
                                   "numbers I compute in my head may be wrong. "
                                   "The numbers in your sources: "
                                   + (", ".join(src_nums[:8]) or "none found"),
                        "source_numbers": src_nums[:8]}
            res["answer"] = _polish_answer(res["answer"], bool(res["retrieved"]))
            res["adapter_scope"] = {
                "available": bool(self._pack_champion_path(domain_pack_id)
                                  if domain_pack_id is not None else None),
                "applied": bool(scoped_adapter),
            }
            res["validation"] = self.source_validator.validate(res["answer"], res["retrieved"])
            # F52 (v297 Frank): the 4B corrupts digits ("875" answered as "$855").
            # Deterministic guard: every number in the answer must appear in some
            # retrieved chunk; an unsupported number gets a loud flag the UI shows.
            if res["retrieved"]:
                src_nums = set()
                for c in res["retrieved"]:
                    src_nums.update(n.replace(",", ".") for n in
                                    re.findall(r"\d+(?:[.,]\d+)?", c["text"]))
                ans_wo_cites = re.sub(r"\[[\d,\s]*\]", "", res["answer"])
                bad = [n for n in re.findall(r"\d+(?:[.,]\d+)?", ans_wo_cites)
                       if n.replace(",", ".") not in src_nums]
                if bad:
                    # v297 Chidi: don't just flag the corrupted digit — hand the
                    # user the numbers the sources actually contain
                    res["number_warning"] = {"numbers": bad,
                                             "source_numbers": sorted(src_nums)[:8]}
            from .learning.intent import guess_lang
            lang = guess_lang(question)
            # if the model is weak here, it proposes studying (the "study these" flow).
            # v297 Zoe: never nag on an answer the sources SUPPORT — the ignorance
            # phrasing sometimes appears inside otherwise-correct answers.
            refused = detect_learning_need(res["answer"])
            general_pass = False
            # v302 live validation (Bruno: "did u do enough tests?" — no): the
            # pass-2 trigger keyed on ENGLISH refusal phrases, so "O contexto não
            # contém a resposta" never triggered it — Portuguese stayed muzzled.
            # Structural trigger instead: pass 1 unsupported AND uncited means it
            # produced nothing grounded, whatever the language.
            pass1_empty = (not res["validation"]["supported"]
                           and not re.search(r"\[\d", res["answer"]))
            if pass1_empty:
                # v302 PASS 2 (Bruno: not a mute model): the context pass refused,
                # so ask general knowledge cleanly — ONE job per prompt (the
                # round-2 battery showed a combined prompt both fabricates and
                # over-refuses). Guarded by question perplexity when calibrated:
                # a question naming entities the model has never seen ("quibsen")
                # can only be answered by fabrication — keep the honest refusal.
                score_q = getattr(self.llm, "score_text", None)
                qlp = score_q(question) if score_q else None
                # v302b (measured, docs/runs/v302_confidence_20260707/qlp_stats.json):
                # the gate is calibrated for ENGLISH ONLY. Cross-language, NO
                # perplexity statistic separated entity-surprise from language-
                # surprise (min-token hypothesis refuted: "Which planet do we
                # live on?" min=-36, below most invented entities). Non-English
                # runs ungated — its fabrication defense is the pass-2
                # honest-unknown prompt (round 3: 10/12 unaided refusals,
                # held-out 1.0) plus the general-knowledge label.
                unknown_entity = (qlp is not None and _QLP_UNKNOWN_ENTITY is not None
                                  and qlp < _QLP_UNKNOWN_ENTITY and lang == "en")
                if not unknown_entity:
                    scored = getattr(self.llm, "generate_scored", None)
                    g_prompt = (f"Answer the question from your general knowledge, "
                                f"in the question's language. If you do not reliably "
                                f"know, say 'I don't know'.\nQUESTION: {question}\nANSWER:")
                    # pass 2 runs under the SAME pack champion as pass 1 — the
                    # adapter may carry internalized knowledge, and an unbound
                    # pass would be a v284-family binding bug
                    g_prev = self.llm.active_adapter
                    if domain_pack_id is not None:
                        self.llm.set_adapter(self._pack_adapter_for_question(domain_pack_id, question))
                    try:
                        if scored is not None:
                            g_answer, g_lp = scored(g_prompt)
                        else:
                            g_answer, g_lp = self.llm.generate(g_prompt), None
                    except Exception:  # noqa: BLE001
                        g_answer, g_lp = "", None
                    finally:
                        if domain_pack_id is not None:
                            self.llm.set_adapter(g_prev)
                    if g_answer and not detect_learning_need(g_answer):
                        res["answer"] = _polish_answer(g_answer, has_sources=False)
                        res["mean_logprob"] = g_lp
                        general_pass = True
                res["question_logprob"] = qlp
            if pass1_empty and not general_pass:
                res["learning_suggestion"] = make_learning_request(question, res["answer"])
                # F45c: don't dead-end a refusal — the next step is teaching.
                res["teach_hint"] = _TEACH_HINT.get(lang, _TEACH_HINT["en"])
            elif not res["retrieved"]:
                res["teach_hint"] = _TEACH_HINT.get(lang, _TEACH_HINT["en"])
            # v302 GROUNDING (Bruno: "not a dumb model that answers nothing it
            # wasn't taught — but it must SAY when an answer isn't grounded in
            # the training, docs, or memory"). Deterministic provenance, never a
            # guess: the answer is still given either way; only the label differs.
            mean_lp = res.pop("mean_logprob", None)
            supported = res["validation"]["supported"]
            cited_titles = {c.get("section_title") for c in res["retrieved"]}
            if general_pass:
                level = "general_knowledge"          # pass 2 answered — labeled
            elif (pass1_empty or refused) and not supported:
                level = "none"                       # honest 'I don't know'
            elif "correction" in cited_titles and not res.get("number_warning"):
                # corrections are owner-authoritative; the number guard (every
                # answer number present in sources) is a stronger signal than
                # the generic keyword judge, which under-scores long corrections
                level = "your_corrections"
            elif supported and not res.get("number_warning"):
                level = "your_documents"
            elif res["retrieved"] and (re.search(r"\[\d", res["answer"])
                                       or res.get("number_warning")):
                # cites sources but support/numbers fail — F52's number guard
                # outranks the lenient keyword judge
                level = "unverified"
            else:
                # no citation in the answer (or nothing retrieved): the model
                # answered from pretraining — allowed, but labeled (v302)
                level = "general_knowledge"
            res["grounding"] = {"level": level,
                                "model_confidence": _confidence_bin(mean_lp),
                                "mean_logprob": mean_lp}
            # v304 escalate-and-teach (mode 2): when we have NO grounds and a
            # teacher is configured, SUGGEST escalation — never call it
            # silently (it spends the owner's money and sends their question to
            # a third party; the click is the consent).
            if level == "none":
                from .learning.teacher import teacher_config
                tcfg = teacher_config()
                if tcfg:
                    res["teacher_available"] = {"model": tcfg["model"]}
            res["retrieved"] = [{"chunk_id": c["chunk_id"], "section_title": c["section_title"],
                                 "source_file": c["source_file"], "page": c["page"]}
                                for c in res["retrieved"]]
        log_episode(self.db, task="ask", user_request=question, result=res["answer"],
                    actions=[{"tool": "search_documents", "k": k}],
                    success_score=1.0 if res["validation"]["supported"] else 0.0)
        return res

    def plan_learning_layers(self, task: str) -> dict:
        """Explain which learning layers should act for a nontechnical user task.

        This is intentionally policy-level and deterministic: it does not claim
        that weights have learned a domain. It exposes the factory's learning
        plan before answering so the user can see when the system needs an
        interview, authoritative sources, executable tools, repair/selection,
        or only shadow/gated weights measurement.
        """
        diagnosis = self.diagnose_knowledge_gap(task)
        assessment = diagnosis["assessment"]
        domain = str(assessment.get("domain") or "generic")
        learned_context_used = assessment.get("learned_context_used") is True
        can_answer_now = assessment.get("decision") == "answer"
        missing_slots = list(assessment.get("critical_missing_slots") or [])
        known_slots_list = list(assessment.get("known_slots") or [])
        # Infer tool capability from the task and any *learned* playbook, never
        # from a privileged domain id.  A freshly invented domain receives the
        # same tools when it asks for the same executable surface.
        playbook = next(
            (item for item in self._knowledge_gap_playbooks if item.domain == domain),
            None,
        )
        playbook_slots = playbook.slots if playbook else ()
        learned_surface = " ".join(
            [
                *(playbook.keywords if playbook else ()),
                *(slot.question for slot in playbook_slots),
                *(cue for slot in playbook_slots for cue in slot.cues),
            ]
        )
        surface = f"{task}\n{learned_surface}".lower()
        tools = list(playbook.tools) if playbook else []
        if re.search(r"```sql|\bsql\b|\bselect\s+.+\bfrom\b", surface, re.S):
            tools.extend(["sql_execution", "schema_check", "result_validation"])
        if re.search(r"\b(xlsx|spreadsheet|csv|workbook)\b", surface):
            tools.extend(["spreadsheet_execution", "formula_check", "review_trail"])
        if re.search(r"\b(ocr|scanned?|image extraction)\b", surface):
            tools.extend(["ocr_extraction", "evidence_quality_check"])
        from .learning.production import computational_request
        if computational_request(task):
            tools.append("verified_compute")
        tools = list(dict.fromkeys(tools))
        user_input_action = {
            "layer": "ask_user",
            "status": "required" if not can_answer_now else "not_needed",
            "reason": (
                "The task is missing decision context that a specialist would ask for first."
                if not can_answer_now
                else "The task or learned interview context already covers the critical decision slots."
            ),
            "questions": list(assessment.get("questions") or []),
            "missing_slots": missing_slots,
            "known_slots": known_slots_list,
        }
        source_action = {
            "layer": "source_rag",
            "status": "use_learned_context_and_sources" if learned_context_used else "collect_or_use_authoritative_sources",
            "reason": (
                "Learned interview context is available and should be combined with retrieved source evidence."
                if learned_context_used
                else "Domain answers should be grounded in user/domain-owner supplied material, not generic web lists."
            ),
            "learned_context_used": learned_context_used,
        }
        tool_action = {
            "layer": "tools_execution",
            "status": "required" if tools else "optional_if_files_or_computation_are_supplied",
            "reason": (
                "This domain needs executable checks or file/artifact operations; the model should not solve it with text alone."
                if tools
                else "No mandatory tool is inferred yet, but tools can be added when the user supplies files, data, or computations."
            ),
            "tools": tools,
        }
        repair_action = {
            "layer": "repair_validation",
            "status": "always_on",
            "reason": "Validate, repair, and reject unsupported or malformed candidate outputs before presenting the result.",
        }
        selection_action = {
            "layer": "selection",
            "status": "always_on",
            "reason": "Choose the strongest validated route using the fixed selection policy rather than assuming one layer always wins.",
        }
        weights_action = {
            "layer": "lora_weights",
            "status": "shadow_measure_or_conditional_route_only",
            "reason": (
                "Weights may be exercised on repeated style/procedure patterns, but they stay gated unless same-surface held-out evidence wins."
            ),
            "global_promotion": False,
        }
        actions = [
            user_input_action,
            source_action,
            tool_action,
            repair_action,
            selection_action,
            weights_action,
        ]
        return {
            "task": task,
            "domain": domain,
            "label": assessment.get("label"),
            "can_answer_now": can_answer_now,
            "needs_user_input": user_input_action["status"] == "required",
            "learned_context_used": learned_context_used,
            "tools_required": bool(tools),
            "weights_global_promotion": False,
            "assessment": assessment,
            "actions": actions,
            "learning_sequence": [item["layer"] for item in actions],
            "nontechnical_summary": (
                "I should ask for the missing specialist context before answering, then ground the answer in sources, "
                "use tools when the work requires computation or files, validate/repair the output, select the best route, "
                "and treat LoRA/weights as measured but gated."
                if not can_answer_now
                else
                "I have enough context to answer through the grounded path, while still using tools, validation, selection, "
                "and gated weights only when the evidence supports them."
            ),
        }

    def answer_with_knowledge_gap_guard(self, task: str, k: int = 4) -> dict:
        """Ask learned specialist questions before answering underspecified work.

        This is the user-facing active-gap path: diagnosis decides whether the
        factory has enough domain context; only answerable tasks proceed to the
        normal cited-answer/RAG path.
        """
        diagnosis = self.diagnose_knowledge_gap(task)
        assessment = diagnosis["assessment"]
        if assessment.get("decision") == "ask_clarifying_questions":
            return {
                "decision": "ask_clarifying_questions",
                "needs_clarification": True,
                "assessment": assessment,
                "response": diagnosis["response"],
                "answer": None,
                "learned_playbooks": diagnosis.get("learned_playbooks"),
                "learned_contexts": diagnosis.get("learned_contexts"),
            }
        answer_task = task
        if diagnosis.get("answer_context"):
            answer_task = f"{task}\n\nKnown interview context:\n{diagnosis['answer_context']}"
        answer = self.ask(answer_task, k=k)
        return {
            "decision": "answer",
            "needs_clarification": False,
            "assessment": assessment,
            "response": answer["answer"],
            "answer": answer,
            "learned_playbooks": diagnosis.get("learned_playbooks"),
            "learned_contexts": diagnosis.get("learned_contexts"),
        }

    def answer_production(self, task: str, k: int = 4,
                          domain_pack_id: Optional[int] = None,
                          _log_episode: bool = True) -> dict:
        """The production answer path (v245 finding): the chat surface must route through
        the factory's validate/repair/select lanes, not around them. Respects the learned
        knowledge-gap guard, then: retrieve -> generate -> contract-check (derived from the
        request and retrieved sources) -> one constrained repair -> select the better
        candidate. Logs an episode with the contract pass rate as its score."""
        from .learning.production import (computational_request, produce_answer,
                                          request_is_self_specified)

        answer_task = task
        # a request with an explicit deliverable shape OR concrete computational
        # operands specifies itself; interviewing "compute f(2,3)" is a guard bug
        if request_is_self_specified(task) or computational_request(task):
            # an explicit machine-readable deliverable shape fully specifies the request:
            # no interview gate, and no learned-context append (which would pollute an
            # unrelated request with another matter's facts — v245 rematch finding)
            pass
        else:
            diagnosis = self.diagnose_knowledge_gap(task)
            if diagnosis["assessment"].get("decision") == "ask_clarifying_questions":
                return {"decision": "ask_clarifying_questions", "answer": None,
                        "response": diagnosis["response"], "assessment": diagnosis["assessment"]}
            if diagnosis.get("answer_context"):
                answer_task = f"{task}\n\nKnown interview context:\n{diagnosis['answer_context']}"
        from .learning.production import prioritize_chunks

        with self.gate:
            q_emb = self.embedder.embed([answer_task], kind="query")[0]
            # over-fetch then rerank by provenance: mined lesson chunks must not crowd
            # the owner's reference documents out of the grounding context (F10)
            chunks = prioritize_chunks(self.db.hybrid_search(answer_task, q_emb, k=k * 3), k=k)

            def generate(prompt: str) -> str:
                # deliverables need room: the default budget truncated memos before
                # their final required sections (v245 diagnostic)
                return self.llm.generate(prompt, max_new_tokens=900)

            result = None
            from .learning.production import (compute_failed_answer, compute_via_code,
                                              computational_request,
                                              run_sandboxed_compute)
            if computational_request(answer_task):
                # C1: untrusted model codegen runs in the hardened sandbox (AST allowlist +
                # minimal env + throwaway CWD cleaned up + timeout + resource limits).
                ctx = "\n".join(c["text"] for c in chunks)
                tool = compute_via_code(answer_task, ctx, generate, run_sandboxed_compute)
                if tool:
                    result = {"answer": tool["answer"], "route": "compute_tool",
                              "contract": {"pass_count": 1, "total": 1, "results": []},
                              "candidates": 1}
                else:
                    # F40: never degrade a computational request to unverified prose
                    # arithmetic (v288: silent confident wrong numbers, 0/6). Loud,
                    # honest failure with a 0-score episode instead.
                    result = {"answer": compute_failed_answer(answer_task),
                              "route": "compute_failed",
                              "contract": {"pass_count": 0, "total": 1,
                                           "results": [{"name": "compute_verified",
                                                        "passed": False}]},
                              "candidates": 1}
            if result is None:
                result = produce_answer(answer_task, chunks, generate)
        if _log_episode:
            log_episode(self.db, task="answer_production", user_request=task,
                        result=result["answer"][:500],
                        actions=[{"tool": "production_contract",
                                  "route": result["route"],
                                  "passed": result["contract"]["pass_count"],
                                  "total": result["contract"]["total"]}],
                        success_score=(result["contract"]["pass_count"]
                                       / result["contract"]["total"])
                        if result["contract"]["total"] else 1.0)
        # F53 EXPERIENCE HARVEST (the flywheel's intake): a task the model failed
        # bare and fixed under constrained repair, verified by the contract, is
        # RFT-grade by construction — v307 measured that verified solutions to
        # bare-failures are the only corpus class that ever passed the merit gate.
        # Filed against the bare task (v270 deploy-matching); train_and_gate's
        # dedupe-by-input keeps the newest. Accumulates silently; the existing
        # should_internalize trigger decides when a gated train round is due.
        # NUMBER GUARD (F53.1, live-smoke finding): the contract verifies FORMAT,
        # not facts — a fluent repair citing "99.3%" against a task that said
        # "99.9%" passed it. Any number in the output that appears in neither the
        # task nor its retrieved context is fabrication: skip the harvest
        # (suggest-only economics — a missed example is cheap, a poisoned one
        # is not). Same digit idiom as F52.
        if (domain_pack_id is not None and result.get("route") == "repaired"
                and result["contract"].get("passed")):
            def _nums(text: str) -> set:
                return {n.replace(",", ".") for n in
                        re.findall(r"\d+(?:[.,]\d+)?", text)}
            source_nums = _nums(task) | _nums(" ".join(c["text"] for c in chunks))
            if _nums(result["answer"]) - source_nums:
                result["experience_skipped"] = "unsupported_numbers"
            elif self.db.conn.execute(
                    "SELECT 1 FROM adapter_training_example WHERE domain_pack_id=? "
                    "AND input=? LIMIT 1", (domain_pack_id, task)).fetchone():
                # dedupe at the filing point so row counts (and volume triggers
                # built on them) stay exact — v310's funnel counted a harvest
                # event whose row never landed
                result["experience_skipped"] = "duplicate"
            else:
                self.db.conn.execute(
                    "INSERT INTO adapter_training_example(domain_pack_id, input, "
                    "ideal_output, approved_by) VALUES (?,?,?,'experience')",
                    (domain_pack_id, task, result["answer"]))
                self.db.conn.commit()
                result["experience_harvested"] = True
        result.update({"decision": "answer",
                       "retrieved": [{"chunk_id": c["chunk_id"]} for c in chunks]})
        return result

    def night_shift(self, domain_pack_id: int, rounds: int = 8,
                    teacher_budget_usd: float = 0.0) -> dict:
        """F54: self-directed practice — the flywheel's idle-time multiplier.

        Takes the user's recent SELF-SPECIFIED requests (a derivable contract is
        the verifier; unverifiable practice teaches nothing), asks the model for
        variations with the same deliverable shape, and runs each through the
        production loop. F53 files every failed-bare-then-verified-repair
        automatically. Real usage yields ~4-5 verified examples/day; a nightly
        pass at v303's measured 0.105 Wh/task turns idle hardware into the
        remaining ~10/day toward the internalization dose (v307: the corpus
        class that passes the gate is verified solutions to bare-failures).

        teacher_tail (default OFF — spends money and ships the task off-machine,
        so consent is the explicit budget argument, mirroring v304): when even
        the repair fails, one frontier call per task; the teacher's answer is
        filed ONLY if it passes the same contract, as 'experience_teacher'.
        """
        from .learning.production import request_is_self_specified, run_contract
        from .learning.production import derive_contract
        from .learning.teacher import ask_teacher, teacher_config

        rows = self.db.conn.execute(
            "SELECT DISTINCT user_request FROM episode WHERE user_request != '' "
            "ORDER BY id DESC LIMIT 40").fetchall()
        seeds = [r["user_request"] for r in rows
                 if request_is_self_specified(r["user_request"])]
        stats = {"seeds": len(seeds), "attempted": 0, "harvested": 0,
                 "first_try_pass": 0, "repair_failed": 0, "number_skipped": 0,
                 "mutation_rejected": 0, "teacher_harvested": 0,
                 "teacher_spent_usd": 0.0}
        if not seeds:
            stats["status"] = "no_seeds"
            return stats
        cfg = teacher_config() if teacher_budget_usd > 0 else None
        i = 0
        while stats["attempted"] < rounds and i < rounds * 3:   # runaway guard
            seed = seeds[i % len(seeds)]
            i += 1
            # live-smoke findings: at temperature 0 the same seed mutates
            # identically every time — an explicit variation number in the
            # prompt restores diversity under greedy decoding; and the model
            # tends to echo the "REQUEST:" scaffold, which must not leak into
            # the stored input (v270 deploy-matching).
            mutated = self.llm.generate(
                f"Write variation #{i} of the request below: different topic, "
                "names and numbers, but the exact same deliverable shape and "
                "JSON schema. Reply with the rewritten request only.\n\n"
                f"REQUEST: {seed}").strip()
            mutated = re.sub(r"^(?:REQUEST|VARIATION\s*#?\d*)\s*[:\-]\s*", "",
                             mutated, flags=re.I).strip().strip('"').strip()
            if not request_is_self_specified(mutated):
                stats["mutation_rejected"] += 1   # no contract -> no verifier -> useless
                continue
            if self.db.conn.execute(
                    "SELECT 1 FROM adapter_training_example WHERE domain_pack_id=? "
                    "AND input=? LIMIT 1", (domain_pack_id, mutated)).fetchone():
                stats["mutation_rejected"] += 1   # already harvested — don't re-spend
                continue
            stats["attempted"] += 1
            # _log_episode=False: night-shift's own practice must not enter the
            # episode log, or the next night's seed pool is dominated by the
            # previous night's mutations and real owner requests age out
            # (self-referential drift — code-review finding).
            res = self.answer_production(mutated, domain_pack_id=domain_pack_id,
                                         _log_episode=False)
            if res.get("route") in ("compute_tool", "compute_failed"):
                # compute routes carry a different contract shape (no 'passed'
                # key) and their failures are sandbox issues, not repairable
                # deliverable gaps — count separately, never teacher-escalate
                stats["compute_route"] = stats.get("compute_route", 0) + 1
                continue
            if res.get("experience_harvested"):
                stats["harvested"] += 1
            elif res.get("experience_skipped") == "unsupported_numbers":
                stats["number_skipped"] += 1
            elif res.get("route") == "draft" and res.get("contract", {}).get("passed"):
                stats["first_try_pass"] += 1     # zero-signal (v306): nothing to learn
            elif not res.get("contract", {}).get("passed", True):
                stats["repair_failed"] += 1
            if (not res.get("experience_harvested")
                    and cfg and not res.get("contract", {}).get("passed", True)
                  and stats["teacher_spent_usd"] < teacher_budget_usd):
                t = ask_teacher(mutated, cfg)
                if t.get("ok"):
                    # a provider that omits usage cost must not make the budget
                    # unexhaustible: charge a conservative floor per call — the
                    # budget is the consent boundary (code-review finding)
                    stats["teacher_spent_usd"] += (float(t.get("cost_usd") or 0)
                                                   or 0.0005)
                    if run_contract(derive_contract(mutated, []), t["answer"])["passed"]:
                        self.db.conn.execute(
                            "INSERT INTO adapter_training_example(domain_pack_id, "
                            "input, ideal_output, approved_by) "
                            "VALUES (?,?,?,'experience_teacher')",
                            (domain_pack_id, mutated, t["answer"]))
                        self.db.conn.commit()
                        stats["teacher_harvested"] += 1
        stats["teacher_spent_usd"] = round(stats["teacher_spent_usd"], 5)
        return stats

    def solve(self, task: str, *, strategy: str = "single", skill: str = "", n: int = 5) -> dict:
        """Answer a task with a chosen REASONING STRATEGY built on the system's lanes:
        'single'    = whole-system answer (RAG retrieval + skill + weights),
        'best_of_n' = inference-time compute (H2): sample n, the model self-selects the best,
        'agentic'   = H3: decompose → ground each sub-q via RAG → draft (skill) → self-critique
                      (skill checklist + SourceValidator) → revise.
        The selector/critic is always THIS model — gains are the system's own (PRD reasoning)."""
        from .learning.reasoning import agentic_solve, best_of_n

        def answer_fn(prompt: str, **kw) -> str:
            chunks = self._search_chunks(prompt, k=4)
            ctx = "\n".join(f"- {c['text']}" for c in chunks)
            head = f"{skill}\n\n---\n\n" if skill else ""
            full = f"{head}TASK:\n{prompt}" + (f"\n\nCONTEXT:\n{ctx}" if ctx else "")
            return self.llm.generate(full, **kw)

        def ground_fn(q: str) -> str:
            return "\n".join(c["text"] for c in self._search_chunks(q, k=3))

        def verify_fn(ans: str) -> str:
            v = self.source_validator.validate(ans, self._search_chunks(task, k=4))
            return f"grounded_supported={v.get('supported')}"

        with self.gate:                          # live request → training yields
            if strategy == "best_of_n":
                return best_of_n(self.llm, answer_fn, task, n=n)
            if strategy == "agentic":
                return agentic_solve(self.llm, task, skill=skill,
                                     ground_fn=ground_fn, verify_fn=verify_fn)
            return {"answer": answer_fn(task)}

    def diagnose_knowledge_gap(self, task: str) -> dict:
        """Diagnose gaps using only user-learned playbooks (or the generic fallback)."""
        playbooks = self._knowledge_gap_playbooks_for_inference()
        assessment = assess_knowledge_gap(task, playbooks=playbooks)
        if assessment.get("decision") == "ask_clarifying_questions":
            context_payload = self._knowledge_gap_contexts.get(str(assessment.get("domain")))
            if context_payload:
                context = str(context_payload.get("context") or "")
                contextual_task = f"{task}\n\nKnown interview context:\n{context}"
                domain_playbook = next(
                    (
                        item
                        for item in playbooks
                        if item.domain == str(assessment.get("domain"))
                    ),
                    None,
                )
                contextual_assessment = assess_knowledge_gap(
                    contextual_task,
                    playbooks=(domain_playbook,) if domain_playbook else playbooks,
                )
                contextual_assessment["learned_context_used"] = (
                    contextual_assessment.get("decision") == "answer"
                )
                contextual_assessment["learned_context_domain"] = context_payload.get("domain")
                contextual_assessment["learned_context_known_slots"] = context_payload.get(
                    "known_slots",
                    [],
                )
                if contextual_assessment.get("decision") == "answer":
                    return {
                        "assessment": contextual_assessment,
                        "response": format_gap_response(contextual_assessment),
                        "learned_playbooks": len(self._knowledge_gap_playbooks),
                        "learned_contexts": len(self._knowledge_gap_contexts),
                        "answer_context": context,
                    }
                assessment = {
                    **assessment,
                    "learned_context_used": False,
                    "learned_context_domain": context_payload.get("domain"),
                    "learned_context_known_slots": context_payload.get("known_slots", []),
                }
        return {
            "assessment": assessment,
            "response": format_gap_response(assessment),
            "learned_playbooks": len(self._knowledge_gap_playbooks),
            "learned_contexts": len(self._knowledge_gap_contexts),
        }

    @staticmethod
    def _serialize_gap_playbook(playbook: DomainPlaybook) -> dict:
        return domain_playbook_to_dict(playbook)

    def _load_knowledge_gap_playbooks(self) -> None:
        self._knowledge_gap_playbooks = [
            domain_playbook_from_dict(payload)
            for payload in self.db.list_knowledge_gap_playbooks()
        ]

    def _load_knowledge_gap_contexts(self) -> None:
        self._knowledge_gap_contexts = {
            str(payload.get("domain")): payload
            for payload in self.db.list_knowledge_gap_contexts()
            if payload.get("domain")
        }

    def _knowledge_gap_playbooks_for_inference(self) -> tuple[DomainPlaybook, ...]:
        """Return only persisted, user-induced domain policy.

        Built-in specialist profiles would contaminate an acquisition claim by
        giving named domains behavior they had not learned.
        """
        return tuple(self._knowledge_gap_playbooks)

    def learn_knowledge_gap_playbook(
        self,
        *,
        domain: str,
        examples: list[dict],
        label: str | None = None,
        keywords: list[str] | None = None,
    ) -> dict:
        """Induce a domain question policy from examples."""
        playbook = induce_playbook_from_examples(
            domain=domain,
            label=label,
            examples=examples,
            keywords=keywords or (),
        )
        self._knowledge_gap_playbooks = [
            item for item in self._knowledge_gap_playbooks if item.domain != playbook.domain
        ]
        self._knowledge_gap_playbooks.insert(0, playbook)
        self.db.upsert_knowledge_gap_playbook(
            domain=playbook.domain,
            playbook=self._serialize_gap_playbook(playbook),
        )
        return {
            "playbook": self._serialize_gap_playbook(playbook),
            "registered_playbooks": len(self._knowledge_gap_playbooks),
        }

    def learn_knowledge_gap_context(
        self,
        *,
        domain: str,
        context: str | dict,
        label: str | None = None,
        keywords: list[str] | None = None,
        pack_id: int | None = None,
        source: str = "interview_response",
    ) -> dict:
        """Persist user-supplied interview answers as reusable active-gap context."""
        context_text = json.dumps(context, sort_keys=True) if isinstance(context, dict) else str(context)
        playbook = next(
            (
                item
                for item in self._knowledge_gap_playbooks_for_inference()
                if item.domain == domain
            ),
            None,
        )
        known = known_slots(context_text, playbook.slots) if playbook else []
        payload = {
            "domain": domain,
            "label": label or (playbook.label if playbook else domain),
            "keywords": list(keywords or (playbook.keywords if playbook else [])),
            "context": context_text,
            "known_slots": known,
            "slot_count": len(playbook.slots) if playbook else 0,
            "source": source,
        }
        self.db.upsert_knowledge_gap_context(domain=domain, context=payload, source=source)
        self._knowledge_gap_contexts[domain] = payload
        chunks_added = 0
        if pack_id is not None and context_text.strip():
            chunk_text = f"Interview context for {domain}: {context_text}"
            emb = self.embedder.embed([chunk_text], kind="document")[0]
            self.db.add_chunk(
                text=chunk_text,
                embedding=emb,
                domain_pack_id=pack_id,
                source_file="interview_response",
                section_title=f"knowledge_gap_context:{domain}",
            )
            chunks_added = 1
        return {
            "context": payload,
            "registered_contexts": len(self._knowledge_gap_contexts),
            "chunks_added": chunks_added,
        }

    def _supersede_overlapping(self, pack_id: int, new_text: str,
                               threshold: float = 0.75) -> dict:
        """F47: retire fact-sized chunks that the new text restates or updates.

        Rule 1 (restatement, vocabulary-free): ≥`threshold` of the old chunk's
        words appear in the new text ("já não é 0,35, agora é 0,40" contains the
        old fact) — pure containment, works in any language, auto-retires.
        Threshold 0.75 (v298 round 4): at 0.6, five-word sibling facts ("room 12
        rents for 950" vs "room 14 rents for 900" — 3/5 shared) sat EXACTLY on
        the boundary and were wrongly auto-retired; true restatements measure
        0.75-0.86. Boundary cases now drop to the user-confirmed zone below.
        Paraphrase zone (v298 battery verdict, rounds 1-3: 83%/83%/62% — the 4B
        judge is unreliable in EVERY framing on same-category siblings): the
        model no longer has the AUTHORITY to retire knowledge here. Its YES only
        SURFACES a replace-suggestion; the user's click retires (the product's
        suggest-only philosophy, applied to forgetting). Silent knowledge loss
        and wrong retirement are both impossible by construction; the worst
        model error costs one wrong chip.

        Returns {"retired": <count auto-retired by rule 1>,
                 "candidates": [{"chunk_id", "text"}, ...]  # user-confirmable}."""
        new_words = set(re.findall(r"[\wÀ-ÿ]+", new_text.lower()))
        if not new_words:
            return {"retired": 0, "candidates": []}
        new_single = "\n" not in new_text.strip()
        new_numeric = bool(re.search(r"\d", new_text))
        retired, candidates = 0, []
        for row in self.db.conn.execute(
                "SELECT id, text FROM document_chunk WHERE domain_pack_id=? AND "
                "superseded=0 AND length(text) < 400", (pack_id,)).fetchall():
            old_text = row["text"]
            old_words = set(re.findall(r"[\wÀ-ÿ]+", old_text.lower()))
            if not old_words or (old_words == new_words and old_text == new_text):
                continue
            if len(old_words & new_words) / len(old_words) >= threshold:
                self.db.conn.execute("UPDATE document_chunk SET superseded=1 WHERE id=?",
                                     (row["id"],))
                retired += 1
                continue
            if new_single and "\n" not in old_text.strip() \
                    and new_numeric and re.search(r"\d", old_text) \
                    and len(old_words & new_words) >= 2:
                try:
                    q1 = (self.llm.generate(
                        "Decide if statement B is an update or replacement of the SAME "
                        "fact as statement A (the same exact item, with a new value). "
                        "If B is about a DIFFERENT item, size, room, destination, "
                        "variant, or product — even in the same category — answer NO.\n"
                        "STATEMENT A: " + old_text.strip() + "\n"
                        "STATEMENT B: " + new_text.strip() + "\n"
                        "Answer with ONE word: YES or NO.\nANSWER:") or "").strip().upper()
                except Exception:  # noqa: BLE001 — never let the filter break teaching
                    q1 = ""
                if re.match(r"\s*YES\b", q1):
                    candidates.append({"chunk_id": row["id"], "text": old_text})
        if retired:
            self.db.conn.commit()
        return {"retired": retired, "candidates": candidates[:3]}

    def learn(self, pack_id: int, content_items, *, recipe=None, auto_train: bool = True,
              provenance: str = "owner") -> dict:
        """THE single self-improvement entry point (I1). For each content item: ROUTE → lane,
        PREPARE per lane, APPLY (ingest RAG / persist skill / stage weights examples), then
        TRAIN+GATE the weights lane and RE-MEASURE. Returns the routing, what was applied, the
        gate decision, and the score before/after (the climb). Wires router+prepare into the loop
        so 'add this knowledge' is one call (closes the orchestration gap)."""
        from .learning.prepare import prepare
        from .learning.router import route_content
        from .learning.skills import create_skill, extract_skill_from_text

        def gen(p):                              # router tiebreak + weights distillation use the model
            return self.llm.generate(p)

        baseline = self.controller.measure(pack_id)     # true baseline, before anything is applied
        routed = {"rag": [], "agentic_rag": [], "skill": [], "weights": []}
        decisions = []
        playbook_requests = []
        for item in content_items:
            examples = item.get("examples") or []
            if item.get("domain") and examples:
                playbook_requests.append(item)
                decisions.append({
                    "text": str(item.get("domain", ""))[:70],
                    "lane": "knowledge_gap_playbook",
                    "reason": "domain examples supplied for active-gap question policy",
                })
                continue
            text = (item.get("text") or "").strip()
            if not text:
                continue
            # F46: teachable tools — "call this API / read this folder" teaching
            # becomes an executable learned_tool, not a note. Checked BEFORE the
            # content router: a tool spec routed to rag would be a dead document.
            from .learning.toolkit import parse_tool_teaching
            tool = parse_tool_teaching(text)
            if tool is not None:
                if tool.get("refused"):
                    decisions.append({"text": text[:70], "lane": "tool_refused",
                                      "reason": tool["refused"]})
                    continue
                self.db.conn.execute(
                    "INSERT INTO learned_tool(domain_pack_id, name, kind, spec_json, triggers) "
                    "VALUES (?,?,?,?,?)",
                    (pack_id, tool["name"], tool["kind"], json.dumps(tool["spec"]),
                     tool["triggers"]))
                self.db.conn.commit()
                decisions.append({"text": text[:70], "lane": "tool",
                                  "reason": f"executable tool ({tool['kind']}): {tool['name']}"})
                routed.setdefault("tool", []).append(item)
                continue
            r = route_content(text, generate_fn=gen)
            routed.setdefault(r["lane"], []).append(item)
            decisions.append({"text": text[:70], "lane": r["lane"], "reason": r["reason"]})

        # provenance drives retrieval ranking (F10): owner material is "reference",
        # experience-derived content (mined lessons) is "lesson" and must never
        # outrank the owner's documents in grounding
        ref_title = "reference" if provenance == "owner" else provenance

        applied = {}
        if routed.get("tool"):
            applied["tool"] = {"tools_learned": len(routed["tool"])}
        superseded_total, replace_candidates = 0, []
        for lane in ("rag", "agentic_rag"):
            if routed[lane]:
                prep = prepare(lane, routed[lane])
                n = 0
                for ch in prep["chunks"]:
                    if not ch.strip():
                        continue
                    # F47 (v297 Rosa): a taught UPDATE ("já não é 0,35, agora é
                    # 0,40") must RETIRE the fact it replaces. Restatements retire
                    # automatically (vocabulary-free containment); paraphrase-zone
                    # matches only become user-confirmable suggestions (v298).
                    sup = self._supersede_overlapping(pack_id, ch)
                    superseded_total += sup["retired"]
                    replace_candidates.extend(sup["candidates"])
                    emb = self.embedder.embed([ch], kind="document")[0]
                    self.db.add_chunk(text=ch, embedding=emb, domain_pack_id=pack_id,
                                      section_title=ref_title)
                    n += 1
                applied[lane] = {"chunks_added": n}
        if superseded_total:
            applied["superseded"] = {"chunks_retired": superseded_total}
        if replace_candidates:
            applied["replace_suggestions"] = replace_candidates[:3]
        if routed["skill"]:
            prep = prepare("skill", routed["skill"])
            sk = extract_skill_from_text(prep["markdown"], name="learned-skill")
            sid = create_skill(self.db, domain_pack_id=pack_id, name=sk["name"], steps=sk["steps"])
            emb = self.embedder.embed([prep["markdown"]], kind="document")[0]   # also retrievable
            self.db.add_chunk(text=prep["markdown"], embedding=emb, domain_pack_id=pack_id,
                              section_title="skill")
            applied["skill"] = {"skill_id": sid, "chars": len(prep["markdown"])}
        if routed["weights"]:
            prep = prepare("weights", routed["weights"], llm=self.llm, recipe=recipe)
            for ex in prep["examples"]:
                self.db.conn.execute(
                    "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, "
                    "approved_by) VALUES (?,?,?, 'user')", (pack_id, ex["input"], ex["ideal_output"]))
            self.db.conn.commit()
            applied["weights"] = {"examples_staged": len(prep["examples"])}

        # Reference dual-ingest (v239 finding F7): a lane decides the SPECIALIZED treatment, but
        # taught content must ALSO be retrievable. v297 Chidi hardened this from a
        # 30-word threshold to 3: his 10-word credit policy routed to weights, the
        # adapter rolled back, and the "taught" fact was silently GONE. Invariant:
        # kind:"taught" must always mean retrievable, whatever the gate decides.
        ref_chunks = 0
        for item in routed["skill"] + routed["weights"]:
            text = (item.get("text") or "").strip()
            if len(text.split()) < 3:
                continue
            emb = self.embedder.embed([text], kind="document")[0]
            self.db.add_chunk(text=text, embedding=emb, domain_pack_id=pack_id,
                              section_title=ref_title)
            ref_chunks += 1
        if ref_chunks:
            applied["rag_reference"] = {"chunks_added": ref_chunks}

        if playbook_requests:
            learned_playbooks = []
            for item in playbook_requests:
                learned = self.learn_knowledge_gap_playbook(
                    domain=str(item["domain"]),
                    label=item.get("label"),
                    keywords=item.get("keywords") or [],
                    examples=item.get("examples") or [],
                )
                learned_playbooks.append(learned["playbook"]["domain"])
            applied["knowledge_gap_playbook"] = {
                "playbooks_learned": len(learned_playbooks),
                "domains": learned_playbooks,
                "registered_playbooks": len(self._knowledge_gap_playbooks),
            }

        gate = None
        if auto_train and routed["weights"]:
            with self.gate:                      # live-vs-train arbitration
                gate = self.controller.train_and_gate(pack_id)
        after = self.controller.measure(pack_id)
        return {"routed": decisions, "applied": applied,
                "score_before": baseline, "score_after": after, "gate": gate}

    def install_formula_tool(self, pack_id: int, *, name: str, spec: dict,
                             triggers) -> dict:
        """Install an already verified bounded expression for this pack.

        This method never accepts Python/code.  It revalidates the JSON expression
        at the persistence boundary so callers cannot bypass the compiler gate.
        """
        from .learning.formula_skill import validate_formula_spec

        clean = validate_formula_spec(spec)
        tool_name = (name or "verified formula").strip()[:120]
        trigger_text = " ".join(triggers) if isinstance(triggers, (list, tuple)) else str(triggers)
        trigger_text = " ".join(dict.fromkeys(
            re.findall(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9_-]{2,}", trigger_text.lower())
        ))[:500]
        if not trigger_text:
            raise ValueError("formula tool needs at least one routing trigger")
        self.db.conn.execute(
            "INSERT INTO learned_tool(domain_pack_id, name, kind, spec_json, triggers) "
            "VALUES (?,?, 'formula_expr', ?, ?)",
            (pack_id, tool_name, json.dumps(clean), trigger_text),
        )
        self.db.conn.commit()
        row = self.db.conn.execute(
            "SELECT id FROM learned_tool WHERE rowid=last_insert_rowid()"
        ).fetchone()
        return {"tool_id": int(row["id"]), "name": tool_name, "kind": "formula_expr",
                "triggers": trigger_text, "verification": clean.get("verification")}

    def learn_formula_tool(self, pack_id: int, *, name: str, source: str,
                           examples: list[dict], triggers, unit: str = "",
                           output_label: str = "result", tolerance: float = 1e-6,
                           output_type: str = "number", generate_fn=None) -> dict:
        """Compile once, verify on owner-approved examples, then persist.

        `generate_fn` is injectable so a consent-gated frontier teacher can propose
        the expression.  By default the local model proposes it.  In either case,
        deterministic example verification is the deployment authority.
        """
        from .learning.formula_skill import compile_formula_spec

        generator = generate_fn or self.llm.generate
        spec = compile_formula_spec(
            source, examples, generator, unit=unit, output_label=output_label,
            tolerance=tolerance, output_type=output_type,
        )
        installed = self.install_formula_tool(
            pack_id, name=name, spec=spec, triggers=triggers,
        )
        installed["verification"] = spec["verification"]
        installed["spec"] = spec
        return installed

    def learn_from_episodes(self, pack_id: int, since_id: int = 0, *, auto_train: bool = False) -> dict:
        """Experiential learning (the failure→improvement loop): mine failed/low-score episodes into
        draft lessons, then route each lesson's corrective rule back through learn() (typically →
        skill/weights). This is the SFT-from-lessons path; DPO/preference (U10) is the stronger
        future variant. Returns the lessons mined and the learn() result."""
        lesson_ids = self.extract_lessons(since_id).get("lesson_ids", [])
        if not lesson_ids:
            return {"lessons": 0, "learned": None}
        qs = ",".join("?" * len(lesson_ids))
        rows = self.db.conn.execute(
            f"SELECT situation, correction FROM lesson WHERE id IN ({qs})", lesson_ids).fetchall()
        content = [{"text": f"When {r['situation']}: {r['correction']}"}
                   for r in rows if (r["correction"] or "").strip()]
        learned = self.learn(pack_id, content, auto_train=auto_train,
                             provenance="lesson") if content else None
        return {"lessons": len(lesson_ids), "lesson_ids": lesson_ids, "learned": learned}

    # ── P3: self-directed learning (PRD §10.3) ───────────────────────────────
    def request_learning(self, pack_id: int, topics: list, documents=None,
                         approved: bool = False) -> dict:
        return request_learning(self, domain_pack_id=pack_id, topics=topics,
                                documents=documents, approved=approved)

    def correct(self, question: str, correction: str, pack_id=None, source=None) -> dict:
        # F16 (v267): a correction that only stages draft memory/lesson/eval-case never
        # reaches retrieval, so the next identical ask returns the stale value ("i told it
        # 900 and it still says 850"). An owner correction is authoritative: ingest it NOW
        # as a top-provenance retrievable chunk so it outranks the stale content immediately.
        result = record_correction(self.db, question=question, correction=correction,
                                   domain_pack_id=pack_id, source=source)
        # A correction is the highest-quality day-to-day learning signal: the
        # owner supplied both the failed input and verified ideal output. Stage
        # it for weights training, while keeping deployment dependent on the
        # independent GDP/held-out gate (the exact correction's inner check is
        # a regression guard, never sufficient evidence of generalization).
        if pack_id is not None:
            training_example_id = self.db.conn.execute(
                "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, "
                "source_lesson_id, approved_by) VALUES (?,?,?,?, 'owner_correction')",
                (pack_id, question, correction, result["lesson_id"]),
            ).lastrowid
            self.db.conn.commit()
            result["training_example_id"] = int(training_example_id)
        # F38 (v279 pharmacy session): fragmentary, negation-laden corrections
        # ("no be 1000 again... na 1500") can be misread at answer time. A fluent,
        # complete owner answer is already the best authoritative wording, though;
        # synchronously asking a local model to rewrite every such answer makes the
        # correction UI needlessly slow and can block it behind long inference.
        # Normalize only fragments that do not already end as a complete sentence.
        import re as _re
        stripped_correction = correction.strip()
        structured_answer = (
            (stripped_correction.startswith("{") and stripped_correction.endswith("}"))
            or stripped_correction.startswith("<|tool_call>")
        )
        needs_restatement = not (
            structured_answer
            or bool(_re.search(r"[.!?][\"')\]]*\s*$", stripped_correction))
        )
        try:
            decl = (self.llm.generate(
                "Restate the following correction as ONE short plain declarative sentence "
                "stating only the new correct value/fact (no negation words, no old value):\n"
                + correction, max_new_tokens=60).strip().splitlines()[0][:200]
                    if needs_restatement else "")
        except Exception:  # noqa: BLE001
            decl = ""
        # A weak/local model may answer the restatement request with a refusal.
        # Never append that failure to the owner's authoritative correction: it
        # pollutes the very next retrieval answer and makes a correct fix appear
        # self-contradictory in the UI.
        decl_low = decl.casefold()
        refusal_markers = (
            "don't know", "do not know", "haven't studied", "have not studied",
            "cannot answer", "can't answer", "unable to", "no context",
        )
        if any(marker in decl_low for marker in refusal_markers):
            decl = ""
        chunk_text = (f"Correction: for '{question}', the correct answer is: {correction}"
                      + (f" | In plain terms: {decl}" if decl else ""))
        emb = self.embedder.embed([chunk_text], kind="document")[0]
        chunk_id = self.db.add_chunk(text=chunk_text, embedding=emb, domain_pack_id=pack_id,
                                     source_file="owner_correction", section_title="correction")
        result["retrievable_chunk_id"] = chunk_id
        return result

    # ── P2: skills + self-authored validators (PRD §10.1, §11.5) ─────────────
    def extract_skill(self, pack_id: int, text: str, name: str = "extracted-skill") -> dict:
        card = extract_skill_from_text(text, name=name)
        sid = create_skill(self.db, domain_pack_id=pack_id, name=card["name"],
                           steps=card["steps"])
        tested = validate_skill_structure(self.db, sid)
        return {"skill_id": sid, "steps": len(card["steps"]), "status": "tested" if tested else "draft"}

    def propose_validator(self, pack_id: int, question_or_task: str, pass_criteria: dict,
                          author: str = "model") -> dict:
        eid = propose_validator(self.db, domain_pack_id=pack_id,
                                question_or_task=question_or_task,
                                pass_criteria=pass_criteria, author=author)
        return {"eval_case_id": eid}

    def self_test(self, pack_id: int) -> dict:
        with self.gate:
            # Saved checks are short exact-regression probes. They should not
            # inherit a document-analysis runtime's multi-thousand-token cap;
            # doing so makes one UI click scale into many minutes while adding
            # no grading signal. Promotion/GDP gates retain their full limits.
            def answer(prompt: str) -> str:
                return self.controller._whole_system_answer(
                    prompt, pack_id=pack_id, max_new_tokens=256,
                )
            return run_inner_suite(
                self.db, pack_id, answer, self.controller.grader.judge,
            )

    def close(self) -> None:
        self.runner.stop()
        self.db.close()
