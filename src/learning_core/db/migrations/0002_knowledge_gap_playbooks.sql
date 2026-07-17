-- Durable learned question playbooks for active knowledge-gap diagnosis.
CREATE TABLE IF NOT EXISTS knowledge_gap_playbook (
    domain          TEXT PRIMARY KEY,
    playbook_json   TEXT NOT NULL,
    source          TEXT NOT NULL DEFAULT 'induced_examples',
    status          TEXT NOT NULL DEFAULT 'active'
                      CHECK (status IN ('active','deprecated')),
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_knowledge_gap_playbook_status
ON knowledge_gap_playbook(status);
