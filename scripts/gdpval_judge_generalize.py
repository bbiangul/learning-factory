"""Grade a generalization experiment: score each held-out deliverable under (a) base /
(b) adapter+retrieval-OFF [generalization] / (c) whole-system with the 12B rubric judge, plus
the control under (a)/(b). Reports the generalization delta (b-a) and control delta (must be ~0).

Run: LC_JUDGE=unsloth/gemma-3-12b-it PYTHONPATH=src .venv/bin/python scripts/gdpval_judge_generalize.py /tmp/generalize_*.json"""
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.gdpval import judge_rubric  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

JUDGE = os.environ.get("LC_JUDGE", "unsloth/gemma-3-12b-it")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/generalize_nurse_gemma-3-4b-it.json"
    d = json.load(open(path))
    print(f"experiment: {d['occupation']} | model {d['model']} | judge {JUDGE}\n", flush=True)

    llm = TransformersLLM(ModelConfig(name=JUDGE, device="auto", temperature=0.0, max_new_tokens=700))

    def gen(p):
        return llm.generate(llm.tok.apply_chat_template([{"role": "user", "content": p}],
                            tokenize=False, add_generation_prompt=True), max_new_tokens=700)

    # persistent, reviewable judge transcripts (prompt + raw YES/NO reply per condition) so the
    # rubric-judge decisions in this generalization study are auditable (user request)
    from pathlib import Path
    tdir = Path("docs/judge_transcripts"); tdir.mkdir(parents=True, exist_ok=True)
    tlog = tdir / f"generalize_{Path(path).stem}.jsonl"; tlog.write_text("")

    print(f"{'task':<11}{'kind':<9}{'(a)base':>9}{'(b)wts-only':>13}{'(c)whole':>10}{'  gen Δ(b-a)':>12}")
    print("-" * 64)
    gen_deltas, ctrl_deltas = [], []
    for r in d["records"]:
        sc = {}
        for cond in ("a_base", "b_adapter_off", "c_adapter_on"):
            if cond in r:
                res = judge_rubric(r[cond], r["rubric"], gen)
                sc[cond] = res["score"]
                with tlog.open("a") as fh:
                    fh.write(json.dumps({"task_id": r["task_id"], "kind": r["kind"], "cond": cond,
                                         "score": res["score"], "verdicts": res["verdicts"],
                                         "transcript": res["transcript"]}) + "\n")
        a, b = sc.get("a_base"), sc.get("b_adapter_off")
        c = sc.get("c_adapter_on")
        delta = (b - a) if (a is not None and b is not None) else None
        if r["kind"] == "heldout" and delta is not None:
            gen_deltas.append(delta)
        if r["kind"] == "control" and delta is not None:
            ctrl_deltas.append(delta)
        print(f"{r['task_id'][:8]:<11}{r['kind']:<9}{a:>9.2f}{b:>13.2f}"
              f"{(c if c is not None else float('nan')):>10.2f}{(delta if delta is not None else 0):>+12.2f}",
              flush=True)
    print("-" * 64)
    if gen_deltas:
        mg = sum(gen_deltas) / len(gen_deltas)
        print(f"GENERALIZATION (held-out, weights-only b-a): mean {mg:+.3f}  "
              f"-> {'REAL (internalized, transfers)' if mg > 0.02 else 'no transfer (retrieval only)'}")
    if ctrl_deltas:
        mc = sum(ctrl_deltas) / len(ctrl_deltas)
        print(f"CONTROL (unrelated occupation, b-a): mean {mc:+.3f}  "
              f"-> {'no regression' if mc > -0.05 else 'REGRESSION'}")
    # machine-readable result for seed aggregation (backlog #5)
    outp = path.replace(".json", "_judged.json")
    json.dump({"occupation": d["occupation"], "model": d["model"], "src": path,
               "held_out_deltas": gen_deltas, "ctrl_deltas": ctrl_deltas,
               "mean_gen": (sum(gen_deltas) / len(gen_deltas)) if gen_deltas else None,
               "mean_ctrl": (sum(ctrl_deltas) / len(ctrl_deltas)) if ctrl_deltas else None},
              open(outp, "w"), indent=1)
    print(f"\nwrote {outp}")


if __name__ == "__main__":
    main()
