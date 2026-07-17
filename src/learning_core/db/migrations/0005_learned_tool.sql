-- Teachable tools (F46): a user teaches, in plain language, an HTTP API to call
-- or a folder to read; the tool router executes it at answer time. Kind is
-- restricted; the spec carries the sandbox boundary (allowed host / allowed dir).
CREATE TABLE IF NOT EXISTS learned_tool (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  domain_pack_id INTEGER NOT NULL REFERENCES domain_pack(id),
  name           TEXT NOT NULL,
  kind           TEXT NOT NULL CHECK (kind IN ('http_get', 'file_read')),
  spec_json      TEXT NOT NULL,            -- {url_template, host, answer_path} | {allowed_dir}
  triggers       TEXT NOT NULL DEFAULT '', -- space-separated keywords that route a question here
  enabled        INTEGER NOT NULL DEFAULT 1,
  created_at     TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_learned_tool_pack ON learned_tool(domain_pack_id, enabled);
