"""SQLite layer (PRD §5, §8): one DB for rows + vectors (sqlite-vec) + literal (FTS5).

No ORM — plain SQL kept inspectable. The migration runner substitutes {{EMBED_DIM}} so the
vec0 table dimension follows config.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Iterable, Optional, Sequence

import sqlite_vec

MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"


def connect(db_path: str | Path, *, load_vec: bool = True) -> sqlite3.Connection:
    """Open a connection with sqlite-vec loaded and sane pragmas."""
    db_path = str(db_path)
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    # check_same_thread=False: local single-user app shares one connection across the API
    # threadpool and the background worker. Safe here — WAL allows concurrent reads, and
    # training yields to inference via the InferenceGate so writes don't race (PRD §6.6).
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    if load_vec:
        conn.enable_load_extension(True)
        sqlite_vec.load(conn)
        conn.enable_load_extension(False)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 5000")  # tolerate worker/API write contention
    return conn


def run_migrations(conn: sqlite3.Connection, *, embed_dim: int) -> list[str]:
    """Apply any not-yet-applied .sql migrations. Returns names applied this call."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS schema_migrations "
        "(name TEXT PRIMARY KEY, applied_at TEXT DEFAULT (datetime('now')))"
    )
    applied = {r[0] for r in conn.execute("SELECT name FROM schema_migrations")}
    newly: list[str] = []
    for sql_file in sorted(MIGRATIONS_DIR.glob("*.sql")):
        if sql_file.name in applied:
            continue
        sql = sql_file.read_text().replace("{{EMBED_DIM}}", str(embed_dim))
        conn.executescript(sql)
        conn.execute("INSERT INTO schema_migrations(name) VALUES (?)", (sql_file.name,))
        newly.append(sql_file.name)
    conn.commit()
    return newly


def _rrf(rankings: Sequence[Sequence[int]], k0: int = 60) -> list[tuple[int, float]]:
    """Reciprocal-rank fusion (PRD §7.4). Each ranking is an ordered list of ids."""
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, item_id in enumerate(ranking):
            scores[item_id] = scores.get(item_id, 0.0) + 1.0 / (k0 + rank + 1)
    return sorted(scores.items(), key=lambda kv: kv[1], reverse=True)


class Database:
    """Thin wrapper over the connection with the operations the engine needs."""

    def __init__(self, db_path: str | Path, *, embed_dim: int = 768):
        self.embed_dim = embed_dim
        self.conn = connect(db_path)
        run_migrations(self.conn, embed_dim=embed_dim)

    def close(self) -> None:
        self.conn.close()

    # ── domain packs ────────────────────────────────────────────────────────
    def create_domain_pack(self, name: str, occupation: str = "", instructions: str = "") -> int:
        cur = self.conn.execute(
            "INSERT INTO domain_pack(name, target_gdpval_occupation, instructions) "
            "VALUES (?,?,?)",
            (name, occupation, instructions),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    # ── learned active-gap playbooks ─────────────────────────────────────────
    def upsert_knowledge_gap_playbook(
        self,
        *,
        domain: str,
        playbook: dict[str, Any],
        source: str = "induced_examples",
        status: str = "active",
    ) -> None:
        payload = json.dumps(playbook, sort_keys=True)
        self.conn.execute(
            "INSERT INTO knowledge_gap_playbook(domain, playbook_json, source, status) "
            "VALUES (?,?,?,?) "
            "ON CONFLICT(domain) DO UPDATE SET "
            "playbook_json=excluded.playbook_json, "
            "source=excluded.source, "
            "status=excluded.status, "
            "updated_at=datetime('now')",
            (domain, payload, source, status),
        )
        self.conn.commit()

    def list_knowledge_gap_playbooks(self, *, status: str = "active") -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT playbook_json FROM knowledge_gap_playbook "
            "WHERE status=? ORDER BY updated_at DESC, created_at DESC, domain ASC",
            (status,),
        ).fetchall()
        return [json.loads(row["playbook_json"]) for row in rows]

    def upsert_knowledge_gap_context(
        self,
        *,
        domain: str,
        context: dict[str, Any],
        source: str = "interview_response",
        status: str = "active",
    ) -> None:
        payload = json.dumps(context, sort_keys=True)
        self.conn.execute(
            "INSERT INTO knowledge_gap_context(domain, context_json, source, status) "
            "VALUES (?,?,?,?) "
            "ON CONFLICT(domain) DO UPDATE SET "
            "context_json=excluded.context_json, "
            "source=excluded.source, "
            "status=excluded.status, "
            "updated_at=datetime('now')",
            (domain, payload, source, status),
        )
        self.conn.commit()

    def list_knowledge_gap_contexts(self, *, status: str = "active") -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT context_json FROM knowledge_gap_context "
            "WHERE status=? ORDER BY updated_at DESC, created_at DESC, domain ASC",
            (status,),
        ).fetchall()
        return [json.loads(row["context_json"]) for row in rows]

    # ── chunks: insert into all three stores atomically ───────────────────────
    def add_chunk(
        self,
        *,
        text: str,
        embedding: Sequence[float],
        domain_pack_id: Optional[int] = None,
        source_file: Optional[str] = None,
        page: Optional[int] = None,
        section_title: Optional[str] = None,
        content_hash: Optional[str] = None,
    ) -> int:
        if len(embedding) != self.embed_dim:
            raise ValueError(f"embedding dim {len(embedding)} != configured {self.embed_dim}")
        cur = self.conn.execute(
            "INSERT INTO document_chunk(domain_pack_id, source_file, page, section_title, "
            "text, content_hash) VALUES (?,?,?,?,?,?)",
            (domain_pack_id, source_file, page, section_title, text, content_hash),
        )
        chunk_id = int(cur.lastrowid)
        self.conn.execute(
            "INSERT INTO vec_chunks(chunk_id, embedding) VALUES (?, ?)",
            (chunk_id, sqlite_vec.serialize_float32(list(embedding))),
        )
        # external-content FTS5: populate explicitly
        self.conn.execute(
            "INSERT INTO fts_chunks(rowid, text, section_title) VALUES (?,?,?)",
            (chunk_id, text, section_title or ""),
        )
        self.conn.commit()
        return chunk_id

    def vector_search(self, embedding: Sequence[float], k: int = 10) -> list[tuple[int, float]]:
        rows = self.conn.execute(
            "SELECT chunk_id, distance FROM vec_chunks "
            "WHERE embedding MATCH ? ORDER BY distance LIMIT ?",
            (sqlite_vec.serialize_float32(list(embedding)), k),
        ).fetchall()
        return [(int(r["chunk_id"]), float(r["distance"])) for r in rows]

    def literal_search(self, query: str, k: int = 10) -> list[tuple[int, float]]:
        rows = self.conn.execute(
            "SELECT rowid, bm25(fts_chunks) AS score FROM fts_chunks "
            "WHERE fts_chunks MATCH ? ORDER BY score LIMIT ?",
            (query, k),
        ).fetchall()
        return [(int(r["rowid"]), float(r["score"])) for r in rows]

    def hybrid_search(self, query: str, embedding: Sequence[float], k: int = 10,
                      domain_pack_id: Optional[int] = None) -> list[dict]:
        """Vector + literal fused by RRF, excluding superseded chunks (PRD §5.3, §7.4).

        domain_pack_id, when given, restricts results to that tenant's chunks — required
        for multi-tenant isolation (v267 finding F13: unscoped retrieval leaked every
        tenant's private rules to every other tenant). Over-fetch to survive the filter."""
        span = k * 8 if domain_pack_id is not None else k * 2
        vec_ids = [cid for cid, _ in self.vector_search(embedding, k=span)]
        # FTS5 MATCH: OR each quoted term so any exact term can match (not a strict phrase).
        terms = [t for t in query.replace('"', " ").split() if t]
        lit_ids: list[int] = []
        if terms:
            fts_query = " OR ".join(f'"{t}"' for t in terms)
            try:
                lit_ids = [cid for cid, _ in self.literal_search(fts_query, k=span)]
            except sqlite3.OperationalError:
                lit_ids = []
        fused = _rrf([vec_ids, lit_ids])
        results: list[dict] = []
        for chunk_id, score in fused:
            if len(results) >= k:
                break
            row = self.conn.execute(
                "SELECT id, text, section_title, source_file, page, superseded, domain_pack_id "
                "FROM document_chunk WHERE id = ?",
                (chunk_id,),
            ).fetchone()
            if row is None or row["superseded"]:
                continue
            if domain_pack_id is not None and row["domain_pack_id"] != domain_pack_id:
                continue
            # usage heat for the internalization trigger (v277): count retrievals so
            # should_internalize() can see which knowledge is HOT enough to earn a
            # training cycle (weights pay off only for repeatedly-used knowledge).
            # H1/F19: this is the one WRITE on the read path. Callers that hold
            # llm.exclusive (chat_as/ask/engine.chat) serialize it against background
            # training; here it is additionally BEST-EFFORT — a failed heat bump must
            # never corrupt the transaction or crash retrieval. Consequence: under
            # concurrency the hit counter may UNDER-count, which only delays a training
            # trigger; it never returns a wrong answer.
            try:
                self.conn.execute(
                    "UPDATE document_chunk SET metadata_json = json_set("
                    "COALESCE(metadata_json,'{}'),"
                    " '$.hits', COALESCE(json_extract(metadata_json,'$.hits'),0)+1) WHERE id=?",
                    (chunk_id,))
            except sqlite3.Error:
                pass
            results.append({
                "chunk_id": chunk_id,
                "rrf_score": score,
                "text": row["text"],
                "section_title": row["section_title"],
                "source_file": row["source_file"],
                "page": row["page"],
            })
        try:  # H1: persisting heat is best-effort — retrieval must succeed regardless
            self.conn.commit()
        except sqlite3.Error:
            pass
        return results
