-- Domain adapters are conditional capabilities, not global personality swaps.
-- Empty scope preserves legacy behavior; newly registered adapters persist
-- domain-neutral terms induced from their verified training inputs.
ALTER TABLE adapter ADD COLUMN scope_terms_json TEXT NOT NULL DEFAULT '[]';
