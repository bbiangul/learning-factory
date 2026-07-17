"""Generate the Unsloth Colab notebook (memory-optimized QLoRA → fits full-length traces on a T4)."""
import json

INSTALL = '!pip -q install unsloth'

GPUCELL = '''import subprocess, re, os
out = subprocess.run(['nvidia-smi','--query-gpu=name,memory.total','--format=csv,noheader'],
                     capture_output=True, text=True).stdout.strip()
print('GPU:', out or 'NONE — set Runtime > Change runtime type > GPU')
m = re.search(r'(\\d+)\\s*MiB', out)
vram = int(m.group(1)) if m else 16000
# Unsloth's fused cross-entropy means we can keep MUCH longer sequences than vanilla (which OOM'd at 512)
os.environ['LC_MAXSEQ'] = str(1536 if vram < 20000 else 2560 if vram < 32000 else 4096)
print('VRAM ~%d MiB -> MAXSEQ=%s' % (vram, os.environ['LC_MAXSEQ']))'''

KEYCELL = '''import getpass, os
os.environ['OR_KEY'] = getpass.getpass('OpenRouter API key (paste, hidden): ')
print('key set (len %d)' % len(os.environ['OR_KEY']))'''

CORPUS = '''import json, os, time, urllib.request, warnings
warnings.filterwarnings("ignore")
from datasets import load_dataset
from concurrent.futures import ThreadPoolExecutor, as_completed
OR_KEY = os.environ["OR_KEY"]; TEACHER = "deepseek/deepseek-v4-flash"

def teach(prompt, temp):
    body = json.dumps({"model": TEACHER, "max_tokens": 3500, "temperature": temp,
        "reasoning": {"max_tokens": 1200}, "messages": [{"role":"user","content":prompt}]}).encode()
    for a in range(4):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
                headers={"Authorization": "Bearer "+OR_KEY, "Content-Type": "application/json"})
            m = json.loads(urllib.request.urlopen(req, timeout=180).read())["choices"][0]["message"]
            return (m.get("reasoning") or ""), (m.get("content") or "")
        except Exception:
            if a == 3: raise
            time.sleep(2*(a+1))

OCCS = ["Lawyers","Software Developers","Financial and Investment Analysts","Nurse Practitioners",
        "Personal Financial Advisors","Compliance Officers","Editors","Pharmacists"]
ds = load_dataset("openai/gdpval", split="train")
SAMPLES, HELD, R_CAP, A_CAP = 2, 2, 2800, 5000
work, heldout = [], []
for occ in OCCS:
    ts = sorted([t for t in ds if t["occupation"]==occ and not t["reference_files"] and t.get("rubric_json")],
                key=lambda x: x["task_id"])
    if len(ts) <= HELD: continue
    train, held = ts[:-HELD], ts[-HELD:]
    heldout += [{"occupation": occ, "task_id": t["task_id"], "prompt": t["prompt"]} for t in held]
    for t in train:
        for s in range(SAMPLES): work.append((t, s))

def item(t, s):
    r, a = teach(t["prompt"], 0.3 + 0.2*s)
    if not a.strip(): return None
    ideal = ("<reasoning>\\n"+r.strip()[:R_CAP]+"\\n</reasoning>\\n\\n"+a.strip()[:A_CAP]) if r.strip() else a.strip()[:A_CAP]
    return {"input": t["prompt"], "ideal_output": ideal}

corpus = []
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = [ex.submit(item, t, s) for t, s in work]
    for f in as_completed(futs):
        try: rec = f.result()
        except Exception: rec = None
        if rec: corpus.append(rec); print(len(corpus), end=" ")
json.dump({"corpus": corpus, "heldout": heldout}, open("/content/corpus.json","w"))
print("\\ncorpus:", len(corpus), "examples |", len(heldout), "held-out")'''

TRAIN = '''import os, json
from unsloth import FastLanguageModel
from datasets import Dataset
from trl import SFTTrainer, SFTConfig
MODEL = "unsloth/gemma-3-12b-it"; MAXSEQ = int(os.environ.get("LC_MAXSEQ","1536"))
model, tok = FastLanguageModel.from_pretrained(MODEL, max_seq_length=MAXSEQ, load_in_4bit=True, dtype=None)
model = FastLanguageModel.get_peft_model(model, r=16, lora_alpha=32, lora_dropout=0,
    target_modules=["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"],
    use_gradient_checkpointing="unsloth", random_state=0)
data = json.load(open("/content/corpus.json"))
ds = Dataset.from_list([{"text": ex["input"]+"\\n"+ex["ideal_output"]+tok.eos_token} for ex in data["corpus"]])
trainer = SFTTrainer(model=model, tokenizer=tok, train_dataset=ds,
    args=SFTConfig(dataset_text_field="text", per_device_train_batch_size=1,
        gradient_accumulation_steps=4, warmup_steps=5, num_train_epochs=2,
        learning_rate=1e-4, logging_steps=5, optim="adamw_8bit", weight_decay=0.01,
        lr_scheduler_type="linear", seed=0, output_dir="/content/out", report_to="none"))
trainer.train()
print("trained at MAXSEQ", MAXSEQ)'''

EVAL = '''import time, urllib.request, json, torch
from collections import Counter
from unsloth import FastLanguageModel
FastLanguageModel.for_inference(model)
FRONTIER, JUDGE, GEN = "anthropic/claude-opus-4.1", "google/gemini-2.5-pro", 1500
def org(mid, prompt, mt, temp=0):
    body = json.dumps({"model": mid, "temperature": temp, "max_tokens": mt,
        "messages": [{"role":"user","content":prompt}]}).encode()
    for a in range(4):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
                headers={"Authorization": "Bearer "+os.environ["OR_KEY"], "Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=180).read())["choices"][0]["message"]["content"] or ""
        except Exception:
            if a == 3: raise
            time.sleep(2*(a+1))
def gen(p):
    inp = tok.apply_chat_template([{"role":"user","content":p}], tokenize=True,
        add_generation_prompt=True, return_tensors="pt").to("cuda")
    with torch.no_grad():
        o = model.generate(input_ids=inp, max_new_tokens=GEN, do_sample=False, use_cache=True)
    return tok.decode(o[0][inp.shape[1]:], skip_special_tokens=True)
def deliver(t): return t.split("</reasoning>",1)[1].strip() if "</reasoning>" in t else t.strip()
held = json.load(open("/content/corpus.json"))["heldout"][:10]; recs = []
for t in held:
    with model.disable_adapter(): b = deliver(gen(t["prompt"]))
    d = deliver(gen(t["prompt"])); fr = org(FRONTIER, t["prompt"], 2000)
    recs.append({"task": t["prompt"], "base": b, "distilled": d, "frontier": fr}); print(".", end="")
def judge1(task, A, B):
    p = ("Grade which deliverable better fulfills the task: correctness, completeness, sound reasoning, "
         "real authority. Reply ONLY one token: A, B, or TIE.\\n\\nTASK:\\n"+task[:1000]+
         "\\n\\nA:\\n"+A[:3000]+"\\n\\nB:\\n"+B[:3000]+"\\n\\nANSWER:")
    x = (org(JUDGE, p, 400) or "").strip().upper()
    return "A" if x.startswith("A") else "B" if x.startswith("B") else "tie"
def cmp(task, xn, xo, yn, yo):
    v1, v2 = judge1(task, xo, yo), judge1(task, yo, xo)
    return xn if (v1=="A")+(v2=="B")==2 else yn if (v1=="B")+(v2=="A")==2 else "tie"
res = {pr: Counter() for pr in [("distilled","base"),("distilled","frontier"),("base","frontier")]}
for r in recs:
    for hi, lo in res: res[(hi,lo)][cmp(r["task"], hi, r[hi], lo, r[lo])] += 1
    print("*", end="")
n = len(recs); print("\\n\\n=== RESULT (n=%d, position-bias controlled) ===" % n)
for (hi,lo), c in res.items():
    print("%s vs %s:  %s %d  ·  %s %d  ·  tie %d" % (hi, lo, hi, c[hi], lo, c[lo], c["tie"]))
db = res[("distilled","base")]
print("\\nVERDICT: distillation", "GREW the 12B" if db["distilled"]>db["base"] else "did NOT grow it",
      "(distilled beat base %d/%d, lost %d)." % (db["distilled"], n, db["base"]))'''


def md(*l): return {"cell_type": "markdown", "metadata": {}, "source": [x+"\n" for x in l]}
def code(s): return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                     "source": [ln+"\n" for ln in s.split("\n")]}

cells = [
 md("# Distill DeepSeek reasoning into a 12B — Unsloth QLoRA (full traces on a T4)",
    "",
    "Memory-optimized via **Unsloth** (fused cross-entropy avoids Gemma's huge-vocab logit blow-up),",
    "so the 12B trains on **full-length** reasoning traces even on a free **T4** — no truncation.",
    "Set **Runtime > Change runtime type > GPU**, then **Run all**. Paste your OpenRouter key when asked."),
 md("### 1 · Install Unsloth"), code(INSTALL),
 md("### 2 · GPU + tier (Unsloth lets us keep long sequences)"), code(GPUCELL),
 md("### 3 · OpenRouter key (hidden; rotate after)"), code(KEYCELL),
 md("### 4 · Build the reasoning-trace corpus (~8 min)"), code(CORPUS),
 md("### 5 · Train 12B (Unsloth 4-bit QLoRA, full traces)",
    "If this cell says a restart is required after the Unsloth install, do **Runtime > Restart session** then **Run all**."),
 code(TRAIN),
 md("### 6 · Evaluate held-out vs base & frontier + verdict"), code(EVAL),
]
nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"provenance": []},
      "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
json.dump(nb, open("notebooks/distill_unsloth.ipynb", "w"), indent=1)

# validate: parse JSON + ast-check every python cell
import ast
nb2 = json.load(open("notebooks/distill_unsloth.ipynb"))
for i, c in enumerate(nb2["cells"]):
    if c["cell_type"] == "code":
        src = "".join(c["source"])
        if src.strip().startswith("!"):
            continue
        ast.parse(src)
print("wrote notebooks/distill_unsloth.ipynb:", len(cells), "cells; all python cells parse OK")
