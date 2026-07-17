"""F53/F54 live smoke: the flywheel turning with the REAL model.

Seeds three realistic self-specified requests as episodes, runs
Engine.night_shift(rounds=6) with the actual Gemma on MPS, then dumps the
audit trail: per-attempt stats and every experience row in the DB.
Embedder is stub (retrieval context only); the LLM is real — the question
under test is whether real mutations stay self-specified and real repairs
pass real contracts.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.tools import log_episode  # noqa: E402

OUT = ROOT / "docs/runs/f54_live_smoke_20260709"
SEEDS = [
    'Review this NDA clause: "term of five years, one-way obligations". '
    'Return JSON like {"verdict": "...", "issues": ["..."]}.',
    'Summarize the meeting note "Q3 budget approved, hiring freeze until March" '
    'as JSON like {"summary": "...", "action_items": ["..."]}.',
    'Classify this support ticket: "app crashes when I upload a photo". '
    'Return JSON like {"category": "...", "priority": "..."}.',
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    s = Settings(db_path=str(OUT / "smoke.db"),
                 model=ModelConfig(runtime="transformers",
                                   name="google/gemma-4-E4B-it", device="auto",
                                   temperature=0.0, max_new_tokens=512),
                 embedding=EmbeddingConfig(runtime="stub", dim=8),
                 grader=GraderConfig(runtime="stub"),
                 adapter=AdapterConfig(registry_dir=str(OUT / "adapters")))
    eng = Engine(s)
    pack = eng.db.create_domain_pack("smoke")
    for q in SEEDS:
        log_episode(eng.db, task="answer_production", user_request=q)

    stats = eng.night_shift(pack, rounds=6)
    rows = eng.db.conn.execute(
        "SELECT input, ideal_output, approved_by FROM adapter_training_example "
        "WHERE domain_pack_id=?", (pack,)).fetchall()
    trail = {"stats": stats,
             "store_rows": [{"approved_by": r["approved_by"], "input": r["input"],
                             "ideal_output": r["ideal_output"]} for r in rows]}
    (OUT / "trail.json").write_text(json.dumps(trail, indent=1))
    print(json.dumps(stats, indent=1))
    print(f"store rows: {len(rows)}")
    for r in rows:
        print(f"--- [{r['approved_by']}] {r['input'][:100]}")
        print(f"    -> {r['ideal_output'][:120]}")
    eng.close()


if __name__ == "__main__":
    main()
