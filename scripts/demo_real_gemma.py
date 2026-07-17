"""Run the REAL self-improvement loop with REAL Gemma 3 (ungated unsloth mirror).

To demonstrate internalization ROBUSTLY, the domain is a *fictional* design code ("Orion-9")
the base model cannot already know — so baseline recall is ~0 and post-LoRA recall is high.
The model studies paraphrased facts (NOT the exact test questions) and must recall them on
differently-worded GDPval questions: real knowledge internalization, measured cleanly.

Run:  PYTHONPATH=src .venv/bin/python scripts/demo_real_gemma.py   (first run downloads ~2GB)
      LC_MODEL=Qwen/Qwen2.5-0.5B-Instruct ... to try another real model."""
import os
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.engine import Engine  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-1b-it")

# (study question, study answer, DIFFERENTLY-worded GDPval test question, fact to recall).
# Study inputs are DISTINCT per fact (so the model learns question→answer, not a mush) and
# differently worded from the test question (so we measure generalization, not leakage).
FACTS = [
    ("Orion-9 stirrup spacing?", "Orion-9 stirrup spacing is 175 millimeters.",
     "What stirrup spacing does the Orion-9 code require?", "175"),
    ("Orion-9 deflection limit?", "Orion-9 limits beam deflection to span over 360.",
     "What deflection limit does the Orion-9 code set?", "360"),
    ("Orion-9 concrete grade for primary beams?", "Orion-9 requires concrete grade C45 for primary beams.",
     "Which concrete grade does Orion-9 require for primary beams?", "C45"),
    ("Orion-9 cover depth?", "Orion-9 mandates a reinforcement cover depth of 40 millimeters.",
     "What cover depth does the Orion-9 code mandate?", "40"),
]


def main():
    tmp = Path(tempfile.mkdtemp())
    settings = Settings(
        db_path=str(tmp / "g.db"),
        model=ModelConfig(runtime="transformers", name=MODEL, device="auto",
                          temperature=0.0, max_new_tokens=24),
        embedding=EmbeddingConfig(runtime="stub", dim=256),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(registry_dir=str(tmp / "adapters"),
                              train_epochs=12, train_lr=1e-3, lora_r=16),
    )
    print(f"loading REAL model: {MODEL} (first run downloads ~2GB) ...", flush=True)
    eng = Engine(settings)
    print(f"loaded on device: {eng.llm.device}\n", flush=True)

    pid = eng.db.create_domain_pack("orion9-code", "structural engineer")
    for _sq, _sa, question, recall in FACTS:
        eng.db.conn.execute(
            "INSERT INTO gdpval_task(domain_pack_id, prompt, rubric_json) VALUES (?,?,?)",
            (pid, question + " Answer briefly.", '{"keywords": ["%s"]}' % recall))
    eng.db.conn.commit()

    demo_q = FACTS[0][2] + " Answer briefly."
    print("BEFORE (base model can't know Orion-9):")
    print("  Q:", demo_q, "\n  A:", eng.controller._weights_only_answer(demo_q).strip()[:120])

    base = eng.controller.measure(pid)
    print(f"\nbaseline   whole-system={base['wholesystem']:.3f}  weights-only={base['weightsonly']:.3f}")

    # study the facts via DISTINCT study questions (not the test questions). No retrieval
    # chunks here → whole-system == weights-only, so this is a PURE internalization measure
    # (the model must recall from its weights, not look it up).
    for study_q, study_a, _tq, _r in FACTS:
        eng.db.conn.execute(
            "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, approved_by) "
            "VALUES (?,?,?, 'user')", (pid, study_q, study_a))
    eng.db.conn.commit()

    print("\ntraining a REAL LoRA adapter (actual backprop on the device) ...", flush=True)
    res = eng.controller.train_and_gate(pid)

    print(f"\ncandidate  whole-system={res['candidate']['wholesystem']:.3f}  "
          f"weights-only={res['candidate']['weightsonly']:.3f}")
    print(f"decision: {res['status']}  (north_star_up={res['north_star_up']}, "
          f"internalization_up={res['internalization_up']})")
    print("\nAFTER (retrieval OFF — pure recall from the weights):")
    print("  Q:", demo_q, "\n  A:", eng.controller._weights_only_answer(demo_q).strip()[:120])
    eng.close()


if __name__ == "__main__":
    main()
