"""v309: legal domain — LoRA vs full-FT vs frontier, mechanically scored.

The coding arc (v305-308) measured the update-mechanism question on
high-entropy generation. This run repeats the LoRA/full-FT/frontier
comparison on KNOWLEDGE-dense material (the v245 firm playbook: 6 mechanical
rules), where the routing thesis predicts weights internalize well.

Pools (all frozen at gen time, disjoint by facts-tuple, seeds 309/30901/30902):
  held   20 clause-verdict tasks — the exam, never gates, never trains
  probes  8 clause-verdict tasks — the merit gate slice
  corpus ~120 training pairs: clause -> verdict JSON (expected computed
         MECHANICALLY from the playbook rules — verified-correct by
         construction) + 10 rule-recitation pairs

Lanes on the identical held-out, all greedy:
  base_bare        floor (no knowledge)
  base_incontext   playbook pasted per prompt (the "notes/agent-memory" lane)
  lora             product trainer r=16 lr 2e-4, bare eval (internalization)
  fullft           v308 recipe (Adafactor 1e-5, frozen embeddings), bare eval
  frontier         DeepSeek v4 Pro + playbook pasted (cost/latency logged)

  .venv/bin/python scripts/legal_threeway_v309.py --phase gen
  ... baseline | train-lora | gate-lora | train-fullft | gate-fullft | frontier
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

import simulate_owner_session_legal as legal  # noqa: E402
from head2head_v282 import expected_from_facts, render_clause, sample_facts  # noqa: E402

BASE = "google/gemma-4-E4B-it"
OUT = ROOT / "docs/runs/v309_legal_threeway_20260709"
STATE = OUT / "state.json"
FULLFT_DIR = OUT / "fullft"
FRONTIER_MODEL = "deepseek/deepseek-v4-pro"

N_HELD, N_PROBE, N_TRAIN = 20, 8, 110
SEED_HELD, SEED_PROBE, SEED_TRAIN = 309, 30901, 30902


def bare_prompt(clause: str) -> str:
    return clause + legal.VERDICT_INSTRUCTION


def incontext_prompt(clause: str) -> str:
    return legal.CONTRACT_PLAYBOOK + "\n\n" + clause + legal.VERDICT_INSTRUCTION


def facts_key(f: dict) -> str:
    return json.dumps(f, sort_keys=True)


def draw_tasks(seed: int, n: int, taken: set) -> list[dict]:
    rng = random.Random(seed)
    tasks = []
    while len(tasks) < n:
        f = sample_facts(rng)
        k = facts_key(f)
        if k in taken:
            continue
        taken.add(k)
        tasks.append({"id": f"v309_{seed}_{len(tasks)}", "facts": f,
                      "prompt": bare_prompt(render_clause(f)),
                      "clause": render_clause(f),
                      "expected": expected_from_facts(f)})
    return tasks


def ideal_verdict(exp: dict) -> str:
    # mechanical rationale — no LLM authoring; corpus stays correct by construction
    if exp["compliant"]:
        rat = "All playbook rules are satisfied."
    else:
        rat = "Violates: " + ", ".join(exp["violations"]) + " per the playbook."
    body = json.dumps({"compliant": exp["compliant"],
                       "violations": exp["violations"], "rationale": rat})
    return f"```json\n{body}\n```"


RULE_QA = [
    ("What is the maximum confidentiality term our playbook allows in an NDA?",
     "Three years. The confidentiality term must not exceed three years (rule term_limit)."),
    ("Must NDA confidentiality obligations be mutual?",
     "Yes. Obligations must be mutual, never one-way (rule mutuality)."),
    ("Which carve-outs does the playbook require in every NDA?",
     "All four: public knowledge, prior possession, independent development, and "
     "disclosure required by court order (rule carve_outs)."),
    ("May an NDA contain a non-compete clause under our playbook?",
     "Never. Non-compete or non-solicitation clauses are routed to a separate "
     "agreement (rule non_compete)."),
    ("Which governing law does the playbook require?",
     "Delaware (rule governing_law)."),
    ("What is the cap on liquidated damages in an NDA?",
     "2x fees paid, if liquidated damages are present at all (rule damages_cap)."),
]


def eval_lane(gen_fn, tasks: list[dict], label: str) -> dict:
    rows, total = [], 0.0
    for t in tasks:
        out = gen_fn(t)
        s = legal.score_verdict(t, out)
        total += s["score"]
        rows.append({"id": t["id"], "score": s["score"], "failed": s["failed"],
                     "completion": out})
        print(f"[{label}] {t['id']}: {s['score']}", flush=True)
    score = round(total / len(tasks), 3)
    print(f"== {label}: {score}", flush=True)
    return {"score": score, "rows": rows}


def make_llm(name: str = BASE):
    from learning_core.config import ModelConfig
    from learning_core.llm.gateway import get_llm
    return get_llm(ModelConfig(runtime="transformers", name=name, device="auto",
                               temperature=0.0, max_new_tokens=512))


def load_state() -> dict:
    return json.loads(STATE.read_text())


def save(update: dict) -> None:
    s = load_state() if STATE.exists() else {}
    s.update(update)
    STATE.write_text(json.dumps(s, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True,
                    choices=["gen", "baseline", "train-lora", "gate-lora",
                             "train-fullft", "gate-fullft", "frontier"])
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    if args.phase == "gen":
        taken: set = set()
        held = draw_tasks(SEED_HELD, N_HELD, taken)
        probes = draw_tasks(SEED_PROBE, N_PROBE, taken)
        train_tasks = draw_tasks(SEED_TRAIN, N_TRAIN, taken)
        corpus = [{"input": t["prompt"], "ideal_output": ideal_verdict(t["expected"])}
                  for t in train_tasks]
        corpus += [{"input": q, "ideal_output": a} for q, a in RULE_QA]
        save({"held": held, "probes": probes, "corpus": corpus,
              "n": {"held": len(held), "probes": len(probes), "corpus": len(corpus)}})
        comp = sum(1 for t in held if t["expected"]["compliant"])
        print(f"pools frozen: held {len(held)} ({comp} compliant), probes "
              f"{len(probes)}, corpus {len(corpus)}", flush=True)
        return

    s = load_state()
    held, probes = s["held"], s["probes"]

    if args.phase == "baseline":
        llm = make_llm()
        bb = eval_lane(lambda t: llm.generate(t["prompt"]), held, "held/base_bare")
        bi = eval_lane(lambda t: llm.generate(incontext_prompt(t["clause"])),
                       held, "held/base_incontext")
        pb = eval_lane(lambda t: llm.generate(t["prompt"]), probes, "probe/base")
        save({"base_bare": bb, "base_incontext": bi, "probe_base": pb})
        return

    if args.phase == "train-lora":
        from learning_core.config import AdapterConfig, ModelConfig, Settings
        from learning_core.learning.trainer import get_trainer
        llm = make_llm()
        trainer = get_trainer(Settings(
            model=ModelConfig(runtime="transformers", name=BASE, device="auto"),
            adapter=AdapterConfig(registry_dir=str(OUT / "adapters"))))
        t0 = time.time()
        trainer.train(s["corpus"], OUT / "adapters" / "lora", BASE,
                      reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer,
                      mask_prompt=True)
        print(f"lora trained in {(time.time()-t0)/60:.1f} min", flush=True)
        return

    if args.phase == "gate-lora":
        llm = make_llm()
        llm.set_adapter(str(OUT / "adapters" / "lora"))
        pl = eval_lane(lambda t: llm.generate(t["prompt"]), probes, "probe/lora")
        deployed = pl["score"] >= s["probe_base"]["score"]
        print(f"GATE lora: {'DEPLOYED' if deployed else 'ROLLED BACK'} "
              f"({s['probe_base']['score']} -> {pl['score']})", flush=True)
        hl = eval_lane(lambda t: llm.generate(t["prompt"]), held, "held/lora")
        save({"probe_lora": pl, "lora": hl,
              "gate_lora": "deployed" if deployed else "rolled_back"})
        return

    if args.phase == "train-fullft":
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        from transformers.optimization import Adafactor
        random.seed(309)
        torch.manual_seed(309)
        device = "mps" if torch.backends.mps.is_available() else "cpu"
        tok = AutoTokenizer.from_pretrained(BASE)
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        model = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.bfloat16).to(device)
        for n_, p in model.named_parameters():        # v308: embeddings are 44% of params
            if "embed_tokens" in n_:
                p.requires_grad_(False)
        model.enable_input_require_grads()
        model.gradient_checkpointing_enable()
        model.config.use_cache = False
        model.train()
        if device == "mps":
            torch.mps.empty_cache()
        opt = Adafactor((p for p in model.parameters() if p.requires_grad), lr=1e-5,
                        scale_parameter=False, relative_step=False, warmup_init=False)
        order = list(s["corpus"])
        step, t0 = 0, time.time()
        for epoch in range(3):
            random.Random(309 + epoch).shuffle(order)
            for ex in order:
                prompt = tok.apply_chat_template(
                    [{"role": "user", "content": ex["input"]}],
                    tokenize=False, add_generation_prompt=True)
                text = f"{prompt}{ex['ideal_output']}{tok.eos_token}"
                enc = tok(text, return_tensors="pt", truncation=True,
                          max_length=1024).to(device)
                labels = enc["input_ids"].clone()
                n_prompt = tok(prompt, return_tensors="pt", truncation=True,
                               max_length=1024)["input_ids"].shape[1]
                labels[0, :min(n_prompt, labels.shape[1])] = -100
                loss = model(input_ids=enc["input_ids"],
                             attention_mask=enc["attention_mask"], labels=labels).loss
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step()
                opt.zero_grad()
                step += 1
                if step % 8 == 0 and device == "mps":
                    torch.mps.empty_cache()
                if step % 50 == 0:
                    print(f"[fullft] step {step} loss {loss.item():.4f}", flush=True)
            print(f"[fullft] epoch {epoch+1}/3 done", flush=True)
        model.config.use_cache = True
        FULLFT_DIR.mkdir(parents=True, exist_ok=True)
        model.save_pretrained(str(FULLFT_DIR), safe_serialization=True)
        tok.save_pretrained(str(FULLFT_DIR))
        print(f"fullft trained {step} steps in {(time.time()-t0)/60:.1f} min", flush=True)
        return

    if args.phase == "gate-fullft":
        llm = make_llm(str(FULLFT_DIR))
        pf = eval_lane(lambda t: llm.generate(t["prompt"]), probes, "probe/fullft")
        deployed = pf["score"] >= s["probe_base"]["score"]
        print(f"GATE fullft: {'DEPLOYED' if deployed else 'ROLLED BACK'} "
              f"({s['probe_base']['score']} -> {pf['score']})", flush=True)
        hf = eval_lane(lambda t: llm.generate(t["prompt"]), held, "held/fullft")
        save({"probe_fullft": pf, "fullft": hf,
              "gate_fullft": "deployed" if deployed else "rolled_back"})
        return

    if args.phase == "frontier":
        import os
        import urllib.request
        key = None
        env = Path.home() / ".hermes" / ".env"
        for line in env.read_text().splitlines():
            if line.startswith("OPENAI_API_KEY="):
                key = line.split("=", 1)[1].strip()
        assert key, "no OpenRouter key"
        cost_total = 0.0

        def call(t):
            nonlocal cost_total
            # reasoning model: 512 max_tokens gets fully consumed by thinking and
            # content comes back EMPTY (first run scored 0.383 on truncated
            # reasoning text — a harness artifact, archived as frontier_v1_flawed)
            body = json.dumps({"model": FRONTIER_MODEL, "temperature": 0,
                               "max_tokens": 4096, "usage": {"include": True},
                               "messages": [{"role": "user",
                                             "content": incontext_prompt(t["clause"])}]})
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", data=body.encode(),
                headers={"Authorization": f"Bearer {key}",
                         "Content-Type": "application/json"})
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(req, timeout=180) as r:
                        d = json.loads(r.read())
                    cost_total += float(d.get("usage", {}).get("cost") or 0)
                    msg = (d.get("choices") or [{}])[0].get("message") or {}
                    out = msg.get("content") or msg.get("reasoning") or ""
                    if out:
                        return out
                    print(f"[frontier] empty content attempt {attempt+1}: "
                          f"{str(d)[:200]}", flush=True)
                except Exception as e:  # noqa: BLE001 — transient API failures
                    print(f"[frontier] error attempt {attempt+1}: {e}", flush=True)
                time.sleep(5)
            return ""

        fr = eval_lane(call, held, "held/frontier")
        fr["cost_usd"] = round(cost_total, 5)
        save({"frontier": fr})
        print(f"frontier cost: ${cost_total:.5f}", flush=True)
        return


if __name__ == "__main__":
    main()
