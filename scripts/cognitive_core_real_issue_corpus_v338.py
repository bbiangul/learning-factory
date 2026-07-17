"""Freeze the feasible v338 revision of the real-issue corpus.

v337 is preserved but rejected before any model call because one promotion
patch/prompt exceeded the preregistered practical decoding envelope. This
revision replaces only that task with an earlier, smaller chronological issue;
selection is independent of model performance.
"""
from pathlib import Path

import cognitive_core_real_issue_corpus as corpus


replacement = {
    "id": "nameparser_237", "repo": "nameparser", "pr": 237, "role": "probe",
    "issue": 226,
    "base": "d7ad5b6c5e55418b5d491e5d9f5895511ad17bd4",
    "head": "84b81cc9371f2270a28fa72b59bd31085a90b96a",
    "production": ["nameparser/config/__init__.py", "nameparser/parser.py"],
    "tests": ["tests/test_constants.py"],
}

corpus.VERSION = 338
corpus.OUT = corpus.ROOT / "docs/runs/v338_real_issue_corpus_20260711"
corpus.FIXTURE_ROOT = Path("/tmp/learning-core-v338-fixtures")
corpus.LOCK_PATH = corpus.OUT / "CORPUS_LOCK.sha256"
corpus.TASKS = tuple(
    replacement if task["id"] == "nameparser_246" else task
    for task in corpus.TASKS
)


if __name__ == "__main__":
    corpus.freeze()
