"""Judge the ablation matrix (backlog #6): score each condition's deliverable with the rubric judge,
log full transcripts, and report each lever's marginal contribution.

Run: LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_judge_ablation.py \
       /tmp/ablation_lawyers.json"""
import json
import os
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.learning.gdpval import judge_rubric  # noqa: E402

# Cloud judge via OpenRouter (set LC_OR_KEY) avoids the local-MPS stall that hit the 12B in long
# sessions; LC_OR_MODEL defaults to the real Gemma 12B. Falls back to a local model otherwise.
OR_KEY = os.environ.get("LC_OR_KEY", "")
OR_MODEL = os.environ.get("LC_OR_MODEL", "google/gemma-3-12b-it")
JUDGE = OR_MODEL if OR_KEY else os.environ.get("LC_JUDGE", "unsloth/gemma-3-12b-it")


def _openrouter_gen(prompt: str) -> str:
    import json as _json
    import time
    import urllib.request
    body = _json.dumps({"model": OR_MODEL, "temperature": 0,
                        "messages": [{"role": "user", "content": prompt}], "max_tokens": 500}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
                                         headers={"Authorization": f"Bearer {OR_KEY}",
                                                  "Content-Type": "application/json"})
            r = _json.loads(urllib.request.urlopen(req, timeout=120).read())
            return r["choices"][0]["message"]["content"]
        except Exception as e:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))
    return ""


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ablation_lawyers.json"
    d = json.load(open(path))
    conds = d["conditions"]

    if OR_KEY:
        print(f"judge: OpenRouter {OR_MODEL} (cloud)", flush=True)
        gen = _openrouter_gen
    else:
        from learning_core.config import ModelConfig
        from learning_core.llm.gateway import TransformersLLM
        llm = TransformersLLM(ModelConfig(name=JUDGE, device="auto", temperature=0.0, max_new_tokens=500))

        def gen(p):
            return llm.generate(llm.tok.apply_chat_template([{"role": "user", "content": p}],
                                tokenize=False, add_generation_prompt=True), max_new_tokens=500)

    tdir = Path("docs/judge_transcripts"); tdir.mkdir(parents=True, exist_ok=True)
    tlog = tdir / f"ablation_{Path(path).stem}.jsonl"; tlog.write_text("")

    per_cond = {c: [] for c in conds}
    print(f"{'task':<11}" + "".join(f"{c:>11}" for c in conds))
    print("-" * (11 + 11 * len(conds)))
    for r in d["records"]:
        row = {}
        for c in conds:
            res = judge_rubric(r[c], r["rubric"], gen)
            per_cond[c].append(res["score"])
            row[c] = res["score"]
            with tlog.open("a") as fh:
                fh.write(json.dumps({"task_id": r["task_id"], "cond": c, "score": res["score"],
                                     "verdicts": res["verdicts"], "transcript": res["transcript"]}) + "\n")
        print(f"{r['task_id'][:8]:<11}" + "".join(f"{row[c]:>11.3f}" for c in conds), flush=True)
    print("-" * (11 + 11 * len(conds)))

    means = {c: sum(per_cond[c]) / len(per_cond[c]) for c in conds}
    print(f"{'MEAN':<11}" + "".join(f"{means[c]:>11.3f}" for c in conds))
    # marginal contributions
    def delta(a, b):
        return means[b] - means[a]
    lines = ["# Ablation matrix (backlog #6)\n",
             f"{d['occupation']} | {d['model']} | judge {JUDGE} | {len(d['records'])} held-out tasks\n",
             "Rubric scores per condition (text levers; the TOOLS/file lever is measured separately).\n",
             "| condition | mean rubric score |", "|---|---:|"]
    for c in conds:
        lines.append(f"| {c} | {means[c]:.3f} |")
    lines += ["\n**Marginal contributions (text levers):**",
              f"- skill (base→skill): {delta('base','skill'):+.3f}",
              f"- RAG (base→rag): {delta('base','rag'):+.3f}",
              f"- LoRA (base→lora): {delta('base','lora'):+.3f}",
              f"- skill+RAG over skill (skill→skill_rag): {delta('skill','skill_rag'):+.3f}",
              f"- LoRA on top of skill+RAG (skill_rag→full): {delta('skill_rag','full'):+.3f}",
              "\nReading: a lever is real only if it lifts the score; LoRA's two deltas test whether",
              "the adapter adds anything beyond skill+RAG (the seed study found it overfits — expect ≤0)."]
    Path("docs/ablation.md").write_text("\n".join(lines) + "\n")
    print("\nwrote docs/ablation.md + transcripts", flush=True)


if __name__ == "__main__":
    main()
