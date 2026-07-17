"""v261-B: multi-domain interference — ONE adapter, BOTH invented domains.

Train a single rank-16 adapter on the combined corpora (400 veck/drosk +
400 plim/sarn), then evaluate BOTH bare-lane ladders. Reference points:
single-domain adapters scored 1.0 (math) and 0.75 (plim/sarn). Question:
does joint training interfere, retain, or transfer?
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from learning_core.config import ModelConfig
from learning_core.learning.trainer import PeftTrainer
from learning_core.llm.gateway import TransformersLLM
from gdpval_factory_proof import chat, language_lora_targets
import internalize_math_weights as d1
import internalize_domain2 as d2
import simulate_owner_session_math as m

OUT = Path("docs/runs/v261b2_multidomain_shuffled_20260703"); OUT.mkdir(parents=True, exist_ok=True)
import random
corpus = d1.build_corpus(400) + d2.build_corpus(400)
random.Random(99).shuffle(corpus)  # v261b finding: unshuffled sequential domains -> order-dependent forgetting
llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                  temperature=0.0, max_new_tokens=400))
adapter = OUT / "adapter"
if not (adapter / "adapter_config.json").exists():
    llm.set_adapter(None)
    PeftTrainer(epochs=3, lr=2e-4, r=16,
                target_modules=language_lora_targets(llm) or None, max_length=512
                ).train([{"input": chat(llm, "QUESTION: " + e["input"]),
                          "ideal_output": e["ideal_output"]} for e in corpus],
                        adapter, llm.cfg.name, reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
res = {}
# math ladder (module-level scorer)
llm.set_adapter(str(adapter))
per = {}
for it in m.ladder_items():
    s = m.score_item(it, llm.generate(f"QUESTION: {it['prompt']}", max_new_tokens=400))
    per.setdefault(it["level"], []).append(s)
res["math_joint"] = {l: round(sum(v)/len(v),3) for l,v in sorted(per.items())}
res["math_joint"]["mean"] = round(sum(sum(v) for v in per.values())/15, 3)
print("math_joint:", json.dumps(res["math_joint"]), flush=True)
res["domain2_joint"] = d2.run_ladder(llm, str(adapter), d2.EVAL_SEED, "domain2_joint")
res["reference"] = {"math_single": 1.0, "domain2_single": 0.75}
(OUT / "results.json").write_text(json.dumps(res, indent=1))
print("done", flush=True)
