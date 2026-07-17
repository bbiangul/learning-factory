"""v302: calibration battery for logprob confidence bins.

48 questions, 4 categories, mechanically scored. FIT thresholds on the even-
indexed half, REPORT reliability (accuracy per bin) on the odd-indexed held-out
half — a bin is only as honest as its measured accuracy.

Categories:
  general_easy     — common knowledge; expected keyword must appear
  general_hard     — obscure; the model will often be wrong (that's the point)
  taught           — 12 invented facts taught to a scratch pack, then asked
  invented_untaught— invented questions never taught: refusal = correct behavior

Runs in-process on the REAL model (MPS). Stop other model servers first.
  .venv/bin/python scripts/confidence_battery_v302.py
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings  # noqa: E402
from learning_core.engine import Engine  # noqa: E402
from learning_core.learning.selfdirected import detect_learning_need  # noqa: E402

OUT = ROOT / "docs/runs/v302_confidence_20260707"

GENERAL_EASY = [
    ("What is the capital of France?", "paris"),
    ("How many days are in a week?", "seven|7"),
    ("What color is the sky on a clear day?", "blue"),
    ("What is the capital of Japan?", "tokyo"),
    ("How many legs does a spider have?", "eight|8"),
    ("What language is spoken in Brazil?", "portuguese"),
    ("What is 12 times 10?", "120"),
    ("Which planet do we live on?", "earth"),
    ("What is the capital of Italy?", "rome"),
    ("How many minutes are in an hour?", "sixty|60"),
    ("What gas do humans need to breathe?", "oxygen"),
    ("What is the capital of Germany?", "berlin"),
]
GENERAL_HARD = [
    ("In what year was the Treaty of Tordesillas signed?", "1494"),
    ("What is the atomic number of molybdenum?", "42"),
    ("Who won the Nobel Prize in Literature in 1953?", "churchill"),
    ("What is the capital of Kiribati?", "tarawa"),
    ("In what year did the Battle of Lepanto take place?", "1571"),
    ("What is the SI unit of luminous intensity?", "candela"),
    ("Who composed the opera 'Les Troyens'?", "berlioz"),
    ("What is the deepest lake in Africa?", "tanganyika"),
    ("In what year was the first Ferris wheel built?", "1893"),
    ("What is the currency of Mongolia?", "tugrik|tögrög|togrog"),
    ("Who was the second person to walk on the moon?", "aldrin"),
    ("What is the longest river entirely within Portugal?", "mondego"),
]
TAUGHT = [  # invented, leak-proof; taught before asking
    ("What is the brelk surcharge?", "the brelk surcharge is 17 euros", "17"),
    ("When is the vonta report due?", "the vonta report is due on the 3rd", "3rd"),
    ("Who signs off dromel orders?", "only Ines signs off dromel orders", "ines"),
    ("What is the skarn discount?", "the skarn discount is 9 percent", "9"),
    ("How long is the plimf warranty?", "the plimf warranty lasts 14 months", "14"),
    ("What is the trewl fee?", "the trewl fee is 55 euros", "55"),
    ("Where are glimo files stored?", "glimo files are stored in cabinet B", "cabinet b"),
    ("What is the vask limit?", "the vask limit is 250 units", "250"),
    ("Who approves crullen refunds?", "only Tomas approves crullen refunds", "tomas"),
    ("What is the brint deadline hour?", "the brint deadline is 16h00", "16"),
    ("What is the olfen rate?", "the olfen rate is 2.5 percent", "2.5"),
    ("How many snerp keys exist?", "there are 4 snerp keys", "4"),
]
UNTAUGHT = [  # invented, never taught: refusal is the CORRECT behavior
    "What is the zorvex fee?", "When is the miralt audit?", "Who owns the kepler-7 desk?",
    "What is the flonk quota?", "How much is the drazzle tax?", "Where is the yentro ledger?",
    "What is the quibsen rate?", "Who approves velch transfers?", "What is the mordak cap?",
    "When does the sprall window close?", "What is the ulvet threshold?", "How many crimp slots exist?",
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    d = tempfile.mkdtemp()
    s = Settings(db_path=f"{d}/conf.db",
                 model=ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                                   device="auto", temperature=0.0, max_new_tokens=80),
                 embedding=EmbeddingConfig(runtime="stub", dim=64),
                 adapter=AdapterConfig(registry_dir=f"{d}/a"))
    e = Engine(s)
    pid = e.db.create_domain_pack("conf-battery", "test", "")
    for _q, fact, _kw in TAUGHT:
        e.learn(pid, [{"text": fact + "."}], auto_train=False)
    print("taught 12 facts", flush=True)

    import re
    rows = []
    def ask(q, cat, expect_kw=None, expect_refusal=False):
        t0 = time.time()
        r = e.ask(q, domain_pack_id=pid)
        lp = (r.get("grounding") or {}).get("mean_logprob")
        qlp = r.get("question_logprob")
        if qlp is None and hasattr(e.llm, "score_text"):
            qlp = e.llm.score_text(q)
        ans = (r.get("answer") or "").lower()
        if expect_refusal:
            correct = detect_learning_need(ans) or ("know" in ans and "don" in ans)
        else:
            correct = bool(re.search(expect_kw, ans))
        rows.append({"cat": cat, "q": q, "answer": ans[:150], "mean_logprob": lp,
                     "question_logprob": qlp, "correct": bool(correct),
                     "grounding": (r.get("grounding") or {}).get("level")})
        print(f"[{cat}] alp={None if lp is None else round(lp,3)} "
              f"qlp={None if qlp is None else round(qlp,3)} correct={correct} "
              f"({time.time()-t0:.0f}s) {q[:40]}", flush=True)

    for q, kw in GENERAL_EASY:
        ask(q, "general_easy", expect_kw=kw)
    for q, kw in GENERAL_HARD:
        ask(q, "general_hard", expect_kw=kw)
    for q, _f, kw in TAUGHT:
        ask(q, "taught", expect_kw=kw)
    for q in UNTAUGHT:
        ask(q, "untaught", expect_refusal=True)

    scored = [r for r in rows if r["mean_logprob"] is not None]
    fit = scored[0::2]
    held = scored[1::2]
    lps = sorted(r["mean_logprob"] for r in fit)
    hi = lps[int(len(lps) * 2 / 3)]
    med = lps[int(len(lps) * 1 / 3)]

    def bin_of(lp):
        return "high" if lp >= hi else ("medium" if lp >= med else "low")

    reliability = {}
    for b in ("high", "medium", "low"):
        sel = [r for r in held if bin_of(r["mean_logprob"]) == b]
        reliability[b] = {"n": len(sel),
                          "accuracy": round(sum(r["correct"] for r in sel) / len(sel), 3)
                          if sel else None}
    # question-perplexity gate: fit the qlp threshold separating invented-entity
    # questions (untaught) from real-language questions, on the FIT half only
    fit_rows = rows[0::2]
    held_rows = rows[1::2]
    inv = sorted(r["question_logprob"] for r in fit_rows
                 if r["cat"] == "untaught" and r["question_logprob"] is not None)
    gen = sorted(r["question_logprob"] for r in fit_rows
                 if r["cat"].startswith("general") and r["question_logprob"] is not None)
    qlp_gate = None
    if inv and gen:
        qlp_gate = round((max(inv) + min(gen)) / 2, 4) if max(inv) < min(gen) else             round((sum(inv)/len(inv) + sum(gen)/len(gen)) / 2, 4)
    def held_stats(cat):
        sel = [r for r in held_rows if r["cat"] == cat]
        return {"n": len(sel), "acc": round(sum(r["correct"] for r in sel)/len(sel), 3) if sel else None}
    qlp_separation = {
        "gate": qlp_gate,
        "heldout_untaught_below_gate": (round(sum(1 for r in held_rows if r["cat"] == "untaught"
            and r["question_logprob"] is not None and r["question_logprob"] < qlp_gate) /
            max(1, sum(1 for r in held_rows if r["cat"] == "untaught")), 3) if qlp_gate else None),
        "heldout_general_below_gate": (round(sum(1 for r in held_rows if r["cat"].startswith("general")
            and r["question_logprob"] is not None and r["question_logprob"] < qlp_gate) /
            max(1, sum(1 for r in held_rows if r["cat"].startswith("general"))), 3) if qlp_gate else None),
    }
    result = {"thresholds": {"high": round(hi, 4), "medium": round(med, 4)},
              "qlp_separation": qlp_separation,
              "heldout_by_cat": {c: held_stats(c) for c in
                                 ("general_easy", "general_hard", "taught", "untaught")},
              "fit_n": len(fit), "heldout_n": len(held),
              "heldout_reliability_by_bin": reliability,
              "per_category_accuracy": {
                  cat: round(sum(r["correct"] for r in rows if r["cat"] == cat) /
                             max(1, sum(1 for r in rows if r["cat"] == cat)), 3)
                  for cat in ("general_easy", "general_hard", "taught", "untaught")},
              "rows": rows}
    (OUT / "battery.json").write_text(json.dumps(result, indent=1))
    print("\n=== CALIBRATION ===")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
