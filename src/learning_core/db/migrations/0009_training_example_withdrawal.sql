ALTER TABLE adapter_training_example
    ADD COLUMN invalidated INTEGER NOT NULL DEFAULT 0;
ALTER TABLE adapter_training_example
    ADD COLUMN invalidated_reason TEXT;
ALTER TABLE adapter_training_example
    ADD COLUMN invalidated_at TEXT;
