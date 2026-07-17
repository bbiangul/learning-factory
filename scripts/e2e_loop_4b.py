"""End-to-end self-improvement loop on REAL 4B hardware (integration units I1/I2/I4).

Proves the whole loop runs on this Mac with a real model + real LoRA training:
  add knowledge -> ROUTE each item to its lane -> PREPARE -> APPLY (RAG ingest / skill / weights
  examples) -> TRAIN a real 4B LoRA -> GATE (deploy iff it improves & doesn't regress) ->
  RE-MEASURE -> persist the climb. Then the experiential path: a FAILED episode -> mined lesson ->
  routed back through the same loop.

Uses real 4B (gemma-3-4b-it, fits this Mac) + real PeftTrainer; stub embedder (FTS5 keyword
retrieval still works) + stub keyword grader for a fast, deterministic domain score.

Run: LC_MODEL=unsloth/gemma-3-4b-it PYTHONPATH=src .venv/bin/python scripts/e2e_loop_4b.py
"""
import json
import os
import tempfile
import warnings

warnings.filterwarnings("ignore")

from learning_core.config import (AdapterConfig, EmbeddingConfig, GraderConfig,  # noqa: E402
                                  ModelConfig, Settings)
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.prepare import WeightsRecipe  # noqa: E402
from learning_core.learning.tools import log_episode  # noqa: E402

MODEL = os.environ.get("LC_MODEL", "unsloth/gemma-3-4b-it")
KWS = '["shear", "bending", "moment", "reinforcement"]'

# weights-lane content = the domain's WAY-OF-WORKING (an exemplar memo: structure/register/format)
MEMO = ("MEMORANDUM\nRe: reinforced concrete beam design conventions. This memorandum documents the "
        "structure, format, and professional register our firm uses to present a beam design "
        "deliverable. Lead with how shear and bending moment govern member capacity, then show how "
        "reinforcement resists tension at the critical section. The register is precise and "
        "quantitative; the format states assumptions, then the governing shear and bending checks, "
        "then the reinforcement schedule, then the moment-capacity conclusion. This is how an expert "
        "engineer drafts and presents the deliverable — conventions of tone, structure and ordering.")
FACT = ("A bending moment is defined as the internal reaction that causes a structural member to bend, "
        "measured in kN·m; shear force is the internal transverse force at a section.")


def banner(t):
    print(f"\n{'='*70}\n{t}\n{'='*70}", flush=True)


def main():
    tmp = tempfile.mkdtemp(prefix="e2e_loop_")
    settings = Settings(
        db_path=f"{tmp}/loop.db",
        model=ModelConfig(runtime="transformers", name=MODEL, device="auto", max_new_tokens=200),
        embedding=EmbeddingConfig(runtime="stub", dim=64),
        grader=GraderConfig(runtime="stub"),
        adapter=AdapterConfig(registry_dir=f"{tmp}/adapters"),
    )
    banner(f"Booting real engine — model={MODEL}")
    eng = Engine(settings)
    print(f"loaded on {eng.llm.device}", flush=True)

    pack = eng.db.create_domain_pack("structural-eng", occupation="structural engineer")
    # LOCKED North-Star task (never used as training input) + one inner eval case
    eng.db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, rubric_json) "
        "VALUES (?,?,?,?)",
        (pack, "Design a reinforced concrete beam for the given span.", "",
         '{"keywords": %s}' % KWS))
    eng.db.conn.commit()

    banner("STEP 1 — baseline (before learning)")
    base = eng.controller.measure(pack)
    print(f"  whole-system={base['wholesystem']:.3f}  weights-only={base['weightsonly']:.3f}", flush=True)

    banner("STEP 2 — learn(): add mixed knowledge → route → prepare → apply → train → GATE")
    res = eng.learn(pack, [{"text": FACT}, {"text": MEMO}],
                    recipe=WeightsRecipe(target_examples=6, augment=True, paraphrases_per_item=3))
    print("ROUTING (content → lane):", flush=True)
    for d in res["routed"]:
        print(f"  [{d['lane']:11s}] {d['text']}…", flush=True)
    print(f"APPLIED: {json.dumps(res['applied'])}", flush=True)
    g = res["gate"]
    if g:
        print(f"GATE: {g['status'].upper()}  "
              f"(north_star_up={g.get('north_star_up')}, internalization_up={g.get('internalization_up')}, "
              f"no_regression={g.get('no_regression')})", flush=True)
    print(f"SCORE  before: ws={res['score_before']['wholesystem']:.3f} wo={res['score_before']['weightsonly']:.3f}"
          f"   after: ws={res['score_after']['wholesystem']:.3f} wo={res['score_after']['weightsonly']:.3f}",
          flush=True)
    climb = res["score_after"]["wholesystem"] - res["score_before"]["wholesystem"]
    print(f"  → whole-system climb: {climb:+.3f}", flush=True)

    banner("STEP 3 — experiential: a FAILED episode → mined lesson → routed back through learn()")
    log_episode(eng.db, task="ask", user_request="How is shear capacity verified in a beam?",
                result="I don't know.", success_score=0.0)
    exp = eng.learn_from_episodes(pack, since_id=0, auto_train=False)
    print(f"  lessons mined: {exp['lessons']}", flush=True)
    if exp.get("learned"):
        for d in exp["learned"]["routed"]:
            print(f"  lesson routed → [{d['lane']}] {d['text']}…", flush=True)

    banner("STEP 4 — the persisted climb (what a UI would graph)")
    hist = json.loads(eng.db.conn.execute(
        "SELECT score_history_json FROM domain_pack WHERE id=?", (pack,)).fetchone()["score_history_json"])
    for i, h in enumerate(hist):
        print(f"  cycle {i}: {h['decision']:11s} ws={h['wholesystem']:.3f} wo={h['weightsonly']:.3f} "
              f"({h['adapter']})", flush=True)
    print("\nDONE — full route→prepare→train→gate→deploy→re-measure loop ran on real 4B.", flush=True)
    eng.close()


if __name__ == "__main__":
    main()
