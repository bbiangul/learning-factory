"""Background job runner (PRD §6.6): in-process queue (threaded worker + SQLite
`learning_job`). Inference ALWAYS preempts training — while a live request is in flight,
no new training job is started, so chat is never slowed.

Job execution is split so tests are deterministic: `process_one()` is a pure step the
worker thread loops over; the thread adds only scheduling + the inference gate."""
from __future__ import annotations

import threading
import time
import traceback
from typing import Callable, Optional

# handler: (db, job_row) -> result dict
Handler = Callable[[object, object], dict]


class InferenceGate:
    """Counts in-flight inference. Training yields to it (PRD §6.6)."""

    def __init__(self):
        self._n = 0
        self._lock = threading.Lock()

    @property
    def busy(self) -> bool:
        return self._n > 0

    def __enter__(self):
        with self._lock:
            self._n += 1
        return self

    def __exit__(self, *exc):
        with self._lock:
            self._n -= 1


class JobRunner:
    # job types that must yield to live inference
    YIELDING_TYPES = {"train"}

    def __init__(self, db, gate: Optional[InferenceGate] = None):
        self.db = db
        self.gate = gate or InferenceGate()
        self.handlers: dict[str, Handler] = {}
        self._thread: Optional[threading.Thread] = None
        self._stop = threading.Event()

    def register(self, job_type: str, handler: Handler) -> None:
        self.handlers[job_type] = handler

    def enqueue(self, job_type: str, *, domain_pack_id: Optional[int] = None,
                payload_json: str = "{}") -> int:
        cur = self.db.conn.execute(
            "INSERT INTO learning_job(type, domain_pack_id, payload_json) VALUES (?,?,?)",
            (job_type, domain_pack_id, payload_json))
        self.db.conn.commit()
        return int(cur.lastrowid)

    def _claim_next(self) -> Optional[dict]:
        """Pick the oldest queued job we may run now. Training yields while inference busy."""
        rows = self.db.conn.execute(
            "SELECT * FROM learning_job WHERE status='queued' ORDER BY id").fetchall()
        for r in rows:
            if r["type"] in self.YIELDING_TYPES and self.gate.busy:
                continue  # inference preempts — leave it queued
            self.db.conn.execute(
                "UPDATE learning_job SET status='running', updated_at=datetime('now') WHERE id=?",
                (r["id"],))
            self.db.conn.commit()
            return dict(r)
        return None

    def process_one(self) -> Optional[int]:
        """Run at most one runnable job. Returns its id, or None if none runnable."""
        job = self._claim_next()
        if job is None:
            return None
        handler = self.handlers.get(job["type"])
        try:
            if handler is None:
                raise KeyError(f"no handler for job type {job['type']}")
            result = handler(self.db, job)
            import json
            self.db.conn.execute(
                "UPDATE learning_job SET status='done', progress=1.0, result_json=?, "
                "updated_at=datetime('now') WHERE id=?",
                (json.dumps(result), job["id"]))
        except Exception as e:  # noqa: BLE001 — record failure, keep the worker alive
            self.db.conn.execute(
                "UPDATE learning_job SET status='failed', error=?, updated_at=datetime('now') "
                "WHERE id=?", (f"{e}\n{traceback.format_exc()}", job["id"]))
        self.db.conn.commit()
        return int(job["id"])

    # ── background thread mode ───────────────────────────────────────────────
    def start(self, poll_interval: float = 0.05) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()

        def _loop():
            while not self._stop.is_set():
                if self.process_one() is None:
                    time.sleep(poll_interval)

        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)
