"""Demo of the self-directed "study these" flow (PRD §10.3): the model is asked something
it's weak at, proposes studying, the user approves, learning runs in the background, and a
re-ask plus the locked GDPval score show it got better.

Run:  PYTHONPATH=src .venv/bin/python scripts/demo_self_directed.py"""
import tempfile
from pathlib import Path

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine

DIM = 64
RUBRIC = '{"keywords": ["shear", "bending", "moment", "reinforcement"]}'
Q = "How do I design a reinforced concrete beam for shear and bending?"


def main():
    tmp = Path(tempfile.mkdtemp())
    eng = Engine(Settings(
        db_path=str(tmp / "sd.db"),
        model=ModelConfig(runtime="stub"),
        embedding=EmbeddingConfig(runtime="stub", dim=DIM),
        adapter=AdapterConfig(registry_dir=str(tmp / "adapters")),
    ))
    pid = eng.db.create_domain_pack("structural-eng", "structural engineer")
    eng.db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, rubric_json) VALUES (?,?,?)",
        (pid, "Design a reinforced concrete beam.", RUBRIC))
    eng.db.conn.commit()

    print("USER:", Q)
    res = eng.ask(Q)
    print("MODEL:", res["answer"])
    sug = res.get("learning_suggestion")
    print("GDPval (whole-system):", round(eng.controller.measure(pid)["wholesystem"], 3))

    if sug and sug["needed"]:
        print("\nMODEL proposes:", sug["message"])
        print("USER: approved. (provides notes)\n")
        out = eng.request_learning(
            pid, sug["topics"], approved=True,
            documents=[{"source_file": "notes.md",
                        "text": "Bending moment and shear govern beam design; "
                                "reinforcement resists tension and shear."}])
        # background jobs: ingest then train
        while eng.runner.process_one() is not None:
            pass
        print("[background] studied notes, trained an adapter, re-measured.\n")

    res2 = eng.ask(Q)
    print("USER (re-ask):", Q)
    print("MODEL:", res2["answer"])
    print("GDPval (whole-system):", round(eng.controller.measure(pid)["wholesystem"], 3))
    print("GDPval (weights-only):", round(eng.controller.measure(pid)["weightsonly"], 3),
          "  <- the model itself internalized it")
    eng.close()


if __name__ == "__main__":
    main()
