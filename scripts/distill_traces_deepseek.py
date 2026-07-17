"""Reasoning-trace distillation DATA-PREP — the high-quality weights-lane corpus.

The 4B weights-lane failed because it self-distilled MEDIOCRE exemplars. The fix (item-2 + the
recipe study's "quality dominates" lesson): distill a strong TEACHER's *reasoning traces*. DeepSeek
V4 Pro is the ideal teacher — it exposes its `reasoning` field separately from the answer, the same
methodology behind the DeepSeek-R1-distill models (our related work).

For each TRAIN GDPval task (held-out tasks are NEVER distilled — anti-leak), capture the teacher's
(reasoning, answer). Output plugs straight into the existing weights lane as {input, ideal_output}.
Cloud-only (no GPU). The GPU run later trains the 12B LoRA on this corpus and gates it.

Run: LC_OR_KEY=sk-... PYTHONPATH=src .venv/bin/python scripts/distill_traces_deepseek.py
"""
import json
import os
import time
import urllib.request
import warnings

warnings.filterwarnings("ignore")

OR_KEY = os.environ["LC_OR_KEY"]
TEACHER = os.environ.get("LC_TEACHER", "deepseek/deepseek-v4-pro")
OUT = os.environ.get("LC_OUT", "data/distill_traces_deepseek.json")  # where train_eval reads it
SAMPLES = int(os.environ.get("LC_SAMPLES", "4"))          # reasoning samples per task (diversity)
MAX_TOK = int(os.environ.get("LC_MAX_TOK", "3500"))       # room for a full deliverable after the trace
R_THINK = int(os.environ.get("LC_R_THINK", "1200"))       # BOUND the trace (uncapped = ~7min/call, too slow)
R_CAP = int(os.environ.get("LC_R_CAP", "2800"))           # cap trace in the target → trainable seq length
A_CAP = int(os.environ.get("LC_A_CAP", "5000"))           # cap answer in the target
WORKERS = int(os.environ.get("LC_WORKERS", "8"))          # concurrent teacher calls
# occupation names contain internal commas → list literal; env override is ';'-separated.
_DEFAULT_OCCS = [
    "Lawyers", "Software Developers", "First-Line Supervisors of Police and Detectives",
    "Financial and Investment Analysts", "General and Operations Managers", "Nurse Practitioners",
    "Personal Financial Advisors", "Administrative Services Managers", "Buyers and Purchasing Agents",
    "Compliance Officers", "Editors", "News Analysts, Reporters, and Journalists",
    "Registered Nurses", "Pharmacists", "Child, Family, and School Social Workers"]
OCCS = ([o.strip() for o in os.environ["LC_OCCS"].split(";") if o.strip()]
        if os.environ.get("LC_OCCS") else _DEFAULT_OCCS)
HELDOUT_PER_OCC = 2                                        # reserved for evaluation, never distilled


def teach(prompt, temperature):
    """Return (reasoning_trace, final_answer) from the teacher, captured separately."""
    body = json.dumps({"model": TEACHER, "max_tokens": MAX_TOK, "temperature": temperature,
                       "reasoning": {"max_tokens": R_THINK},   # bound the trace → fast + right-sized
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions", data=body,
                headers={"Authorization": f"Bearer {OR_KEY}", "Content-Type": "application/json"})
            msg = json.loads(urllib.request.urlopen(req, timeout=180).read())["choices"][0]["message"]
            return (msg.get("reasoning") or msg.get("reasoning_content") or "",
                    msg.get("content") or "")
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def _work_item(occ, t, s):
    """One teacher call → one corpus example (or None if the answer came back empty)."""
    reasoning, answer = teach(t["prompt"], temperature=0.3 + 0.2 * s)
    if not answer.strip():
        return None
    # distillation target: teach the student to REASON then ANSWER (item-2's lever).
    # Cap each part so the (reason+answer) target stays a trainable sequence length.
    r_cap, a_cap = reasoning.strip()[:R_CAP], answer.strip()[:A_CAP]
    ideal = (f"<reasoning>\n{r_cap}\n</reasoning>\n\n{a_cap}" if r_cap else a_cap)
    return {"occupation": occ, "task_id": t["task_id"], "sample": s, "input": t["prompt"],
            "reasoning": reasoning.strip(), "answer": answer.strip(), "ideal_output": ideal,
            "reasoning_chars": len(reasoning), "answer_chars": len(answer)}


def main():
    from concurrent.futures import ThreadPoolExecutor, as_completed
    import threading
    from datasets import load_dataset
    ds = load_dataset("openai/gdpval", split="train")

    # build the work list (anti-leak: held-out tasks reserved, never distilled)
    work, heldout = [], []
    for occ in OCCS:
        tasks = sorted([t for t in ds if t["occupation"] == occ and not t["reference_files"]
                        and t.get("rubric_json")], key=lambda t: t["task_id"])
        if len(tasks) <= HELDOUT_PER_OCC:
            print(f"  ! {occ}: only {len(tasks)} tasks — skipping", flush=True)
            continue
        train, held = tasks[:-HELDOUT_PER_OCC], tasks[-HELDOUT_PER_OCC:]
        heldout += [{"occupation": occ, "task_id": t["task_id"], "prompt": t["prompt"],
                     "rubric_json": t.get("rubric_json")} for t in held]
        for t in train:
            for s in range(SAMPLES):
                work.append((occ, t, s))
    print(f"generating {len(work)} examples across {len(OCCS)} occupations, {WORKERS} workers …",
          flush=True)

    corpus, cost_tasks = [], 0
    lock = threading.Lock()
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = {ex.submit(_work_item, occ, t, s): (occ, t, s) for occ, t, s in work}
        for fut in as_completed(futs):
            cost_tasks += 1
            try:
                rec = fut.result()
            except Exception as e:
                print(f"  ! call failed: {str(e)[:60]}", flush=True)
                rec = None
            if rec is None:
                continue
            with lock:
                corpus.append(rec)
                json.dump({"teacher": TEACHER, "occupations": OCCS, "samples_per_task": SAMPLES,
                           "heldout": heldout, "corpus": corpus}, open(OUT, "w"), indent=1)
            print(f"  [{len(corpus):3d}/{len(work)}] {rec['occupation'][:20]:20s} {rec['task_id'][:8]} "
                  f"s{rec['sample']}: reason={rec['reasoning_chars']:5d}c answer={rec['answer_chars']:5d}c",
                  flush=True)

    # quality report
    n = len(corpus)
    with_reasoning = sum(1 for c in corpus if c["reasoning_chars"] > 100)
    avg_r = sum(c["reasoning_chars"] for c in corpus) / n if n else 0
    avg_a = sum(c["answer_chars"] for c in corpus) / n if n else 0
    print(f"\n=== CORPUS QUALITY ===")
    print(f"  examples: {n}  (from {cost_tasks} teacher calls across {len(OCCS)} occupations)")
    print(f"  with real reasoning trace (>100c): {with_reasoning}/{n}")
    print(f"  avg reasoning {avg_r:.0f}c · avg answer {avg_a:.0f}c")
    print(f"  held-out tasks reserved (never distilled): {len(heldout)}")
    print(f"\nwrote {OUT} — plugs into the weights lane as {{input, ideal_output}}; held-out for eval.")


if __name__ == "__main__":
    main()
