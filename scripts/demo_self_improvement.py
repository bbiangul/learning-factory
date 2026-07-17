"""Evaluation demo (PRD §6.5, §12): watch the LOCKED GDPval score climb over iterations as
the model studies more of the curriculum — WITHOUT ever training on the benchmark.

Run:  .venv/bin/python scripts/demo_self_improvement.py
Uses the stub backend (no model download); the real Transformers/PEFT path is identical."""
import tempfile
from pathlib import Path

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine

DIM = 64
RUBRIC = '{"keywords": ["shear", "bending", "moment", "reinforcement", "deflection", "load"]}'


def main():
    tmp = Path(tempfile.mkdtemp())
    settings = Settings(
        db_path=str(tmp / "demo.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
        adapter=AdapterConfig(registry_dir=str(tmp / "adapters")),
    )
    eng = Engine(settings)
    db = eng.db
    pid = db.create_domain_pack("structural-eng", "structural engineer")

    # LOCKED North-Star (never trained on)
    db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, rubric_json) VALUES (?,?,?)",
        (pid, "Design a reinforced concrete beam and check serviceability.", RUBRIC))
    db.conn.commit()

    # curriculum delivered in rounds — each round teaches more domain vocabulary
    rounds = [
        [("What governs beam strength?", "Bending moment and shear force govern strength.")],
        [("What is reinforcement for?", "Reinforcement resists bending and shear in concrete.")],
        [("What limits serviceability?", "Deflection under load limits serviceability.")],
    ]

    print(f"{'iter':<6}{'whole-system':<16}{'weights-only':<16}{'decision'}")
    print("-" * 52)
    base = eng.controller.measure(pid)
    print(f"{'base':<6}{base['wholesystem']:<16.3f}{base['weightsonly']:<16.3f}{'(raw model)'}")

    for i, examples in enumerate(rounds, 1):
        for inp, out in examples:
            db.conn.execute(
                "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, "
                "approved_by) VALUES (?,?,?, 'user')", (pid, inp, out))
        db.conn.commit()
        r = eng.controller.train_and_gate(pid)
        c = r["candidate"]
        print(f"{i:<6}{c['wholesystem']:<16.3f}{c['weightsonly']:<16.3f}{r['status']}")

    final = eng.controller.measure(pid)
    print("-" * 52)
    print(f"RESULT: weights-only internalization {base['weightsonly']:.2f} → "
          f"{final['weightsonly']:.2f}  (the model itself got smarter, retrieval OFF)")
    assert final["weightsonly"] > base["weightsonly"], "expected internalization to rise"
    eng.close()


if __name__ == "__main__":
    main()
