-- Durable context supplied through active-gap/specialist interviews.
CREATE TABLE IF NOT EXISTS knowledge_gap_context (
    domain          TEXT PRIMARY KEY,
    context_json    TEXT NOT NULL,
    source          TEXT NOT NULL DEFAULT 'interview_response',
    status          TEXT NOT NULL DEFAULT 'active'
                      CHECK (status IN ('active','deprecated')),
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_knowledge_gap_context_status
ON knowledge_gap_context(status);
