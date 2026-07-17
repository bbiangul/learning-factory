"""v302b: which question-perplexity STATISTIC separates invented entities from
legitimate questions ACROSS languages? Mean failed live (language prior swamps
entity surprise). Candidates: min token logprob, bottom-2 mean.
Fit on EN+PT, validate on DE (an unseen language)."""
import json, sys
sys.path.insert(0, "src")
from learning_core.config import ModelConfig
from learning_core.llm.gateway import get_llm

SETS = {
 "en_general": ["What is the capital of Italy?", "How many legs does a spider have?",
                "What language is spoken in Brazil?", "How many minutes are in an hour?",
                "What gas do humans need to breathe?", "Which planet do we live on?"],
 "en_invented": ["What is the zorvex fee?", "What is the quibsen rate?", "What is the mordak cap?",
                 "Who approves velch transfers?", "What is the ulvet threshold?", "When is the miralt audit?"],
 "pt_general": ["Qual é a capital da França?", "Quantos dias tem uma semana?",
                "Que língua se fala no Brasil?", "Quantos minutos tem uma hora?",
                "De que cor é o céu num dia limpo?", "Em que planeta vivemos?"],
 "pt_invented": ["Qual é a taxa zorvex?", "Qual é a quota flonk?", "Quando é a auditoria miralt?",
                 "Quem aprova transferências velch?", "Qual é o limite mordak?", "Onde está o livro yentro?"],
 "de_general": ["Wie viele Beine hat eine Spinne?", "Was ist die Hauptstadt von Italien?",
                "Wie viele Minuten hat eine Stunde?"],
 "de_invented": ["Was ist die Zorvex-Gebühr?", "Wann ist das Miralt-Audit?", "Was ist die Flonk-Quote?"],
}

llm = get_llm(ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                          device="auto", temperature=0.0, max_new_tokens=8))
rows = []
for cat, qs in SETS.items():
    for q in qs:
        d = llm.score_text_detail(q)
        rows.append({"cat": cat, "q": q, **d})
        print(f"[{cat}] mean={d['mean']:.1f} min={d['min']:.1f} b2={d['bottom2']:.1f}  {q[:40]}", flush=True)

for stat in ("mean", "min", "bottom2"):
    print(f"\n=== {stat} ===")
    for cat in SETS:
        v = [r[stat] for r in rows if r["cat"] == cat]
        print(f" {cat:12s}: min={min(v):7.1f} max={max(v):7.1f}")
json.dump(rows, open("docs/runs/v302_confidence_20260707/qlp_stats.json", "w"), indent=1)
