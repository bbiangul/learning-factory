"""v307b: seed-variance study for the RFT deploy (Bruno's luck question).

The v307 gate deploy rests on one probe flip (7 -> 8, zero breakage across
all 30 unseen tasks). Greedy eval is deterministic, so the remaining luck
lives in training stochasticity: LoRA init, dropout, shuffle order. Retrain
the IDENTICAL 103-example corpus under different seeds and ask whether the
signature — fixes >= breaks, breaks ~= 0 — reproduces.

  .venv/bin/python scripts/coding_rft_v307_seeds.py --seed 1307 --phase train
  .venv/bin/python scripts/coding_rft_v307_seeds.py --seed 1307 --phase eval
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from coding_convergence_v306 import eval_pool, pools_306  # noqa: E402
from coding_rft_v307 import OUT, STATE, make_llm  # noqa: E402

# v307 baseline rows (greedy, deterministic — measured in the main run)
BASE_PROBE_PASS = {"HumanEval/77", "HumanEval/38", "HumanEval/66", "HumanEval/1",
                   "HumanEval/161", "HumanEval/20", "HumanEval/42"}
BASE_HELD_FAIL = {"HumanEval/129", "HumanEval/132", "HumanEval/160",
                  "HumanEval/162", "HumanEval/163", "HumanEval/54"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--phase", choices=["train", "eval"], required=True)
    args = ap.parse_args()
    state = json.loads(STATE.read_text())
    adapter = OUT / "adapters" / f"rft_seed{args.seed}"
    llm = make_llm(0.0)

    if args.phase == "train":
        # EXACTLY the deployed run's trainer (get_trainer over default Settings:
        # epochs 3, lr 2e-4, r 16, suffix targets) — the first version of this
        # study used PeftTrainer() defaults (lr 1e-3, r 8) and was invalid.
        from learning_core.config import AdapterConfig, ModelConfig, Settings
        from learning_core.learning.trainer import get_trainer
        trainer = get_trainer(Settings(
            model=ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                              device="auto"),
            adapter=AdapterConfig(registry_dir=str(OUT / "adapters"))))
        trainer.seed = args.seed
        t0 = time.time()
        trainer.train(state["examples"], adapter, "google/gemma-4-E4B-it",
                      reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer,
                      mask_prompt=True)
        print(f"seed {args.seed}: trained in {(time.time()-t0)/60:.1f} min", flush=True)
        return

    held, probes, _ = pools_306()
    llm.set_adapter(str(adapter))
    pr = eval_pool(llm, probes, f"probe/seed{args.seed}")
    hr = eval_pool(llm, held, f"held/seed{args.seed}")
    p_rows = {x["task_id"]: x["pass"] for x in pr["rows"]}
    h_rows = {x["task_id"]: x["pass"] for x in hr["rows"]}
    res = {"seed": args.seed,
           "probe_passed": pr["passed"],
           "probe_fixed": sorted(t for t, ok in p_rows.items()
                                 if ok and t not in BASE_PROBE_PASS),
           "probe_broke": sorted(t for t, ok in p_rows.items()
                                 if not ok and t in BASE_PROBE_PASS),
           "held_score": hr["score"],
           "held_fixed": sorted(t for t, ok in h_rows.items()
                                if ok and t in BASE_HELD_FAIL),
           "held_broke": sorted(t for t, ok in h_rows.items()
                                if not ok and t not in BASE_HELD_FAIL)}
    out = OUT / f"seed{args.seed}_result.json"
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1), flush=True)


if __name__ == "__main__":
    main()
