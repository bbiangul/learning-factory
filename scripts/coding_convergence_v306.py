"""v306: multi-round CODING convergence — does verified practice + gated weights
training close the coding gap over iterations, the way rules converged (v291-4)?

Frozen eval: the v305 HELD-OUT pool (20 tasks), measured BARE (adapter on, no
guidance in the prompt) after every iteration — pure internalization.
Practice: the 124 HumanEval tasks in NEITHER v305 pool; disjoint batch of
~35 per iteration (seed 306). Each iteration:
  practice (bare -> tests -> guided retry on failure, the v305 gated-repair
  pattern) -> HARVEST only execution-verified passing solutions in
  DEPLOY-MATCHED bare format (v270: harvest must match deploy) -> TRAIN LoRA
  (product PeftTrainer, cumulative examples) -> EXECUTION-GATED merit check on
  a disjoint 10-task probe slice (never the frozen eval: gating on eval would
  be selection-on-test) -> deploy or roll back -> MEASURE frozen eval.
Frontier line: deepseek/deepseek-v4-pro measured once on the same 20 tasks,
same harness, temp 0 (key from env OPENROUTER_TEACH_KEY).

  .venv/bin/python scripts/coding_convergence_v306.py --phase frontier
  .venv/bin/python scripts/coding_convergence_v306.py --phase iterate --iter 1
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from coding_teachloop_v305 import (BARE_PROMPT, GUIDE_FILE, extract_code,  # noqa: E402
                                   load_pools, run_tests)

OUT = ROOT / "docs/runs/v306_coding_convergence_20260707"
DATA = Path("/tmp/HumanEval.jsonl")
BATCH = 35
PROBE_N = 10          # execution-gate probes, fixed, disjoint from frozen eval
STATE = OUT / "state.json"


def pools_306():
    teach, held = load_pools()
    used = {t["task_id"] for t in teach} | {t["task_id"] for t in held}
    rest = [json.loads(l) for l in DATA.read_text().splitlines()
            if json.loads(l)["task_id"] not in used]
    rng = random.Random(306)
    rng.shuffle(rest)
    probes = rest[:PROBE_N]
    practice = rest[PROBE_N:]
    return held, probes, practice


def gen_and_test(llm, task, prompt_tmpl, guide=None) -> tuple[bool, str]:
    p = (prompt_tmpl.format(guide=guide, prompt=task["prompt"]) if guide
         else prompt_tmpl.format(prompt=task["prompt"]))
    out = llm.generate(p)
    return run_tests(task, extract_code(out, task["prompt"])), out


def eval_pool(llm, pool, label) -> dict:
    rows = []
    for t in pool:
        ok, out = gen_and_test(llm, t, BARE_PROMPT)
        rows.append({"task_id": t["task_id"], "pass": ok, "completion": out[:3000]})
        print(f"[{label}] {t['task_id']}: {'PASS' if ok else 'FAIL'}", flush=True)
    k = sum(r["pass"] for r in rows)
    print(f"== {label}: {k}/{len(rows)} = {k/len(rows):.3f}", flush=True)
    return {"passed": k, "n": len(rows), "score": round(k / len(rows), 3), "rows": rows}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["frontier", "practice", "train", "gate"], required=True)
    ap.add_argument("--iter", type=int, default=1)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    held, probes, practice = pools_306()

    if args.phase == "frontier":
        import os
        import urllib.request
        key = os.environ["OPENROUTER_TEACH_KEY"]
        rows = []
        for t in held:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions",
                data=json.dumps({"model": "deepseek/deepseek-v4-pro", "temperature": 0,
                                 "messages": [{"role": "user",
                                               "content": BARE_PROMPT.format(prompt=t["prompt"])}]}).encode(),
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=180) as r:
                out = json.loads(r.read())["choices"][0]["message"]["content"]
            ok = run_tests(t, extract_code(out, t["prompt"]))
            rows.append({"task_id": t["task_id"], "pass": ok})
            print(f"[frontier] {t['task_id']}: {'PASS' if ok else 'FAIL'}", flush=True)
        k = sum(r["pass"] for r in rows)
        print(f"== frontier line: {k}/{len(rows)} = {k/len(rows):.3f}")
        (OUT / "frontier.json").write_text(json.dumps(
            {"model": "deepseek/deepseek-v4-pro", "score": round(k / len(rows), 3),
             "rows": rows}, indent=1))
        return

    # -------------------------------------------------------------- practice
    from learning_core.config import AdapterConfig, ModelConfig, Settings
    from learning_core.llm.gateway import get_llm

    it = args.iter
    state = json.loads(STATE.read_text()) if STATE.exists() else {
        "iterations": [], "examples": [], "champion": None}

    if args.phase == "practice":
        llm = get_llm(ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                                  device="auto", temperature=0.0, max_new_tokens=512))
        if state["champion"]:
            llm.set_adapter(state["champion"])
            print(f"champion adapter loaded: {state['champion']}", flush=True)
        guide = GUIDE_FILE.read_text()
        guided_tmpl = ("Your previous attempt at this function FAILED its tests. "
                       "Follow this guidance you have learned:\n{guide}\n\nComplete "
                       "the following function correctly. Output ONLY a single "
                       "```python code block containing the complete function "
                       "(including the signature), nothing else.\n\n{prompt}")
        batch = practice[(it - 1) * BATCH: it * BATCH]
        print(f"--- iteration {it}: practice on {len(batch)} tasks", flush=True)
        # CONTEXT DISTILLATION harvest (v306 redesign after manual corpus review:
        # 78% of the old harvest was the model's own bare output — zero-signal
        # self-distillation that also reinforced docstring-copying). EVERY task
        # is generated WITH the guidance; only execution-verified passes are
        # kept; the stored input is the BARE prompt (deploy condition) — the
        # model learns to do bare what it can currently only do guided.
        gen_tmpl = ("Follow this guidance you have learned:\n{guide}\n\nComplete "
                    "the following function. Output ONLY a single ```python code "
                    "block containing the complete function (including the "
                    "signature), nothing else.\n\n{prompt}")
        harvested = 0
        for t in batch:
            ok, out = gen_and_test(llm, t, gen_tmpl, guide=guide)
            if not ok:      # guided miss -> one repair-style retry with failure signal
                ok, out = gen_and_test(llm, t, guided_tmpl, guide=guide)
            if ok:
                state["examples"].append({
                    "input": BARE_PROMPT.format(prompt=t["prompt"]),
                    "ideal_output": out.strip()})
                harvested += 1
                STATE.parent.mkdir(parents=True, exist_ok=True)
                STATE.write_text(json.dumps(state, indent=1))   # checkpoint EVERY harvest
            print(f"[practice-{it}] {t['task_id']}: {'HARVEST' if ok else 'no'}", flush=True)
        print(f"harvested {harvested}/{len(batch)}; cumulative {len(state['examples'])}",
              flush=True)
        state.setdefault("harvest_log", []).append({"iter": it, "harvested": harvested})
        STATE.write_text(json.dumps(state, indent=1))
        return

    # ------------------------------------------------------------------ train
    # separate PROCESS from practice: training gets clean memory (the combined
    # phase died in a silent MPS OOM kill after generation filled the allocator)
    from learning_core.learning.trainer import get_trainer

    assert state["examples"], "no harvested examples — run practice first"
    settings = Settings(model=ModelConfig(runtime="transformers",
                                          name="google/gemma-4-E4B-it", device="auto"),
                        adapter=AdapterConfig(registry_dir=str(OUT / "adapters")))
    llm = get_llm(ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                              device="auto", temperature=0.0, max_new_tokens=512))
    trainer = get_trainer(settings)
    t0 = time.time()
    prev = state["champion"]
    out_dir = OUT / "adapters" / f"iter{it}"
    if args.phase == "gate" and (out_dir / "adapter_model.safetensors").exists():
        path = out_dir                       # resume: adapter already trained
        print(f"gate phase: reusing trained adapter {path}", flush=True)
    else:
        base = llm.clean_base()
        try:
            path = trainer.train(state["examples"], out_dir, "google/gemma-4-E4B-it",
                                 reuse_base=base, reuse_tok=llm.tokenizer,
                                 mask_prompt=True)
        except Exception:
            import traceback
            traceback.print_exc()
            raise
        print(f"trained {len(state['examples'])} ex in {(time.time()-t0)/60:.1f} min -> {path}",
              flush=True)

    llm.set_adapter(prev)
    base_probe = eval_pool(llm, probes, f"probe/baseline-{it}")
    llm.set_adapter(str(path))
    cand_probe = eval_pool(llm, probes, f"probe/candidate-{it}")
    deployed = cand_probe["passed"] >= base_probe["passed"]
    if deployed:
        state["champion"] = str(path)
        print(f"GATE: DEPLOYED (probe {base_probe['passed']} -> {cand_probe['passed']})",
              flush=True)
    else:
        llm.set_adapter(prev)
        print(f"GATE: ROLLED BACK (probe {base_probe['passed']} -> {cand_probe['passed']})",
              flush=True)

    held_res = eval_pool(llm, held, f"held/iter{it}")
    state["iterations"].append({
        "iter": it, "cumulative_examples": len(state["examples"]),
        "probe_baseline": base_probe["passed"], "probe_candidate": cand_probe["passed"],
        "gate": "deployed" if deployed else "rolled_back",
        "held_bare": held_res["score"]})
    STATE.write_text(json.dumps(state, indent=1))
    print(json.dumps(state["iterations"], indent=1))


if __name__ == "__main__":
    main()
