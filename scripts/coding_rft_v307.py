"""v307: literature-backed weights training for coding (Bruno's challenge to the
v306 conclusion): RFT/STaR-style REJECTION SAMPLING instead of greedy
self-distillation. The v306 corpus was structurally zero-signal (greedy outputs
= what the model already does); RFT mines the pass@k > pass@1 gap — verified
solutions to problems the model FAILS deterministically.

Phase A harvest:
  greedy : one bare pass over all 114 practice tasks -> corpus entries for
           passes; identifies the greedy-FAIL set (the signal frontier)
  sample : temp 0.8, k=6 on greedy-fails only; keep execution-verified,
           dedupe by normalized code, <=2 distinct solutions per task
Then: masked-loss LoRA (v306 trainer path), execution gate on the same
10 probes, frozen v305 held-out eval. Same walls as v306: probes and eval
never trained on; eval never gates.

  .venv/bin/python scripts/coding_rft_v307.py --phase harvest
  .venv/bin/python scripts/coding_rft_v307.py --phase train
  .venv/bin/python scripts/coding_rft_v307.py --phase gate
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from coding_convergence_v306 import eval_pool, pools_306  # noqa: E402
from coding_teachloop_v305 import BARE_PROMPT, extract_code, run_tests  # noqa: E402

OUT = ROOT / "docs/runs/v307_coding_rft_20260707"
STATE = OUT / "state.json"
K = 6
MAX_PER_TASK = 2


def norm_code(text: str) -> str:
    m = re.search(r"```(?:python)?\n(.*?)```", text, re.S)
    body = m.group(1) if m else text
    return re.sub(r"\s+", " ", body).strip()


def make_llm(temp: float):
    from learning_core.config import ModelConfig
    from learning_core.llm.gateway import get_llm
    return get_llm(ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                               device="auto", temperature=temp, max_new_tokens=512))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["harvest", "train", "gate"], required=True)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    held, probes, practice = pools_306()
    state = json.loads(STATE.read_text()) if STATE.exists() else {
        "examples": [], "greedy_fail": [], "stats": {}}

    if args.phase == "harvest":
        llm = make_llm(0.0)
        # -- stage 1: greedy sweep ------------------------------------------
        if not state["stats"].get("greedy_done"):
            for t in practice:
                p = BARE_PROMPT.format(prompt=t["prompt"])
                out = llm.generate(p)
                ok = run_tests(t, extract_code(out, t["prompt"]))
                if ok:
                    state["examples"].append({"input": p, "ideal_output": out.strip(),
                                              "src": "greedy_pass"})
                else:
                    state["greedy_fail"].append(t["task_id"])
                STATE.parent.mkdir(parents=True, exist_ok=True)
                STATE.write_text(json.dumps(state, indent=1))
                print(f"[greedy] {t['task_id']}: {'PASS' if ok else 'FAIL'}", flush=True)
            state["stats"]["greedy_done"] = True
            state["stats"]["greedy_pass_rate"] = round(
                1 - len(state["greedy_fail"]) / len(practice), 3)
            STATE.write_text(json.dumps(state, indent=1))
        # -- stage 2: rejection sampling on the greedy-fail frontier ---------
        llm.cfg.temperature = 0.8              # sampled decoding for the miner
        fails = {t["task_id"]: t for t in practice
                 if t["task_id"] in state["greedy_fail"]}
        done = set(state["stats"].get("sampled_tasks", []))
        for tid, t in fails.items():
            if tid in done:
                continue
            kept, seen = 0, set()
            p = BARE_PROMPT.format(prompt=t["prompt"])
            for i in range(K):
                out = llm.generate(p)
                if run_tests(t, extract_code(out, t["prompt"])):
                    nc = norm_code(out)
                    if nc not in seen:
                        seen.add(nc)
                        state["examples"].append({"input": p, "ideal_output": out.strip(),
                                                  "src": "sampled_pass"})
                        kept += 1
                        if kept >= MAX_PER_TASK:
                            break
            state["stats"].setdefault("sampled_tasks", []).append(tid)
            STATE.write_text(json.dumps(state, indent=1))
            print(f"[sample] {tid}: kept {kept}/{K}", flush=True)
        n_s = sum(1 for e in state["examples"] if e["src"] == "sampled_pass")
        n_g = sum(1 for e in state["examples"] if e["src"] == "greedy_pass")
        print(f"== corpus: {n_g} greedy-pass + {n_s} sampled-pass "
              f"(pass@k mined from {len(fails)} greedy-fails)", flush=True)
        return

    if args.phase == "train":
        from learning_core.config import AdapterConfig, ModelConfig, Settings
        from learning_core.learning.trainer import get_trainer
        llm = make_llm(0.0)
        settings = Settings(model=ModelConfig(runtime="transformers",
                                              name="google/gemma-4-E4B-it", device="auto"),
                            adapter=AdapterConfig(registry_dir=str(OUT / "adapters")))
        trainer = get_trainer(settings)
        t0 = time.time()
        base = llm.clean_base()
        path = trainer.train(state["examples"], OUT / "adapters" / "rft",
                             "google/gemma-4-E4B-it", reuse_base=base,
                             reuse_tok=llm.tokenizer, mask_prompt=True)
        print(f"trained {len(state['examples'])} ex in {(time.time()-t0)/60:.1f} min "
              f"-> {path}", flush=True)
        return

    # gate + frozen eval
    llm = make_llm(0.0)
    adapter = OUT / "adapters" / "rft"
    assert (adapter / "adapter_model.safetensors").exists(), "train first"
    llm.set_adapter(None)
    base_probe = eval_pool(llm, probes, "probe/base")
    llm.set_adapter(str(adapter))
    cand_probe = eval_pool(llm, probes, "probe/rft")
    deployed = cand_probe["passed"] >= base_probe["passed"]
    print(f"GATE: {'DEPLOYED' if deployed else 'ROLLED BACK'} "
          f"(probe {base_probe['passed']} -> {cand_probe['passed']})", flush=True)
    if not deployed:
        llm.set_adapter(None)
    held_res = eval_pool(llm, held, "held/rft")
    result = {"corpus": {k: sum(1 for e in state['examples'] if e['src'] == k)
                         for k in ("greedy_pass", "sampled_pass")},
              "greedy_fail_count": len(state["greedy_fail"]),
              "probe": {"base": base_probe["passed"], "rft": cand_probe["passed"]},
              "gate": "deployed" if deployed else "rolled_back",
              "held_bare": held_res["score"],
              "probe_rows": cand_probe["rows"], "held_rows": held_res["rows"]}
    (OUT / "result.json").write_text(json.dumps(result, indent=1))
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("probe_rows", "held_rows")}, indent=1))


if __name__ == "__main__":
    main()
