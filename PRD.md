# Product Requirements Document — **Learning Core**

> A **self-improving domain-acquisition engine**. A small local model that is *weak* in a
> domain becomes measurably *stronger* in it — driven by a benchmark (GDPval) as the
> fitness function. The system ingests material, distills it into skills + adapters,
> writes its own tests, trains in the background, and re-measures — getting better over
> iterations. Triggered either by the builder (seeding a domain) or by the user in chat
> ("study these"), the model can diagnose its own weakness and learn to fix it.

- **Doc owner:** Bruno B.
- **Status:** Draft v2.0 — re-spined around self-improvement / GDPval
- **Last updated:** 2026-06-13
- **Working dir:** `/Users/brunobiangulo/projects/selflearning`
- **What this is NOT:** a "chat with your documents" RAG assistant. RAG is one *layer*.
  The goal is **capability gain** — the model getting smarter at a domain — measured on a
  held-out benchmark, not retrieval accuracy.
- **North-Star metric:** score on **GDPval** (real economically-valuable professional
  deliverables, expert-graded) for the target occupation(s) — driven *up* over iterations.
- **Scope:** domain-agnostic engine. The user picks the domain(s) they want it strong in.
- **Deployment:** **local, single-user only**, and must run on **both macOS (Apple
  Silicon, dev machine = M3 Max 48 GB) and Linux (x86 + NVIDIA, or CPU)**. This
  cross-platform requirement rules out Mac-only (MLX) and Linux-only (vLLM) runtimes —
  the stack must be portable (§7–§8). Not a hosted/SaaS product. General-availability
  concerns — multi-tenancy, auth, secrets vaults, compliance/audit infra, internet-facing
  hardening, horizontal scale — are **explicitly deferred** (see §18). We do not engineer
  for them now.
- **Adapters are first-class from day 0** — not a final phase. The LoRA train→eval→
  hot-swap→rollback loop exists from P0 and runs continuously as validated examples
  accrue. "Day 0" means the *infrastructure and willingness* are there from the start;
  adapters are still gated by validation (§11), never trained on unvalidated data.
- **Self-authored tests:** the model writes its own validators/testers for what it's
  learning; the user can edit them by hand, or other AI agents can via API. **But the
  North-Star benchmark is locked and never model-authored** (anti-gaming, §11.5).
- **Background, non-degrading:** learning (ingest + training) runs as throttled background
  jobs; **live chat/inference always has priority** and is never slowed by learning (§6.6).
- **UI is low priority:** a simple web page (or desktop shell) is enough — it mainly shows
  *what the system is learning* and lets the user approve/edit. The prize is the **core**.
- **Organizing unit — the "Domain Pack":** `{curriculum/sources + ingestion instructions +
  generated skills + self-authored validators + GDPval-linked eval tasks}`. The builder
  hand-makes the first pack for a target occupation; the system generates new packs from
  chat. This single abstraction unifies "seed it manually" and "teach it via chat" (§10.2).

---

## 0. TL;DR

We are not building "a bigger model" or a document-chat tool. We are building the
**learning system that makes a small model smart in a domain it was weak in** — and proves
it by moving a held-out benchmark (GDPval). The model is the reasoning core; the layers
around it (memory, RAG, skills, tools, self-authored tests, LoRA adapters) are how it
acquires and internalizes competence.

**The self-improvement loop (the actual product):**
```
measure on GDPval (baseline, weak)
   → identify weakness  (from the benchmark, or from a poor chat answer)
   → acquire material   (builder seeds it, OR model says "study these: <links/pdfs>")
   → distill            (→ knowledge, skills, training examples, self-authored tests)
   → train in background (LoRA, throttled — never slows live chat)
   → re-measure on GDPval
   → keep only if the locked North-Star improved, else roll back
   → repeat — watch the score climb
```

The product ships in 4 sequential phases **plus one continuous track from P0**. Phases
build the *machinery*; the self-improvement loop is what *runs on* that machinery:

| Phase | Name | Core capability | Exit criteria |
|------|------|-----------------|----------------|
| **P0** | Foundation | Serving + DB + **eval/grader harness** + LoRA train/serve/rollback + **background job runner** | Trivial adapter round-trips; a stub GDPval task grades automatically; learning runs in background without blocking chat |
| **P1** | Knowledge intake | Ingest → distill → retrieve → cite → correct | Domain material ingested; cited answers; corrections reused |
| **P2** | Skills + self-tests | Material → skill cards + **model writes its own validators** | Skills reused; self-authored tests run; user/agent can edit them |
| **P3** | Tool use + self-directed learning | Sandboxed actions + **"study these" flow** | Model detects weakness, requests/ingests material, learns it in background |
| **★ Adapter track** | **Continuous, from P0** | LoRA from validated examples, gated by **GDPval** | Deploy only if the locked North-Star improves, else rollback |

The guiding principle: **Learning = capability gain validated on a held-out benchmark the
model does not control.** Nothing is "learned" — no adapter deployed — until the locked
GDPval North-Star goes up with no regressions.

---

## 1. Vision & Problem Statement

### 1.1 The problem
A small local model is weak in most specialized domains, and you can't easily make it
strong: full fine-tuning is expensive, un-inspectable, and risks catastrophic forgetting;
plain prompting/RAG leans on documents at answer-time without the model getting *better*.
There is no turnkey way for a non-expert to take a weak small model and **make it
measurably competent in a domain they care about** — and *prove* it improved.

### 1.2 The vision
A **self-improving core**: a small LLM as the reasoning engine inside a system that
acquires domain competence and **internalizes** it, measured by a benchmark it doesn't
control. A non-technical user points it at a domain (or just chats, and it notices its own
gaps), and the system does the studying — getting better each iteration. The layers, by
learning speed:

```
LLM        = thinking engine
Memory     = what it remembers          (facts, preferences, corrections)
RAG        = what it can read           (books, PDFs, manuals, transcripts)
Skills     = what it knows how to do    (procedures / checklists)
Tools      = its hands                  (browser, files, PDF, spreadsheet)
Validator  = its self-checking system   (self-authored tests + locked benchmark)
Adapter    = trainable specialization   (LoRA — how competence is INTERNALIZED;
                                          first-class from day 0, gated by GDPval)
Benchmark  = the fitness function        (GDPval — the oracle the loop optimizes; locked)
```

**Division of labour (important):** *facts* (dates, values, clauses) live in RAG/memory
where they're inspectable and editable. *Behaviour* (output style/format, how to follow a
procedure, recurring phrasing) is what adapters specialize. An adapter never stores facts.

### 1.3 Why this matters
- **Inspectable**: every fact has a source; every skill has a status.
- **Correctable**: a user correction becomes memory + lesson + eval case.
- **Compounding**: validated experience accrues and is reused, not re-derived.
- **Cheap**: runs locally on Gemma; no per-token cloud cost for core operation.

---

## 2. Goals & Non-Goals

### 2.1 Goals (v1)
**Primary goal (the whole point):**
- **G0. Demonstrably raise a small model's GDPval score** on a target occupation through
  the self-improvement loop — a measurable improvement curve over iterations, with the
  benchmark held out and not model-authored.

**Supporting machinery:**
- G1. Ingest domain material (PDF/DOCX/XLSX/TXT/links) and distill it into knowledge,
  skills, training examples, and tests (a **Domain Pack**, §10.2).
- G2. Retrieval-grounded, cited answers over ingested material.
- G3. Capture user corrections as durable, reusable artifacts (memory + lesson + eval).
- G4. Extract procedures into versioned **skill cards** with checkable postconditions.
- G5. **Model authors its own validators/testers** for what it's learning; user edits them
  by hand or other AI agents edit them via API (§11.5).
- G6. **Self-directed learning from chat:** when the model answers poorly, it can say
  "let me study these: \<links/pdfs\>" (or ask the user for sources) and run the full
  acquire→distill→train→re-measure cycle, surfacing progress in the UI (§10.3).
- G7. **Background, non-degrading execution:** ingest + training run as throttled background
  jobs; live chat/inference always preempts and is never slowed (§6.6).
- G8. **From day 0:** a working LoRA train→hot-swap→rollback loop, cross-platform (CUDA+MPS),
  with an adapter registry; deploy only if **GDPval** improves with no regressions.
- G9. Run on macOS (Apple Silicon) **and** Linux from the same codebase.
- G10. **GDPval grader harness:** a calibrated automatic grader (LLM-judge + rubric +
  reference deliverables) for the inner loop, calibrated against real/human grades.
- G11. Track **both** whole-system score (everything on) **and** weights-only score
  (retrieval/skills off) so internalization is visible, even though whole-system is the
  optimization target.
- G12. A **simple UI** (web page or desktop shell) that shows what the system is learning
  and lets the user approve/edit — explicitly low-priority vs. the core.

### 2.3 Non-Goals (explicitly out of scope for v1)
- N1. Live core-weight updates during interaction.
- N2. Full unrestricted computer control (raw mouse/keyboard).
- N3. Autonomous high-stakes / irreversible actions (always human-approved).
- N4. Raw video-only understanding (videos are pre-converted to transcript + frames + actions).
- N5. Training after every interaction.
- N6. Multi-tenant SaaS / horizontal scaling (single-user/local first).

### 2.4 Guardrails (always-on, all phases)
- Human approval required before any outward/irreversible action.
- Every learned item carries a status: `draft → tested → approved → deprecated`.
- No skill file is rewritten by the model without validation.
- High-stakes output (legal/financial/destructive) is advisory, never auto-executed.

---

## 3. Personas & Primary Use Case

The system is **domain-agnostic**. The user picks the domain(s) they want the model to
become competent in; the roles below are independent of which domain that is.

- **Primary user (Operator):** picks a domain, watches the model get better at it, and
  teaches it through plain chat — when an answer is weak, approves a "study these" request
  and sees the GDPval score climb. Non-technical; never has to touch training.
- **Power user (Builder):** seeds the first **Domain Pack** for an occupation (curriculum +
  instructions + GDPval eval wiring), edits skills/validators, tunes the loop.
- **External AI agent (via API):** can author/edit validators and curricula programmatically
  — another way to improve the system without a human in the loop.
- **System (Agent):** measures itself, diagnoses its own weak spots, requests/ingests
  material, writes its own tests, trains adapters in the background, and re-measures.

**Anchor scenario (the actual product loop):** Operator asks a civil-engineering question;
the model answers poorly. Instead of just apologizing, it says *"I'm weak here — let me study
these: \<2 textbooks, a code reference\>"* (or asks the Operator for sources). Operator clicks
approve. **In the background** (chat stays responsive) the system ingests the material,
distills skills + training examples + its own tests, trains a LoRA, and **re-runs the locked
GDPval civil-engineering set**. The UI shows the score move from, say, 18% → 34%. The adapter
is kept only because the held-out benchmark improved. The Operator retries the original
question and gets a better answer. **The identical loop works for any occupation** — the
engine is not specialized to a domain; the Domain Pack is.

---

## 4. System Architecture

Two loops. **INNER** = answer one task (live, fast, always-prioritized). **OUTER** = make
the model better (background, throttled, benchmark-gated). They share the SQLite store.

```
   ══════════════ INNER LOOP (live chat — always has priority) ══════════════
                          ┌──────────────────────────┐
                          │  Gemma (frozen base)      │
                          │  + active LoRA adapter     │
                          │  HF Transformers + PEFT   │
                          └─────────────┬─────────────┘
                                        ▼
                         ┌──────────────────────────┐
                         │      Orchestrator         │  retrieve → plan → act →
                         │  (context budget §6.1)    │  check → log → learn
                         └─────────────┬─────────────┘
                          ▼                          ▼
                ┌──────────────────┐      ╔════════════════════════════╗
                │  Tool Executor   │      ║ VALIDATOR/TESTER ★CORE★     ║
                │ pdf/file/sheet/  │─────▶║ source·procedure·user·tool· ║
                │ browser (sandbox)│      ║ regression·safety → status  ║
                └──────────────────┘      ╚════════════════════════════╝
                                        │
        ┌──────────────────┬────────────┼────────────┬──────────────────┐
        ▼                  ▼            ▼            ▼                  ▼
   ┌──────────┐  ┌──────────────┐ ┌────────┐ ┌──────────┐ ┌──────────────────┐
   │ RAG /    │  │ Skill Library│ │ Memory │ │ Episodes │ │ Eval cases +     │
   │ chunks   │  │              │ │        │ │          │ │ Domain Packs +   │
   │          │  │              │ │        │ │          │ │ Adapter registry │
   └──────────┘  └──────────────┘ └────────┘ └──────────┘ └──────────────────┘
        └────────────── ONE SQLite DB: sqlite-vec + FTS5 ───────────────┘
                                        ▲
   ═════════════ OUTER LOOP (background — throttled, §6.5/§6.6) ═════════════
                                        │
   ┌────────────────┐   ┌────────────────┐   ┌────────────────┐   ┌──────────────┐
   │ Self-Improve   │──▶│ Knowledge      │──▶│ Adapter Trainer│──▶│ GDPval Grader│
   │ Controller     │   │ Compiler       │   │ (LoRA, PEFT)   │   │ ★LOCKED★     │
   │ measure→       │   │ material →      │   │ background job │   │ judge+rubric │
   │ diagnose→      │   │ skills+examples │   │ (Scheduler     │   │ +reference;  │
   │ acquire→train  │   │ +self-tests     │   │  yields to     │   │ NOT model-   │
   │ →re-measure    │◀──│ (Domain Pack)   │◀──│  inference)    │◀──│ authored     │
   └────────────────┘   └────────────────┘   └────────────────┘   └──────────────┘
        gate: keep adapter ONLY if the LOCKED GDPval score rose, no regressions
```

### 4.1 Component responsibilities
- **Reasoning core**: planning, retrieval-grounded answering, tool-call selection, lesson
  proposal, self-assessment. **Base weights frozen; an active LoRA adapter is applied and
  hot-swapped** — that adapter is where acquired competence is internalized (§7, §13).
- **Self-Improvement Controller** *(outer loop, §6.5)*: orchestrates measure → diagnose →
  acquire → distill → train → re-measure → gate. The component that makes the model improve.
- **GDPval Grader** *(§12)*: the locked North-Star oracle (LLM-judge + rubric + reference),
  never model-authored; the only score that gates adapter deployment.
- **Adapter Trainer + Scheduler** *(§6.6)*: trains LoRA as a throttled background job that
  yields to live inference; registers each adapter with its scores.
- **Knowledge Compiler**: turns raw material (book / manual / tutorial / process doc /
  video transcript) into structured knowledge, procedures, eval cases, and (later)
  training examples.
- **Retriever**: hybrid search in one SQLite DB — dense vectors via `sqlite-vec`
  + literal/full-text via **FTS5 (BM25)**, fused (reciprocal-rank fusion) and
  metadata-filtered. Literal search catches exact terms (version numbers, API names,
  error codes, section/clause IDs, proper nouns) that pure embeddings miss.
- **Skill Library**: versioned procedure cards with triggers, steps, validation checks.
- **Memory**: typed facts/preferences/corrections/warnings with confidence + source.
- **Tool Executor**: a narrow, allowlisted tool API; no raw OS control.
- **Validator / Tester — the single most important component** (see §11): every
  fact, skill, lesson, tool action, and adapter must pass it before it is trusted or
  promoted. It is the difference between a system that *accumulates knowledge* and one
  that *accumulates mistakes*. Engineering effort, test coverage, and review weight are
  deliberately concentrated here. The Knowledge Compiler produces candidates; the
  Validator decides what is real.
- **Learning Queue**: classifies each experience and routes it to the right store —
  but only the Validator promotes anything past `draft`.

---

## 5. Data Model (canonical)

**One SQLite database holds everything** — relational rows, vectors, and literal text:
- Vectors live in a `sqlite-vec` virtual table (`vec0`), joined to `DocumentChunk` by id.
- Literal / full-text search uses an **FTS5** virtual table over chunk text (+ BM25 ranking).
- No separate vector service (no Chroma), no separate search engine. One file, one
  backup, one transaction boundary. Schema is Postgres-portable for a later move, but
  v1 is SQLite-only.

```sql
DocumentChunk(id, domain_pack_id, source_file, page, section_title, text, metadata_json, created_at)
-- vector search:  vec_chunks       (vec0 virtual table: chunk_id, embedding[768])
-- literal search: fts_chunks       (FTS5 virtual table: chunk_id, text, section_title)
Memory(id, type[fact|preference|correction|warning], content, confidence, source, created_at, status)
Skill(id, domain_pack_id, name, trigger, goal, preconditions, steps_json, tools_needed_json,
      validation_checks_json, examples_json, version, status[draft|tested|approved|deprecated])
Episode(id, task, user_request, retrieved_context_json, actions_json, result,
        user_feedback, success_score, created_at)
Lesson(id, situation, mistake, correction, evidence, should_apply_when,
       should_not_apply_when, confidence, status)

-- INNER-LOOP tests (cheap, fast, model/user/agent-authored, editable):
EvalCase(id, domain_pack_id, question_or_task, expected_behavior, source, pass_criteria,
         author[model|user|agent], suite_tag, status)

-- the self-improvement spine (NEW — the actual product):
DomainPack(id, name, target_gdpval_occupation, curriculum_json, instructions,
           status, score_history_json, created_at)
GdpvalTask(id, domain_pack_id, prompt, reference_deliverable, rubric_json, LOCKED=true)
           -- ★ North-Star: frozen, NOT model-authored, never trained on directly (§11.5)
Adapter(id, domain_pack_id, path, base_model, train_example_ids_json,
        score_wholesystem, score_weightsonly, status[candidate|champion|rolled_back],
        created_at)
LearningJob(id, type[ingest|train|grade], domain_pack_id, status[queued|running|paused|done|failed],
            progress, created_at)   -- background queue, surfaced in UI (§6.6)
AdapterTrainingExample(id, domain_pack_id, input, ideal_output, source_lesson_id, approved_by, created_at)
```

### 5.1 The learning classifier (routing rules)
Every new experience is classified, then routed:

| Experience | Routes to |
|------------|-----------|
| "The default timeout is 30s" | DocumentChunk / Memory(fact) + RAG |
| "Always validate inputs before saving" | Skill (procedural) |
| "User prefers concise bulleted answers" | Memory(preference) |
| "Model confused parameter X and Y" | Lesson(correction) + EvalCase |
| "Use this formatting style in examples" | Memory(style) → later AdapterTrainingExample |

### 5.2 Status lifecycle (promotion rules)
```
draft  → tested    : 1 successful human-confirmed run
tested → approved  : ≥3 successful runs OR explicit user approval
*      → deprecated: superseded, contradicted, or failed regression
```
Only `approved` lessons are eligible for adapter datasets.

### 5.3 Knowledge Lifecycle — conflict, versioning, forgetting *(folded gap)*
The system *accumulates* knowledge, so it needs explicit rules for when knowledge
collides, changes, or goes stale. Without these it silently holds contradictions.

- **Conflict / contradiction.** On ingest or correction, check new items against existing
  Memory/chunks for direct contradiction (same subject, incompatible value). On conflict,
  precedence = **(1) explicit user correction > (2) more-recent source > (3) higher source
  authority > (4) higher confidence**. The loser is set `deprecated` with a pointer to the
  winner (never silently deleted). Surface unresolved conflicts to the user.
- **Document versioning / re-ingest.** Documents are content-hashed. Re-uploading a changed
  doc creates a new `version`; old chunks for that source are marked superseded (kept for
  citations to old episodes, excluded from default retrieval). Dedup identical chunks by
  content hash → indexed-id map (avoids double-counting).
- **Forgetting / pruning.** Low-confidence, never-retrieved, or `deprecated` items decay:
  a periodic GC drops or archives Memory/Lessons below a confidence floor that haven't been
  used in N retrievals. Forgetting is as important as remembering — unbounded stores rot.
- **Embedding-dim migration.** Changing the embedder re-embeds all chunks into a new
  `sqlite-vec` table (offline re-ingest); the old table is dropped after the new one passes
  a retrieval-recall check.

---

## 6. The Learning Loop (runtime contract)

```
1. receive task / material
2. understand & (if material) compile knowledge
3. classify: fact? procedure? correction? tool-trace? preference? example?
4. retrieve relevant knowledge + skills
5. plan
6. answer OR execute one bounded tool call
7. observe + check (validator)
8. ask user for approval/feedback when required
9. log episode
10. extract lesson → validate → store (memory/skill/eval)
11. if repeated & reliable → queue as adapter training example
```

Two trust levels for lesson promotion:
- **Early**: model proposes → validator checks → **user approves** → store.
- **Later (earned trust)**: model proposes low-risk lesson → auto-validator approves → store.

### 6.1 Context Assembly & Token Budget *(folded gap)*
Step 4 ("retrieve") and step 5 ("plan") need an explicit budget — the 32k window is a
hard constraint and "stuff everything in" silently degrades quality. The Orchestrator
builds each prompt from a fixed budget, in priority order, truncating the lowest tier first:

```
system + task instructions      (always)
active skill card(s)            (matched by trigger, §6.2)
retrieved doc chunks            (top-k after RRF + dedup; cited)
relevant memories               (top-m by relevance; preferences + applicable lessons)
recent conversation             (truncated to remainder)
```
Each tier has a token cap; chunks/memories are de-duplicated and ordered most-relevant-last.
If over budget, drop from the bottom (older conversation) before dropping retrieved evidence.

### 6.2 Trigger / Similarity Matching *(folded gap)*
"Apply the skill/lesson on the next *similar* task" needs a concrete matcher. Each Skill
`trigger` and Lesson `should_apply_when` is embedded; at task time the task is embedded and
matched by cosine similarity above a threshold, optionally confirmed by a cheap LLM yes/no
("does this rule apply here?"). `should_not_apply_when` is a negative guard. This is what
turns a stored row into actually-reused behaviour.

### 6.3 Lesson Extractor *(folded gap)*
The thing that produces lessons (loop step 10) is the same Gemma model, run with a dedicated
extraction prompt, triggered on: (a) any user correction, (b) any failed episode, (c)
optionally a batch pass over recent successful episodes to mine reusable procedures. It
outputs a structured `Lesson` candidate (always `draft`) — never auto-promoted (§11).

### 6.4 Tool-loop bounds *(folded gap)*
The act→observe→recover loop (P3) is bounded: max retries per step, max steps per task, and
a hard stop that hands back to the user on repeated failure. No unbounded self-recovery.

### 6.5 The Self-Improvement (outer) loop — the actual product
The runtime loop above (§6) answers a single task. The **outer loop** is what makes the
model *get better*, and it's the reason the system exists:

```
1. MEASURE     run the target GDPval occupation set → score (baseline)
2. DIAGNOSE    find weakness: lowest-scoring tasks, or a poor live chat answer
3. ACQUIRE     get material — builder seeds a Domain Pack, OR model emits a
               "learning request" (topics + suggested sources), OR asks the user
4. DISTILL     Knowledge Compiler → chunks + skills + training examples + self-tests
5. TRAIN       background LoRA on validated examples (throttled, §6.6)
6. RE-MEASURE  re-run GDPval (locked) + the inner self-tests
7. GATE        keep the adapter only if the locked North-Star improved with no
               regressions; else roll back and try different material/hyperparams
8. REPEAT      next weakness → the score curve climbs
```
This loop runs in the background and is **continuous, not a phase**. Its progress (current
score, what's being studied, last delta) is what the UI mainly shows. **Honesty rule:** the
loop optimizes the *whole-system* score but always reports the *weights-only* score beside
it, so genuine internalization is visible and never conflated with retrieval scaffolding.

### 6.6 Background execution & resource priority *(critical constraint)*
"Learning must not tier down current usage." On one machine, inference and LoRA training
contend for the same GPU (Metal/CUDA), so this is a scheduling problem, made explicit:

- **Inference always preempts.** Live chat gets the device; training is a *lower-priority
  background job* that yields. A small reserved inference headroom is never used by training.
- **Job queue.** Ingestion and training are async jobs (status: queued/running/paused/done),
  surfaced in the UI. The user keeps chatting while a job runs.
- **Throttle / idle-bias.** Training runs in small steps, pauses under active load, and can
  be biased to idle periods. Long runs are checkpointed so they can pause/resume.
- **Offload option (cross-platform payoff).** Heavy training can be sent to the Linux/CUDA
  box while the Mac stays responsive for chat — same codebase, just a different `device`.
- **Memory budget.** 48 GB holds the inference model + a LoRA train concurrently for 12B;
  if a tier doesn't fit, training offloads or the model serves quantized while training.

---

## 7. Model Selection & Serving

### 7.1 Reasoning core (user-requested starting point)
**Model-agnostic — Gemma is the default, not a hard dependency.** Any HF causal-LM works by
changing `model.name` alone (Qwen, Llama, Mistral, …); LoRA target modules auto-infer per
architecture. The real round-trip is tested on Llama **and** Qwen2 (`tests/test_real_backend.py`).
Start with a Gemma instruction model, frozen. Candidate tiers:

| Tier | Model (as requested) | When to use |
|------|----------------------|-------------|
| Light | **Gemma E4B IT** | Fast local MVP, P0/P1 smoke tests, low-RAM |
| **Default** | **Gemma 12B IT** | Best balance for planning + tool use + RAG |
| MoE | **Gemma 26B-A4B IT** | Stronger reasoning at ~4B active params, if it fits |

> **Model-availability note (verify before P0):** confirm exact Hugging Face model IDs.
> The closest *currently-shippable* Gemma weights are the `google/gemma-3-*-it` family
> (e.g. 12B, 27B) and `gemma-3n` (E2B/E4B). If exact "Gemma 4 / 26B-A4B" weights aren't
> published yet, pin the nearest available Gemma checkpoint via `model.name` (§7.3) so
> swapping is a one-line change. Do not hard-code the model anywhere except config.
> PEFT supports Gemma for LoRA out of the box.

### 7.2 Serving + training runtime (cross-platform, single stack)
Because adapters are first-class from day 0 and the system must run on **both** macOS
(Apple Silicon) and Linux (NVIDIA/CPU), train and serve share **one portable stack**:

- **Hugging Face Transformers + PEFT** for both inference and LoRA training.
- **Native adapter hot-swap** via PEFT (`load_adapter` / `set_adapter`) — no GGUF
  rebuild per adapter (the reason Ollama was rejected for an adapter-centric design).
- **Device abstraction:** `cuda` (Linux/NVIDIA) → `mps` (Apple Silicon) → `cpu` fallback,
  chosen at runtime. Same code path everywhere.
- **Quantization is config + platform driven:** 4-bit QLoRA (bitsandbytes) on CUDA;
  bf16 LoRA on MPS (bitsandbytes is CUDA-only — do **not** assume it on Mac). 48 GB
  unified memory fits Gemma-12B bf16 + LoRA training simultaneously.
- Wrapped behind an **LLM gateway** interface so an optional faster serve path
  (llama.cpp GGUF, also cross-platform) can be added later without touching callers.
- **Ruled out by the cross-platform rule:** MLX (Mac-only), vLLM (Linux/CUDA-only),
  Ollama (adapter iteration requires GGUF rebuilds).

### 7.3 Config contract (single source of truth)
```yaml
model:
  runtime: transformers       # transformers (default) | llamacpp (future)
  name: google/gemma-...-12b-it   # swap-only; never hard-coded elsewhere
  device: auto                # auto → cuda | mps | cpu
  quantization: auto          # auto → 4bit(QLoRA) on cuda | bf16 on mps
  context_window: 32768
  temperature: 0.2            # low for grounded extraction
adapter:
  enabled: true               # day-0
  active: null                # name of currently hot-swapped adapter, or null (base)
  registry_dir: ./adapters
embedding:
  name: nomic-ai/nomic-embed-text-v1.5   # sentence-transformers, runs on cuda|mps|cpu
  dim: 768
  query_prefix: "search_query: "         # nomic uses task prefixes; docs: "search_document: "
```

### 7.4 Embeddings (RAG)
- **Decided:** `nomic-embed-text-v1.5` via `sentence-transformers` (768-dim, runs on
  cuda/mps/cpu — cross-platform), stored in `sqlite-vec`.
- Retrieval is **hybrid**: `sqlite-vec` (semantic) + FTS5/BM25 (literal) fused by RRF.
- **Asymmetric-encoding caveat** (in config, not code, so embedders stay swappable):
  nomic uses **task prefixes** — queries get `search_query: `, documents get
  `search_document: `. Other models differ (Arctic uses CLS pooling + its own query
  prefix). Encode the rule in config; never bake a prefix into code.
- **Dimension lock-in note:** the `sqlite-vec` table has a fixed dim (768). Swapping to a
  different-dim embedder requires a re-embed + schema rebuild — so "swap-only" is true for
  same-dim models; a dim change is a migration (handled by re-ingest, §Knowledge Lifecycle).

### 7.5 Hardware targets
- Dev machine: M3 Max / 48 GB (fits 12B bf16 + LoRA, or 27B 4-bit). Linux target: any
  CUDA GPU ≥16 GB for 12B 4-bit, or CPU (slow but functional).
- P0 task: benchmark tokens/s + memory for E4B vs 12B vs 26B-A4B on **both** a Mac and a
  Linux box; record in `docs/benchmarks.md` before committing a default per platform.

---

## 8. Tech Stack — **DECIDED** (no alternatives; v1 is locked)

This is the committed stack. The only swap-by-config surface is the model + embedder
name (§7.3). Everything else below is fixed for v1.

| Concern | **Decision** | Why this and not the alternative |
|---------|-------------|----------------------------------|
| Language | **Python 3.11+** | Transformers/PEFT, Playwright, sqlite-vec, parsers all first-class |
| Model serving **+ training** | **HF Transformers + PEFT (LoRA)**, one stack | cross-platform (cuda/mps/cpu); native adapter hot-swap; train==serve weights |
| Default model | **Gemma 12B IT** (4-bit on CUDA / bf16 on MPS) | best planning+tool-use balance that fits both targets |
| Device select | **`cuda → mps → cpu`** auto | one code path on Mac and Linux |
| **Storage (all of it)** | **SQLite**, one file | one DB for rows + vectors + literal search; one backup, one txn |
| Vector search | **`sqlite-vec`** (`vec0` virtual table) | in-process, no extra service; beats running Chroma/Qdrant locally |
| Literal / full-text | **SQLite FTS5** + BM25 | exact-term recall (versions, API names, codes, clause IDs) embeddings miss |
| Fusion | **Reciprocal-rank fusion** in app code | combine vec + FTS5 ranks; trivial, debuggable |
| Embeddings | **`nomic-embed-text-v1.5`** via sentence-transformers (768-d) | cross-platform; strong small embedder |
| Doc parsing | **`pdfplumber`** (text+layout), **`python-docx`**, **`openpyxl`** | layout-aware; covers PDF/DOCX/XLSX |
| OCR fallback | **EasyOCR** | scanned/low-text PDFs; flag low-confidence for human review |
| Browser tools | **Playwright** (default, sandboxed) **+ BrowserMCP** (user's real Chrome) | Playwright for deterministic/unattended; BrowserMCP for logged-in sessions (§9) |
| Adapter registry | **dir of LoRA adapters + SQLite registry table** | version, hot-swap, A/B, rollback — from day 0 |
| Background jobs | **in-process async job queue** (threaded worker + SQLite `LearningJob`) | local, no Celery/Redis; inference preempts training (§6.6) |
| **GDPval grader** | **LLM-judge** (rubric + reference deliverable), calibrated | the locked North-Star oracle (§12); judge model is config |
| API + UI | **FastAPI** + minimal HTMX web UI | upload + chat + **approval gate** + learning progress in one local app |
| **Validator/Tester** | **pytest + custom eval runner** (first-class subsystem) | see §11/§12 — the most-invested component |
| Config | **pydantic-settings + YAML** | swap-only model/embedder; nothing else dynamic |
| Migrations | **plain SQL files + a tiny runner** | no ORM; schema stays inspectable |

**Not chosen, on purpose:** MLX (Mac-only) and vLLM (Linux/CUDA-only) — both fail the
Mac+Linux requirement; Ollama (adapter iteration needs GGUF rebuilds — kills day-0
hot-swap); Chroma/Qdrant/pgvector (extra service for no benefit); Postgres (premature
for single-user); LangChain/LlamaIndex (hidden control flow we want explicit); an ORM.
**Optional later:** llama.cpp GGUF serve path (cross-platform) for faster inference, behind
the same LLM-gateway interface — not v1.

---

## 9. Tool API (bounded, allowlisted)

Phase-gated. The agent never gets raw OS control.

```python
# Read-only (P1–P2)
read_pdf(path) -> text+pages
search_documents(query, filters) -> chunks
read_file(path) -> text

# Write-local (P2–P3, human-gated for new files)
write_report(path, content)
write_skill(skill) -> requires validation

# Browser, sandboxed (P3, read-only first → form-fill → submit w/ approval)
open_url(url)
click(selector)
type_text(selector, text)
download_file(url, dest)

# Learning control (the self-improvement actions — P2/P3)
request_learning(topics, suggested_sources) -> LearningJob   # the "study these" flow (§10.3)
propose_validator(spec) -> EvalCase(author=model, status=draft)  # self-authored test (§11.5)
get_self_score(domain_pack) -> {wholesystem, weightsonly}    # read its own GDPval standing

# Always
ask_user_confirmation(prompt) -> bool   # required before any outward/irreversible action
                                         # AND before any background learning job starts
```

Tool-call escalation order in P3: **read-only → download → form-fill → submit (human approval)**.
A `request_learning` call queues a background job (§6.6) only after user approval — the model
never silently self-trains.

**Browser backends (two options, same bounded API above):**
- **Playwright (default):** deterministic, sandboxed, cross-platform, scriptable for skill
  replay/validation — preferred for the procedure validator and unattended runs.
- **BrowserMCP (`@browsermcp/mcp`, already connected to the user's Chrome):** available when
  the system needs the user's *real, logged-in* browser session (sites behind a login the
  user is already authenticated to). Driven via MCP. Use this when Playwright's fresh
  sandbox can't reach gated content; keep the same approval gates and escalation order.
- The Tool Executor abstracts both behind `open_url/click/type_text/download_file`, so a
  skill is backend-agnostic. *(Note: BrowserMCP is the system's tool; when **the builder/
  Claude** needs a browser during development, that's claude-in-chrome, not this.)*

---

## 10. The Knowledge Compiler (per-input-type extraction)

| Input | Extracts |
|-------|----------|
| Book/manual | definitions, concepts, formulas, examples, chapter summaries, Q&A pairs, prerequisites |
| Business process | roles, steps, inputs, outputs, deadlines, exceptions, approval points, risks |
| Video (pre-converted) | transcript, screen states, actions, sequence, decision points, warnings → skill card |
| Computer workflow | tool calls, selectors, forms, files, success criteria, error recovery |

**Video pipeline (P3+):** `video → transcript (ASR) → keyframes → detected UI actions →
step procedure → user validation → skill card → sandbox replay`. Never raw-video-to-weights.

### 10.1 Skill Execution Semantics *(folded gap)*
A skill is only "tested" if it can actually be **replayed** (§11). So `steps_json` is **not**
free prose — each step is a structured record: `{intent, tool, args, expected_postcondition}`.
Steps reference the bounded Tool API (§9) by name. Natural-language intent is kept for the
human and for the model's planning, but execution + the procedure validator run on the
structured `tool`/`args`/`postcondition`. A step with no checkable postcondition cannot pass
validation. This is the bridge between a "skill card" (P2) and the "tool executor" (P3).

### 10.2 The Domain Pack — the unit of teaching
A **Domain Pack** bundles everything needed to make the model competent at one domain/
occupation. It is the single abstraction that unifies "builder seeds it" and "user teaches
it via chat":

```
DomainPack
    id, name, target_gdpval_occupation
    curriculum        # ordered list of sources (books, PDFs, links, worked examples)
    instructions      # how to study this: what to extract, what "good" looks like
    skills[]          # generated skill cards (§5, §10.1)
    validators[]      # self-authored tests for this domain (§11.5)
    eval_tasks[]      # GDPval-linked tasks used to score progress (NOT model-authored)
    adapters[]        # LoRA(s) trained for this domain, with scores
    status, score_history
```
- **Builder path (my mission):** for the first target occupation, I hand-assemble the
  curriculum, write the study instructions, and wire the GDPval eval tasks + an initial
  grader. This is the "documents and instructions a human teacher would prepare."
- **Chat path:** the running system generates a new Domain Pack from a conversation
  ("learn X; here are some links") — same structure, produced autonomously.
- A pack is **inspectable and editable** end-to-end; the user (or an external agent via API)
  can fix the curriculum, edit a validator, or swap an adapter.

### 10.3 Self-directed learning — the "study these" flow
When the model answers poorly (low confidence, failed self-test, or user says "that's
wrong"), it can initiate learning instead of just apologizing:

```
1. Model self-assesses → "I'm weak on <topic>."
2. Model emits a LEARNING REQUEST: topics + suggested source types/links,
   or asks the user to provide sources (pdfs, urls).
3. User approves / drops material (one click; UI shows the request).
4. System runs the outer loop (§6.5) in the BACKGROUND (§6.6) — chat stays live.
5. UI shows progress: queued → studying → training → re-measured (Δscore).
6. When done, the new competence is available; the original question can be retried.
```
This makes the same machinery the builder uses available to a **non-technical user through
plain chat** — the core requirement. The model never silently self-trains: a learning
request is surfaced and (by default) approved before background work starts.

---

## 11. Validation System — ★ THE MOST IMPORTANT SUBSYSTEM ★

> This is the part the whole product lives or dies on. A learning system without a
> strong tester does not "learn" — it **memorizes its own mistakes and reuses them with
> confidence.** Every other component produces *candidates*; the Validator/Tester is the
> only thing that converts a candidate into trusted, promotable knowledge. It gets the
> most engineering, the most tests, and the most review attention. It is built in **P0**
> (the eval runner) and deepened in **every** subsequent phase.

**Hard rule:** nothing advances past `draft` without passing the relevant validators.
No exceptions, no "the model seemed sure," no auto-promotion in early phases.

### 11.1 The six validators (each sets/advances status)
| Validator | Question it answers | Fails → |
|-----------|---------------------|---------|
| **Source** | Is the claim backed by a retrieved chunk (with page/section)? | reject answer; flag uncited |
| **Procedure** | Does the workflow actually run end-to-end in the sandbox (replay)? | skill stays `draft` |
| **User** | Did the human approve this lesson/action? | no promotion |
| **Tool** | Did the action's postconditions actually hold (file exists, value matches)? | mark episode failed |
| **Regression** | Does this new skill/adapter break any prior `EvalCase`? | block merge / block deploy |
| **Safety** | Is this action allowed at this phase, and does it need approval? | require approval / deny |

These six are the **inner** validators (fast, per-item). Above them sits the **locked GDPval
grader** (§12) — the North-Star that gates *adapter deployment*: an adapter ships only if the
benchmark the model cannot author or train on goes up. Inner validators keep each item honest;
the North-Star keeps the whole system honest.

### 11.2 What "tested" actually requires
- Every **Lesson** must ship with at least one **EvalCase** that would catch its
  regression. A lesson without a test is not promotable — it stays `draft`.
- Every **Skill** must pass a **sandbox replay** before `tested`, and the full
  regression suite before `approved`.
- Every **answer** in graded mode must carry a citation the Source validator accepts;
  uncited claims count as failures (target: **0**).

### 11.3 Why it is weighted so heavily
- It is the mechanism that makes "learning = reusable improvement **validated by future
  performance**" literally true.
- It is the regression gate that lets us train+deploy adapters (day-0) without silently
  breaking P1–P3.
- It is the safety boundary that keeps tool actions and high-stakes output human-approved.
- Concentrating investment here is cheaper than debugging a system that has quietly
  learned wrong rules and now applies them everywhere.

### 11.4 How citation verification & grading actually work *(folded gap)*
The two hardest validator mechanics, made concrete:

- **Source/citation verification.** Not string-match. The model must emit answers as claims
  each tagged with the chunk id(s) it used. The Source validator checks **entailment**: does
  the cited chunk actually support the claim? v1 = a cheap NLI/LLM-judge entailment call
  ("does this passage support this sentence? yes/no"); cited-but-unsupported = fail, same as
  uncited. This is what makes the "0 uncited claims" metric enforceable.
- **EvalCase grading.** `pass_criteria` is typed per case: `exact` (string/number/regex —
  preferred, deterministic), `contains` (key facts present + correct citation), or `judge`
  (LLM-as-judge against `expected_behavior`, for free-form answers). To avoid Gemma-grading-
  Gemma circularity, judge-graded cases must include an anchored rubric + a few human-graded
  gold examples; flagged-uncertain judgments are queued for human review. Prefer `exact`/
  `contains` wherever possible; reserve `judge` for genuinely free-form output.
- **Authoring.** EvalCases come from three sources: auto-generated Q&A from ingested docs
  (human-spot-checked), every user correction (becomes a case), and skill postconditions.

### 11.5 Self-authored validators + the anti-gaming lock *(critical)*
The model **writes its own validators/testers** for what it's learning (a domain's tricky
cases, edge conditions, "did I get the units right" checks). This is required — it's how the
inner loop gets dense, domain-specific signal cheaply. But self-grading invites **Goodhart's
law**: train to pass your own tests and you learn to cheat. Two-tier defense:

- **Inner-loop validators = model-authored, cheap, disposable.** Fast signal during study.
  Editable by the user (by hand) or by **other AI agents via API**. Gameable — but cheap to
  fix and never the final word.
- **North-Star = locked, NOT model-authored.** The GDPval task set + reference deliverables
  are curated/frozen; the model cannot see, author, or train directly on them. **Improvement
  only counts on the locked North-Star.** This is the un-gameable oracle.
- **Independence.** The North-Star grader (LLM-judge) runs from a separate config/prompt
  than the model being trained, calibrated against human/frontier grades (§12).
- **Provenance.** Every validator records `author: model | user | agent` and `status`
  (§5.2), so a self-authored test is visibly distinct from a human-approved one.

---

## 12. Evaluation & Metrics — the Fitness Function

Evaluation is not a test suite at the end — it is the **fitness function the whole system
optimizes**. You can only self-improve as fast as you can measure, so the grader is the
spine.

### 12.1 Two tiers of evaluation
- **North-Star (slow, locked): GDPval.** The target occupation's tasks + reference
  deliverables. Frozen, not model-authored, not trained on directly. This is the only score
  that "counts." Graded by an **LLM-judge** (rubric + reference comparison) for the inner
  loop, **calibrated** periodically against real human/frontier grades so the proxy doesn't
  drift. Real human grading is the occasional ground-truth checkpoint.
- **Inner-loop (fast, dense): self-tests + domain EvalCases.** Cheap signal during study
  (§11.5), model-authored + user/agent-editable. Used to steer learning between North-Star
  runs; never the final arbiter.

### 12.2 The two numbers we always report
| Number | What it measures | Role |
|--------|------------------|------|
| **Whole-system GDPval** | model + RAG + skills + tools + adapters, all on | the **optimization target** |
| **Weights-only GDPval** | adapter on, **retrieval/skills OFF** | proof of **internalization** (the model itself got smarter, not just the binder) |

The gap between them = how much is real internalization vs. scaffolding. Watching the
weights-only line rise is how you *see the model actually learning*.

### 12.3 Success criteria (v1)
| Criterion | Target |
|-----------|--------|
| **Whole-system GDPval on target occupation** | **monotone-improving curve** over iterations vs. raw-model baseline |
| **Weights-only GDPval** | measurably above raw baseline (internalization is real, not just RAG) |
| North-Star integrity | benchmark never model-authored or trained on directly (hard rule) |
| Judge–human grade agreement | within an agreed tolerance at each calibration checkpoint |
| Live-chat latency during background learning | **no regression** vs. idle (the "don't tier down" rule) |
| Regressions deployed | 0 — an adapter ships only if North-Star improves with no regressions |

### 12.4 Adapter gate (continuous / day-0)
Deploy a LoRA **only if** the **locked GDPval North-Star improves** and no prior EvalCase
regresses. Else rollback. Track every adapter's whole-system + weights-only scores in the
registry; A/B the candidate against the current champion before promotion.

---

## 13. Phased Delivery Plan

> Phases build the **machinery**; the self-improvement outer loop (§6.5) and the Adapter
> Track run *on* that machinery. The headline deliverable is not "P3 done" — it is a
> **measured GDPval improvement curve** on a target occupation (M-A below, §14).

### Phase 0 — Foundation *(scaffolding)*
**Deliverables:** repo scaffold, config layer, cross-platform LLM gateway (Transformers +
PEFT, `cuda→mps→cpu`), embedder wiring (sentence-transformers), **single SQLite DB**
(all tables incl. `DomainPack`/`GdpvalTask`/`Adapter`/`LearningJob` + `sqlite-vec` + FTS5),
FastAPI skeleton, **eval runner + GDPval grader harness (the Validator's foundation — built
first)**, **background job runner (inference preempts training)**, **LoRA
train→hot-swap→rollback skeleton (adapters are day-0)**, CI, model benchmark doc.
**Exit:** model answers via gateway on Mac *and* Linux; a **stub GDPval task grades
automatically**; **a throwaway LoRA round-trips: train→hot-swap→eval→rollback**; a dummy
training job runs in the background **without degrading chat latency**; CI green;
`docs/benchmarks.md` records E4B/12B/26B-A4B tokens/s + memory per platform.

### Phase 1 — Knowledge intake *(into a Domain Pack)*
**Deliverables:** Domain Pack ingest (parse→chunk→embed→store with page/section metadata,
linked to a pack), hybrid retriever, cited-answer generator, citation/source validator,
correction capture (→ Memory + Lesson + EvalCase). **First real GDPval baseline measured.**
**Exit:** seed one occupation's Domain Pack; **record its baseline GDPval score**; answer
questions with citations; corrections are captured and reused on re-ask.

### Phase 2 — Skills + self-authored tests
**Deliverables:** Skill schema + library, procedure extractor (material → skill card with
checkable postconditions), **model authors its own validators** (`propose_validator`),
user/agent edit path, versioning + status lifecycle, inner-loop self-test runner.
**Exit:** system generates skill cards **and** its own EvalCases for the domain; user (or an
agent via API) edits a validator; skills reused on new tasks; regression validator confirms
no eval breakage; inner-loop tests give dense signal between GDPval runs.

### Phase 3 — Tool use + self-directed learning
**Deliverables:** bounded tool API (incl. `request_learning`), Playwright sandbox
(read-only→form-fill→submit-with-approval), episode logging, lesson extraction from tool
traces, **the "study these" flow end-to-end** (§10.3), human-confirmation gate.
**Exit:** model detects its own weakness on a live question, emits a learning request,
**runs acquire→distill→train→re-measure in the background while chat stays live**, and the
target GDPval score improves — all surfaced in the UI, all approval-gated.

### ★ Adapter Track — Continuous, from P0 (not a final phase)
The adapter loop is **infrastructure built in P0** and then **run continuously** as each
later phase produces validated examples. It is parallel to P1–P3, not after them.

**P0 builds:** training-dataset builder (approved examples only), LoRA training (PEFT,
cross-platform), GDPval-grader integration, adapter registry, hot-swap, rollback, A/B compare.
**Then, continuously:** as the Domain Pack accrues `approved` examples (distilled knowledge,
procedure-following, tool-use patterns, corrections), an adapter is trained and deployed
**only if the locked GDPval North-Star improves with zero regressions**; else rollback.

**What adapters internalize:** domain competence + behaviour (how to reason/structure work in
the domain, procedure-following, phrasing, asking for missing info). Facts stay in RAG/memory.

**Cadence:** triggered by accumulation, **not** per-interaction — when ≥N new `approved`
examples exist (or on a tick): collect → train LoRA → re-run GDPval + inner tests → A/B vs.
champion → promote only if the locked North-Star rose, else discard. Never train on
unvalidated data, and never train on the GDPval tasks themselves.

---

## 14. Milestones & Sequencing

```
M0  Foundation green (P0)            → serving + DB + grader harness + background jobs +
                                       LoRA train→hot-swap→eval→rollback round-trip
M1  Domain Pack + GDPval baseline    → an occupation seeded; cited answers; baseline score
M2  Skills + self-authored tests     → model writes/edits its own validators; dense signal
M3  Self-directed "study these"      → model detects weakness → learns in background, live
★MA THE HEADLINE — GDPval climbs     → first MEASURED improvement curve on the target
                                       occupation: whole-system AND weights-only both up vs.
                                       baseline, gated, no regressions. This is success.
A*  Adapter track (continuous)       → from M0 onward, train+gate+deploy/rollback whenever
                                       validated examples accrue (parallel to M1–M3, feeds MA)
```

The point of M0–M3 is to reach **MA**: a graph of the locked GDPval score rising over
iterations, with the weights-only line proving real internalization. Every milestone ends
with: eval suite green + a demo of the current GDPval standing for the target occupation.

---

## 15. Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Small model weak at planning/tool use | Default to 12B; keep model swappable via config; lean on retrieval + skills, not raw recall |
| Exact "Gemma 4 / 26B-A4B" weights unavailable | Pin nearest `google/gemma-3-*` HF checkpoint via config (§7.3); benchmark before committing |
| **Cross-platform drift (Mac vs Linux)** | Single Transformers+PEFT stack, device-abstracted; CI/benchmark on **both**; bitsandbytes(4-bit) only assumed on CUDA, bf16 on MPS |
| Transformers inference slower than llama.cpp/vLLM | Acceptable for local single-user; optional llama.cpp serve path later behind the gateway |
| System learns mistakes | Mandatory validators + status lifecycle; no auto-promotion early |
| Hallucinated citations | Source validator checks entailment (§11.4); 0-uncited is a hard metric |
| Knowledge contradictions accumulate | Conflict precedence + deprecate-not-delete + forgetting GC (§5.3) |
| Tool actions cause harm | Allowlisted tools, sandbox, escalation order, bounded loop (§6.4), human approval before outward actions |
| Adapter regressions (day-0 adapters) | Regression gate + rollback + A/B; approved-only training data; never deploy unless eval improves |
| Scanned-PDF parsing failures | OCR fallback (EasyOCR); flag low-confidence extractions for human review |
| Scope creep toward "control my whole computer" / GA over-build | Non-Goals + §18 deferred list enforced; phase gates |

---

## 16. Open Questions (to resolve before/within P0)

1. Confirm exact `google/gemma-3-*` HF checkpoints to use; pick P0 default (E4B vs 12B vs
   26B-A4B) after benchmarking on **both** Mac (MPS) and the Linux/CUDA target.
2. Linux target spec (GPU VRAM or CPU-only) — sets the feasible model tier on that platform.
3. **Which GDPval occupation to target first**, and its curriculum (the first Domain Pack
   the builder hand-assembles). Pick one where the small model is clearly weak and material
   is obtainable.
4. **GDPval task access** — how we obtain the occupation's tasks + reference deliverables
   (dataset availability/licensing), and how we build held-out tasks the model never sees.
5. **Judge model for the grader** — which model grades GDPval (a stronger/different model is
   safer than Gemma-grades-Gemma), and the calibration protocol against human grades (§12).
6. Multilingual/locale handling — if non-English material is in scope, FTS5 tokenizer
   + embedder choice need a recall check on that language.
7. `N` threshold for adapter training cadence (how many `approved` examples trigger a run).

**Resolved (locked in this revision):** runtime = **HF Transformers + PEFT**, one
cross-platform stack (cuda→mps→cpu), adapters first-class from day 0; storage = single
SQLite (sqlite-vec + FTS5); embedder = `nomic-embed-text-v1.5` (768-d, sentence-transformers);
UI = FastAPI + minimal HTMX web. Full stack in §8; deferred GA concerns in §18.

---

## 17. The Core Principle (restated)

> **Take a small model that is weak in a domain and make it measurably strong — by letting
> it study, write its own tests, and train itself in the background, with a held-out
> benchmark (GDPval) it does not control as the judge. Improvement only counts when that
> locked benchmark goes up.**

You can only self-improve as fast as you can measure, so the benchmark is the spine and the
Validator/Tester is the most important component. Facts live in RAG/memory (editable,
citable); competence is internalized into LoRA adapters (gated, rollback-able). The model is
the reasoning core inside a loop that acquires domain skill, proves it on an oracle it can't
game, and keeps only what genuinely made it smarter. A non-technical user drives all of this
from plain chat; the prize is the **intelligence core**, not the UI.

---

## 17b. What the real-Gemma run exposed — roadmap (grounded findings)

Running the loop on real Gemma 3 (not just the stub) surfaced concrete gaps that the stub
could not. These are the prioritized next work items:

1. **Catastrophic forgetting mitigation (in progress).** An aggressive LoRA raised
   weights-only internalization but *regressed* whole-system (retrieval-augmented) answers —
   the regression gate correctly rolled it back, but the gate only *catches* forgetting.
   **Implemented mitigations:** replay/rehearsal anchors (`replay_anchors`) and **O-LoRA**
   (`ortho_lambda`) — a new adapter is trained with a penalty `Σ‖A_prevᵀA_curr‖²` that keeps
   its LoRA subspace orthogonal to existing champions, so it writes into unused directions
   (validated: O-LoRA measurably lowers cross-adapter subspace overlap, `tests/test_olora.py`).
   Adapter **merging** is also implemented (`cat`, `ties`, `dare_ties` via PEFT) + a
   controller `merge_and_evaluate` that scores a composite across all source domains.
   **Empirical finding (real Gemma, `demo_real_e2e.py`):** single adapters forget; naive
   weight-merge (cat/ties) *interferes* on exact-fact recall at 1B scale; **rehearsal —
   training one adapter jointly on all domains — reliably retains every domain** (both
   fictional codes recalled exactly, retrieval off). So rehearsal is the default
   continual-learning path; merging is available but small-model exact-recall merges need
   **routing/MoE-LoRA** or a larger model. **Still open:** CLoRA, forgetting-curve replay,
   LoRA-expert routing. ([arXiv O-LoRA / CLoRA / merge])
2. **Real grader.** The keyword-coverage stub judge is too high-variance on free-form,
   truncated generation. Production needs the **LLM-judge (`LLMJudge`, wired)** running on real
   GDPval rubrics + reference deliverables, calibrated against human grades (§12).
3. **Training stability at small scale.** 1B-model LoRA on a handful of examples is unstable
   (needs distinct inputs, enough epochs, sane LR — all now configurable). Larger models +
   more curriculum + per-domain hyperparameters are the path to reliable gains.
4. **Adapter composition / registry growth.** Many domain adapters → need merge/route policy
   (which adapter for which task) and interference tests.
5. **Retrieval quality.** Add reranking and chunk-quality scoring to lift whole-system.

These are real, not hypothetical — each was observed in `scripts/demo_real_gemma.py`.

---

## 18. Deferred — local-only assumptions (do NOT build these now)

The system is **local, single-user, trusted-operator**. The following are consciously
**out of scope** for now. Each is listed so we don't accidentally over-engineer for it —
and so the trigger that would put it back in scope is explicit.

| Deferred concern | Why deferred now | Revisit when |
|------------------|------------------|--------------|
| Multi-tenancy / auth / user accounts | one local user | the tool is shared/hosted |
| Secrets vault / encrypted credential store | no remote logins in v1; OS keychain is enough if needed | tools log into real external accounts |
| Compliance / immutable audit infra | Episodes already give a usable local trail | output is used for regulated decisions |
| Internet-facing hardening / rate-limiting / TLS | runs on localhost | exposed beyond the machine |
| Horizontal scale / queue infra / Postgres | single user, SQLite + in-proc jobs suffice | dataset or concurrency outgrows one box |
| **Prompt injection from untrusted content** | docs are user-supplied & trusted in v1 | **P3 tools read untrusted *external* web content** — then treat retrieved text as data-never-instructions and rely on the human-approval gate before any action |
| Cloud deployment / packaging / updates | run from source locally | distributing to others |

**Still in scope even though local** (these are correctness/safety, not GA): the
Validator/Tester (§11), human-approval before irreversible actions, conflict/versioning/
forgetting (§5.3), context budgeting (§6.1), and the adapter regression gate (§11/§13).
Local ≠ careless; it just means we skip the *multi-user/hosted* machinery, not the *learning
correctness* machinery.
