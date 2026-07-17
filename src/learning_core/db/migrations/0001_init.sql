-- Learning Core — canonical schema (PRD §5).
-- ONE SQLite DB holds everything: relational rows + vectors (sqlite-vec) + literal (FTS5).
-- The runner substitutes {{EMBED_DIM}} so the vec0 table dim follows config (PRD §7.3).

-- ── Domain Pack: the unit of teaching (PRD §10.2) ───────────────────────────
CREATE TABLE IF NOT EXISTS domain_pack (
    id                      INTEGER PRIMARY KEY,
    name                    TEXT NOT NULL UNIQUE,
    target_gdpval_occupation TEXT,
    curriculum_json         TEXT NOT NULL DEFAULT '[]',
    instructions            TEXT NOT NULL DEFAULT '',
    status                  TEXT NOT NULL DEFAULT 'draft'
                              CHECK (status IN ('draft','active','archived')),
    score_history_json      TEXT NOT NULL DEFAULT '[]',
    created_at              TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ── Knowledge: chunks + hybrid search (PRD §5, §7.4) ────────────────────────
CREATE TABLE IF NOT EXISTS document_chunk (
    id              INTEGER PRIMARY KEY,
    domain_pack_id  INTEGER REFERENCES domain_pack(id) ON DELETE CASCADE,
    source_file     TEXT,
    page            INTEGER,
    section_title   TEXT,
    text            TEXT NOT NULL,
    content_hash    TEXT,                       -- dedup + versioning (PRD §5.3)
    superseded      INTEGER NOT NULL DEFAULT 0, -- excluded from default retrieval
    metadata_json   TEXT NOT NULL DEFAULT '{}',
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_chunk_pack ON document_chunk(domain_pack_id);
CREATE INDEX IF NOT EXISTS idx_chunk_hash ON document_chunk(content_hash);

-- vector search (sqlite-vec). chunk_id mirrors document_chunk.id.
CREATE VIRTUAL TABLE IF NOT EXISTS vec_chunks USING vec0(
    chunk_id INTEGER PRIMARY KEY,
    embedding FLOAT[{{EMBED_DIM}}]
);

-- literal / full-text search (FTS5 + BM25). content rowid = document_chunk.id.
CREATE VIRTUAL TABLE IF NOT EXISTS fts_chunks USING fts5(
    text, section_title,
    content='document_chunk', content_rowid='id'
);

-- ── Memory: typed durable facts/preferences/corrections (PRD §5) ────────────
CREATE TABLE IF NOT EXISTS memory (
    id          INTEGER PRIMARY KEY,
    type        TEXT NOT NULL CHECK (type IN ('fact','preference','correction','warning','style')),
    content     TEXT NOT NULL,
    confidence  REAL NOT NULL DEFAULT 0.5,
    source      TEXT,
    status      TEXT NOT NULL DEFAULT 'draft'
                  CHECK (status IN ('draft','tested','approved','deprecated')),
    superseded_by INTEGER REFERENCES memory(id),
    use_count   INTEGER NOT NULL DEFAULT 0,
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ── Skills: procedures with checkable steps (PRD §5, §10.1) ─────────────────
CREATE TABLE IF NOT EXISTS skill (
    id                   INTEGER PRIMARY KEY,
    domain_pack_id       INTEGER REFERENCES domain_pack(id) ON DELETE CASCADE,
    name                 TEXT NOT NULL,
    trigger              TEXT,
    goal                 TEXT,
    preconditions        TEXT,
    steps_json           TEXT NOT NULL DEFAULT '[]',   -- [{intent,tool,args,expected_postcondition}]
    tools_needed_json    TEXT NOT NULL DEFAULT '[]',
    validation_checks_json TEXT NOT NULL DEFAULT '[]',
    examples_json        TEXT NOT NULL DEFAULT '[]',
    version              INTEGER NOT NULL DEFAULT 1,
    status               TEXT NOT NULL DEFAULT 'draft'
                           CHECK (status IN ('draft','tested','approved','deprecated')),
    created_at           TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ── Episodes: every answer/action, for later learning (PRD §5) ──────────────
CREATE TABLE IF NOT EXISTS episode (
    id                   INTEGER PRIMARY KEY,
    task                 TEXT,
    user_request         TEXT,
    retrieved_context_json TEXT NOT NULL DEFAULT '[]',
    actions_json         TEXT NOT NULL DEFAULT '[]',
    result               TEXT,
    user_feedback        TEXT,
    success_score        REAL,
    created_at           TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ── Lessons: candidate corrections, gated by the validator (PRD §5, §6.3) ───
CREATE TABLE IF NOT EXISTS lesson (
    id                   INTEGER PRIMARY KEY,
    situation            TEXT,
    mistake              TEXT,
    correction           TEXT,
    evidence             TEXT,
    should_apply_when    TEXT,
    should_not_apply_when TEXT,
    confidence           REAL NOT NULL DEFAULT 0.5,
    status               TEXT NOT NULL DEFAULT 'draft'
                           CHECK (status IN ('draft','tested','approved','deprecated')),
    created_at           TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ── Eval cases: INNER-LOOP tests (cheap, model/user/agent-authored) PRD §11.5 ─
CREATE TABLE IF NOT EXISTS eval_case (
    id              INTEGER PRIMARY KEY,
    domain_pack_id  INTEGER REFERENCES domain_pack(id) ON DELETE CASCADE,
    question_or_task TEXT NOT NULL,
    expected_behavior TEXT,
    source          TEXT,
    pass_criteria_json TEXT NOT NULL DEFAULT '{}',   -- {kind: exact|contains|judge, ...}
    author          TEXT NOT NULL DEFAULT 'model'
                      CHECK (author IN ('model','user','agent')),
    suite_tag       TEXT,
    status          TEXT NOT NULL DEFAULT 'draft'
                      CHECK (status IN ('draft','tested','approved','deprecated')),
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ── GDPval tasks: the LOCKED North-Star. NOT model-authored. (PRD §11.5,§12) ─
CREATE TABLE IF NOT EXISTS gdpval_task (
    id                   INTEGER PRIMARY KEY,
    domain_pack_id       INTEGER REFERENCES domain_pack(id) ON DELETE CASCADE,
    prompt               TEXT NOT NULL,
    reference_deliverable TEXT,
    rubric_json          TEXT NOT NULL DEFAULT '{}',
    locked               INTEGER NOT NULL DEFAULT 1,   -- always 1; integrity guard
    created_at           TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ── Adapters: registry with both scores (PRD §5, §12) ───────────────────────
CREATE TABLE IF NOT EXISTS adapter (
    id                   INTEGER PRIMARY KEY,
    domain_pack_id       INTEGER REFERENCES domain_pack(id) ON DELETE CASCADE,
    name                 TEXT NOT NULL UNIQUE,
    path                 TEXT,
    base_model           TEXT,
    train_example_ids_json TEXT NOT NULL DEFAULT '[]',
    score_wholesystem    REAL,
    score_weightsonly    REAL,
    status               TEXT NOT NULL DEFAULT 'candidate'
                           CHECK (status IN ('candidate','champion','rolled_back')),
    created_at           TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ── Background jobs: surfaced in UI; inference preempts (PRD §6.6) ───────────
CREATE TABLE IF NOT EXISTS learning_job (
    id              INTEGER PRIMARY KEY,
    type            TEXT NOT NULL CHECK (type IN ('ingest','train','grade')),
    domain_pack_id  INTEGER REFERENCES domain_pack(id) ON DELETE CASCADE,
    payload_json    TEXT NOT NULL DEFAULT '{}',
    status          TEXT NOT NULL DEFAULT 'queued'
                      CHECK (status IN ('queued','running','paused','done','failed')),
    progress        REAL NOT NULL DEFAULT 0.0,
    result_json     TEXT,
    error           TEXT,
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_job_status ON learning_job(status);

-- ── Adapter training examples (approved only feed training) PRD §5 ──────────
CREATE TABLE IF NOT EXISTS adapter_training_example (
    id              INTEGER PRIMARY KEY,
    domain_pack_id  INTEGER REFERENCES domain_pack(id) ON DELETE CASCADE,
    input           TEXT NOT NULL,
    ideal_output    TEXT NOT NULL,
    source_lesson_id INTEGER REFERENCES lesson(id),
    approved_by     TEXT,
    created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);
