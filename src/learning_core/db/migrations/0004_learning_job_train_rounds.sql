-- Allow the 'train_rounds' job type (iterative 'watch it learn' multi-round training).
-- SQLite can't ALTER a CHECK constraint, so recreate learning_job preserving all rows.
ALTER TABLE learning_job RENAME TO learning_job_old;

CREATE TABLE learning_job (
    id              INTEGER PRIMARY KEY,
    type            TEXT NOT NULL CHECK (type IN ('ingest','train','grade','train_rounds')),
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

INSERT INTO learning_job
    (id, type, domain_pack_id, payload_json, status, progress, result_json, error,
     created_at, updated_at)
SELECT id, type, domain_pack_id, payload_json, status, progress, result_json, error,
       created_at, updated_at
FROM learning_job_old;

DROP TABLE learning_job_old;
CREATE INDEX IF NOT EXISTS idx_job_status ON learning_job(status);
