-- Verified formula skills: an admitted JSON expression, never arbitrary code.
-- SQLite cannot widen a CHECK constraint in place, so rebuild the small tool table.
DROP INDEX IF EXISTS idx_learned_tool_pack;

CREATE TABLE learned_tool_v2 (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  domain_pack_id INTEGER NOT NULL REFERENCES domain_pack(id),
  name           TEXT NOT NULL,
  kind           TEXT NOT NULL CHECK (kind IN ('http_get', 'file_read', 'formula_expr')),
  spec_json      TEXT NOT NULL,
  triggers       TEXT NOT NULL DEFAULT '',
  enabled        INTEGER NOT NULL DEFAULT 1,
  created_at     TEXT NOT NULL DEFAULT (datetime('now'))
);

INSERT INTO learned_tool_v2
  (id, domain_pack_id, name, kind, spec_json, triggers, enabled, created_at)
SELECT id, domain_pack_id, name, kind, spec_json, triggers, enabled, created_at
FROM learned_tool;

DROP TABLE learned_tool;
ALTER TABLE learned_tool_v2 RENAME TO learned_tool;
CREATE INDEX idx_learned_tool_pack ON learned_tool(domain_pack_id, enabled);
