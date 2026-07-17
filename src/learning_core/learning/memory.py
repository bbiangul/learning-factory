"""Memory mechanics: trigger/similarity matching (PRD §6.2), conflict resolution and
forgetting GC (PRD §5.3). These turn stored rows into *actually reused* behaviour and keep
the stores from rotting."""
from __future__ import annotations

import math
from typing import Optional


def _cos(a, b) -> float:
    # embedders here return normalized vectors, but normalize defensively
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(x * x for x in b)) or 1.0
    return dot / (na * nb)


# ── trigger / similarity matching (PRD §6.2) ────────────────────────────────
def match_skills(db, embedder, task: str, *, domain_pack_id: Optional[int] = None,
                 top_k: int = 3, threshold: float = 0.3,
                 statuses=("tested", "approved")) -> list[dict]:
    """Find skills whose trigger is similar to the task — what makes a stored skill reused."""
    placeholders = ",".join("?" * len(statuses))
    sql = (f"SELECT id, name, trigger, steps_json FROM skill "
           f"WHERE status IN ({placeholders}) AND trigger IS NOT NULL AND trigger != ''")
    params = list(statuses)
    if domain_pack_id is not None:
        sql += " AND domain_pack_id = ?"
        params.append(domain_pack_id)
    rows = db.conn.execute(sql, params).fetchall()
    if not rows:
        return []
    task_emb = embedder.embed([task], kind="query")[0]
    trig_embs = embedder.embed([r["trigger"] for r in rows], kind="document")
    scored = [{"skill_id": r["id"], "name": r["name"], "score": _cos(task_emb, te)}
              for r, te in zip(rows, trig_embs)]
    scored = [s for s in scored if s["score"] >= threshold]
    return sorted(scored, key=lambda s: s["score"], reverse=True)[:top_k]


def match_lessons(db, embedder, task: str, *, top_k: int = 3, threshold: float = 0.3,
                  statuses=("tested", "approved")) -> list[dict]:
    """Find lessons whose `should_apply_when` matches the task; honour `should_not_apply_when`."""
    placeholders = ",".join("?" * len(statuses))
    rows = db.conn.execute(
        f"SELECT id, correction, should_apply_when, should_not_apply_when FROM lesson "
        f"WHERE status IN ({placeholders}) AND should_apply_when IS NOT NULL",
        list(statuses)).fetchall()
    if not rows:
        return []
    task_emb = embedder.embed([task], kind="query")[0]
    out = []
    for r in rows:
        pos = _cos(task_emb, embedder.embed([r["should_apply_when"]], kind="document")[0])
        if r["should_not_apply_when"]:
            neg = _cos(task_emb, embedder.embed([r["should_not_apply_when"]], kind="document")[0])
            if neg >= pos:           # negative guard wins → skip
                continue
        if pos >= threshold:
            out.append({"lesson_id": r["id"], "correction": r["correction"], "score": pos})
    return sorted(out, key=lambda s: s["score"], reverse=True)[:top_k]


# ── conflict resolution (PRD §5.3) ──────────────────────────────────────────
# precedence: explicit user correction > more recent > higher authority > higher confidence
_AUTHORITY = {"user": 3, "agent": 2, "model": 1, None: 0}


def store_memory(db, *, type: str, content: str, confidence: float = 0.5,
                 source: Optional[str] = None, subject_key: Optional[str] = None,
                 authority: Optional[str] = None) -> dict:
    """Store a memory; if it conflicts with an existing one on `subject_key`, deprecate the
    loser by precedence (never silently delete) and link superseded_by (PRD §5.3)."""
    cur = db.conn.execute(
        "INSERT INTO memory(type, content, confidence, source, status) VALUES (?,?,?,?, 'draft')",
        (type, content, confidence, source))
    new_id = int(cur.lastrowid)
    db.conn.commit()
    if subject_key is None:
        return {"memory_id": new_id, "conflict": None}

    # find prior live memories with the same subject (subject stored in source tag for the stub)
    rivals = db.conn.execute(
        "SELECT id, type, confidence, source FROM memory "
        "WHERE id != ? AND status != 'deprecated' AND source = ?",
        (new_id, f"subject:{subject_key}")).fetchall()
    # tag this memory's subject too
    db.conn.execute("UPDATE memory SET source=? WHERE id=?",
                    (f"subject:{subject_key}", new_id))
    db.conn.commit()
    resolved = None
    for riv in rivals:
        new_wins = _new_beats(type, confidence, authority, riv)
        loser, winner = (riv["id"], new_id) if new_wins else (new_id, riv["id"])
        db.conn.execute("UPDATE memory SET status='deprecated', superseded_by=? WHERE id=?",
                        (winner, loser))
        resolved = {"winner": winner, "loser": loser}
    db.conn.commit()
    return {"memory_id": new_id, "conflict": resolved}


def _new_beats(new_type, new_conf, new_auth, rival) -> bool:
    if (new_type == "correction") != (rival["type"] == "correction"):
        return new_type == "correction"                       # corrections win
    na = _AUTHORITY.get(new_auth, 0)
    # rival authority unknown here → treat as model-level; recency favours the new one on ties
    if na != _AUTHORITY.get("model", 1):
        return na >= _AUTHORITY.get("model", 1)
    if abs(new_conf - rival["confidence"]) > 1e-9:
        return new_conf > rival["confidence"]
    return True                                               # newer wins ties (recency)


# ── forgetting / pruning GC (PRD §5.3) ──────────────────────────────────────
def forget_gc(db, *, min_confidence: float = 0.2, max_use_count: int = 0) -> dict:
    """Deprecate low-confidence, never-used memories. Forgetting matters as much as
    remembering — unbounded stores rot (PRD §5.3)."""
    cur = db.conn.execute(
        "UPDATE memory SET status='deprecated' "
        "WHERE status != 'approved' AND status != 'deprecated' "
        "AND confidence < ? AND use_count <= ?",
        (min_confidence, max_use_count))
    db.conn.commit()
    return {"deprecated": cur.rowcount}
