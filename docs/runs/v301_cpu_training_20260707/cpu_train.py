"""v301: does the LEARNING LOOP (train_and_gate) run on pure CPU?
Full shipping path: staged examples -> LoRA train -> merit gate -> re-measure,
transformers runtime, device=cpu, fp32. Invented micro-facts (leak-proof)."""
import json, resource, sys, time
sys.path.insert(0, "src")
from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
from learning_core.engine import Engine

OUT = "docs/runs/v301_cpu_training_20260707"
FACTS = [("What is the glimbork fee?", "The glimbork fee is 42 euros"),
         ("What is the vartek deadline?", "The vartek deadline is the 9th of each month"),
         ("Who approves snerl refunds?", "Only Marta approves snerl refunds")]
PHRASINGS = ["{q}", "Quick check: {q}", "Remind me — {q}", "From my notes: {q}",
             "One question: {q}", "Tell me again, {q}", "I forgot: {q}", "So, {q}"]

t_all = time.time()
s = Settings(db_path=f"{OUT}/train.db",
             model=ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                               device="cpu", temperature=0.0, max_new_tokens=60),
             embedding=EmbeddingConfig(runtime="stub", dim=64),
             adapter=AdapterConfig(registry_dir=f"{OUT}/adapters"))
t0 = time.time()
e = Engine(s)
print(f"ENGINE+MODEL LOAD (cpu fp32): {time.time()-t0:.0f}s", flush=True)

pid = e.db.create_domain_pack("cpu-train-v301", "test", "")
# locked test tasks so the merit gate measures for real (stub keyword grader)
for q, a in FACTS:
    kw = [w for w in a.lower().split() if len(w) > 3][:4]
    e.db.conn.execute(
        "INSERT INTO gdpval_task(domain_pack_id, prompt, reference_deliverable, "
        "rubric_json, locked) VALUES (?,?,?,?,1)",
        (pid, q, a, json.dumps({"keywords": kw})))
# staged curriculum: 3 facts x 8 phrasings = 24 examples (honest v298 wrapper)
for q, a in FACTS:
    for p in PHRASINGS:
        e.db.conn.execute(
            "INSERT INTO adapter_training_example(domain_pack_id, input, ideal_output, "
            "approved_by) VALUES (?,?,?, 'user')",
            (pid, p.format(q=q), f"{a} — that is what I have learned."))
e.db.conn.commit()

t1 = time.time()
base = e.controller.measure(pid)
print(f"BASELINE measure: {json.dumps(base)} [{time.time()-t1:.0f}s]", flush=True)

t2 = time.time()
gate = e.controller.train_and_gate(pid)
t_train = time.time() - t2
print(f"TRAIN+GATE: status={gate.get('status')} [{t_train/60:.1f} min]", flush=True)
print(json.dumps({k: v for k, v in gate.items() if k in
                  ('status', 'baseline', 'candidate', 'adapter_id')}, default=str), flush=True)

t3 = time.time()
after = e.controller.measure(pid)
print(f"AFTER measure: {json.dumps(after)} [{time.time()-t3:.0f}s]", flush=True)
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024**3)
print(f"PEAK RAM: {rss:.1f} GB | TOTAL WALL: {(time.time()-t_all)/60:.1f} min", flush=True)
