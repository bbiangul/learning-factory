"""v295 (task #41): can the WEIGHTS internalize COMPUTATION? The honest two-lane split.

v294 closed the WEIGHT-INTERNALIZATION gap for RULE-APPLICATION (0.0 -> 1.0
amnesia-proof, on the convergence domains). The OPEN frontier it named: multi-step
COMPUTE (v291 D2 plateaued/regressed; weights-only stayed flat). This run isolates the
question with a clean contrast on ONE invented compute domain (Vantek Freight: a private
rate card + a genuinely multi-step formula), a FROZEN held-out disjoint from training,
both lanes AMNESIA-PROOF (weights-only, retrieval OFF, notes ABSENT):

  LANE 1 — COMPUTE-COMPOSITION into weights (v272b bridge precedent). Potent curriculum:
    each worked example is the model WRITING correct python that recalls the rate card
    FROM MEMORY and computes the answer (emit ANSWER, F40-style). Train a bare adapter.
    Eval BLIND: model writes code from weights (NO rules in context), a sandbox executes
    it, we score the numeric answer. PREDICT: works ("weights internalize HOW to compute
    = write the code").

  LANE 2 — RAW-ARITHMETIC into weights. Potent curriculum: each worked example is the
    question -> the NUMBER directly (worked steps in PROSE, NO code / NO tool). Train a
    bare adapter. Eval BLIND: model must PRODUCE THE NUMBER, no tool, no context. PREDICT:
    fails/plateaus ("weights internalize the computation ITSELF = mental arithmetic",
    which a 4B cannot reliably multi-step in a forward pass).

The deliverable is the SPLIT: Lane 1 score vs Lane 2 score on the SAME frozen held-out.
Leak-proof: held-out weights DISJOINT from training weights (assert); held-out ANSWER
values grep to 0 in the corpus. Both lanes measured against the same clean base.

Run:
  caffeinate -is .venv/bin/python scripts/internalize_compute_domain.py --phase run
  caffeinate -is .venv/bin/python scripts/internalize_compute_domain.py --phase audit
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402
from self_correct_compute import extract_code, answer_of, run_code  # noqa: E402

OUT = ROOT / "docs/runs/v295_compute_internalization_20260706"
MODEL_NAME = "google/gemma-4-E4B-it"


# ════════════════════════════════════════════════ the invented PRIVATE compute domain
# Vantek Freight Co. — a private rate card the base model cannot know (moat), with a
# genuinely MULTI-STEP formula: 2 table lookups + a multiply + an add + a percent.
ZONE_RATE = {1: 3.00, 2: 5.50, 3: 8.00, 4: 11.50}          # dollars per kg by zone
HANDLING = {"standard": 12, "express": 30, "overnight": 55}  # flat handling fee by service
FUEL = 1.18                                                  # +18% fuel surcharge (last)


def total_charge(weight: int, zone: int, service: str) -> float:
    """Ground truth: subtotal = weight*zone_rate + handling; total = subtotal*1.18 (2dp)."""
    subtotal = weight * ZONE_RATE[zone] + HANDLING[service]
    return round(subtotal * FUEL, 2)


# FROZEN held-out: 10 fixed (weight, zone, service) triples covering every zone + service.
# Held-out weights are DISJOINT from the training weight pool (leak-proofing anchor).
HELDOUT_TRIPLES = [
    (34, 3, "express"), (47, 2, "standard"), (23, 4, "overnight"), (41, 1, "express"),
    (29, 3, "standard"), (38, 2, "overnight"), (44, 4, "express"), (26, 1, "standard"),
    (33, 3, "overnight"), (49, 2, "express"),
]
HELDOUT_WEIGHTS = {w for w, _, _ in HELDOUT_TRIPLES}

# training weight pool — DISJOINT from held-out weights (asserted below)
TRAIN_WEIGHTS = [13, 16, 19, 21, 24, 27, 32, 36, 39, 42, 46, 51, 54, 57, 60, 63]
assert not (set(TRAIN_WEIGHTS) & HELDOUT_WEIGHTS), "training weight leaks a held-out weight"

ZONES = [1, 2, 3, 4]
SERVICES = ["standard", "express", "overnight"]


def heldout_tasks() -> list[dict]:
    return [{"id": f"h_{w}_{z}_{s}", "weight": w, "zone": z, "service": s,
             "expected": total_charge(w, z, s)} for (w, z, s) in HELDOUT_TRIPLES]


def train_instances() -> list[dict]:
    """Full cross of training weights x zones x services (mechanical ground truth)."""
    out = []
    for w in TRAIN_WEIGHTS:
        for z in ZONES:
            for s in SERVICES:
                out.append({"weight": w, "zone": z, "service": s,
                            "expected": total_charge(w, z, s)})
    return out


# ════════════════════════════════════════════════ ASK framings (deploy-condition match)
def L1_ask(w, z, s) -> str:
    return (f"Vantek Freight ships a parcel weighing {w} kg to Zone {z} by {s} service. "
            "Write a complete python3 script that computes the TOTAL charge in dollars "
            "using Vantek Freight's rate card, and end with exactly: "
            "print('ANSWER:', total). Return ONLY one fenced python code block.")


def L2_ask(w, z, s) -> str:
    return (f"Vantek Freight ships a parcel weighing {w} kg to Zone {z} by {s} service. "
            "Using Vantek Freight's rate card, compute the TOTAL charge in dollars. Do NOT "
            "write code — work it out step by step and end with a line exactly: "
            "ANSWER: <number> (use a dot decimal separator, no currency symbol).")


# ════════════════════════════════════════════════ worked outputs (potent curricula)
def L1_worked(w, z, s) -> str:
    """LANE 1: recall the rate card FROM MEMORY, compute in code, print ANSWER (v272b bridge)."""
    return ("```python\n"
            "# Vantek Freight rate card (from memory)\n"
            "ZONE_RATE = {1: 3.00, 2: 5.50, 3: 8.00, 4: 11.50}\n"
            "HANDLING = {'standard': 12, 'express': 30, 'overnight': 55}\n"
            "FUEL = 1.18\n"
            f"weight, zone, service = {w}, {z}, '{s}'\n"
            "subtotal = weight * ZONE_RATE[zone] + HANDLING[service]\n"
            "total = round(subtotal * FUEL, 2)\n"
            "print('ANSWER:', total)\n```")


def L2_worked(w, z, s) -> str:
    """LANE 2: state the rule, do the arithmetic IN PROSE (no code), emit the NUMBER."""
    rate = ZONE_RATE[z]
    handling = HANDLING[s]
    wr = round(w * rate, 2)
    sub = round(wr + handling, 2)
    total = total_charge(w, z, s)
    return (f"Vantek rate card: Zone {z} is {rate:.2f} per kg, {s} handling is {handling}, "
            "and the fuel surcharge is 18 percent.\n"
            f"Subtotal = {w} * {rate:.2f} + {handling} = {wr:.2f} + {handling} = {sub:.2f}.\n"
            f"Total = {sub:.2f} * 1.18 = {total:.2f}.\n"
            f"ANSWER: {total:.2f}")


# ════════════════════════════════════════════════ corpus build + verify + leak-proof
def build_corpus(lane: str, work: Path) -> list[dict]:
    ho_ans = {round(t["expected"], 2) for t in heldout_tasks()}
    # drop any training instance whose exact answer collides with a held-out answer
    # (different triples can produce the same total) — keeps held-out answers unseen.
    insts = [i for i in train_instances() if round(i["expected"], 2) not in ho_ans]
    ask = L1_ask if lane == "L1" else L2_ask
    worked = L1_worked if lane == "L1" else L2_worked
    corpus = [{"input": ask(i["weight"], i["zone"], i["service"]),
               "ideal_output": worked(i["weight"], i["zone"], i["service"]),
               "weight": i["weight"], "zone": i["zone"], "service": i["service"],
               "expected": i["expected"]} for i in insts]

    # VERIFY every worked example resolves to mechanical ground truth BEFORE it can train.
    for e in corpus:
        if lane == "L1":
            code = extract_code(e["ideal_output"])
            assert code, f"L1 item has no code block: {e['input']!r}"
            out, err = run_code(code, work)
            got = answer_of(out)
        else:
            assert "```" not in e["ideal_output"], f"L2 item contains code: {e['input']!r}"
            got = answer_of(e["ideal_output"])
        assert got is not None and abs(got - e["expected"]) <= 0.01, \
            f"unverified {lane} item: {e['input']!r} -> got {got} want {e['expected']}"

    # LEAK-PROOF 1: held-out weights disjoint from training instance weights.
    train_weights = {e["weight"] for e in corpus}
    assert not (train_weights & HELDOUT_WEIGHTS), \
        f"held-out weight leaked into training: {train_weights & HELDOUT_WEIGHTS}"
    # LEAK-PROOF 2: no held-out ANSWER value appears anywhere in the corpus text.
    blob = "\n".join(e["input"] + "\n" + e["ideal_output"] for e in corpus)
    ho_ans_leak = sorted({f"{t['expected']:.2f}" for t in heldout_tasks()
                          if f"{t['expected']:.2f}" in blob})
    assert not ho_ans_leak, f"held-out ANSWER value present in corpus: {ho_ans_leak}"
    # LEAK-PROOF 3: no held-out ANSWER equals any training ANSWER (set disjointness).
    train_ans = {round(e["expected"], 2) for e in corpus}
    ho_ans = {round(t["expected"], 2) for t in heldout_tasks()}
    assert not (train_ans & ho_ans), f"held-out answer collides with a training answer: {train_ans & ho_ans}"
    return corpus


def disjointness_report(corpus: list[dict]) -> dict:
    train_weights = sorted({e["weight"] for e in corpus})
    ho = heldout_tasks()
    blob = "\n".join(e["input"] + "\n" + e["ideal_output"] for e in corpus)
    return {
        "n_train": len(corpus),
        "n_heldout": len(ho),
        "train_weights": train_weights,
        "heldout_weights": sorted(HELDOUT_WEIGHTS),
        "weight_overlap": sorted(set(train_weights) & HELDOUT_WEIGHTS),
        "heldout_answers": {t["id"]: t["expected"] for t in ho},
        "heldout_answer_in_corpus": sorted({f"{t['expected']:.2f}" for t in ho
                                            if f"{t['expected']:.2f}" in blob}),
    }


# ════════════════════════════════════════════════ eval (amnesia-proof, weights-only)
def eval_lane(llm, adapter, lane: str, label: str, work: Path) -> dict:
    """WEIGHTS-ONLY: adapter loaded (or None=base), retrieval OFF, NOTES ABSENT.
    LANE 1: generate -> extract code -> SANDBOX EXECUTE -> answer_of(stdout).
    LANE 2: generate -> answer_of(text)  (NO execution — the number is the model's)."""
    llm.set_adapter(adapter)
    active = llm.active_adapter
    ho = heldout_tasks()
    per, scores = {}, []
    for t in ho:
        ask = L1_ask if lane == "L1" else L2_ask
        prompt = "QUESTION: " + ask(t["weight"], t["zone"], t["service"])
        text = llm.generate(prompt, max_new_tokens=400)
        code, executed, stdout = None, False, None
        if lane == "L1":
            code = extract_code(text)
            if code:
                stdout, err = run_code(code, work)
                executed = stdout is not None
            got = answer_of(stdout) if stdout else None
        else:
            got = answer_of(text)
        ok = got is not None and abs(got - t["expected"]) <= 0.01
        scores.append(1.0 if ok else 0.0)
        per[t["id"]] = {"score": 1.0 if ok else 0.0, "parsed": got, "expected": t["expected"],
                        "code": code, "executed": executed, "stdout": (stdout or "").strip()[:80],
                        "weight": t["weight"], "zone": t["zone"], "service": t["service"]}
        _transcript(lane, {"phase": "eval", "label": label, "task": t["id"],
                           "active_adapter": active, "prompt": prompt, "text": text,
                           "code": code, "executed": executed, "stdout": (stdout or "").strip(),
                           "parsed": got, "score": 1.0 if ok else 0.0, "expected": t["expected"]})
    mean = round(sum(scores) / len(scores), 3)
    print(f"{label} [{lane}]: weights-only mean={mean}  active_adapter={active}", flush=True)
    return {"mean": mean, "active_adapter": active, "per_task": per}


def _transcript(lane: str, rec: dict) -> None:
    with (OUT / f"transcripts_{lane}.jsonl").open("a") as fh:
        fh.write(json.dumps(rec) + "\n")


# ════════════════════════════════════════════════ per-lane run
def run_lane(lane: str, llm, work: Path) -> dict:
    (OUT / f"transcripts_{lane}.jsonl").unlink(missing_ok=True)
    corpus = build_corpus(lane, work)
    (OUT / f"corpus_{lane}.jsonl").write_text("\n".join(json.dumps(e) for e in corpus))
    disj = disjointness_report(corpus)
    (OUT / f"disjointness_{lane}.json").write_text(json.dumps(disj, indent=1))
    print(f"[{lane}] corpus: {len(corpus)} verified worked examples; "
          f"weight_overlap={disj['weight_overlap']} answer_leak={disj['heldout_answer_in_corpus']}",
          flush=True)

    results = {"lane": lane, "n_corpus": len(corpus), "disjointness": disj}
    # BASE (adapter None): clean base, amnesia-proof baseline (invented rule unknown)
    results["base"] = eval_lane(llm, None, lane, f"base ({lane}, no adapter, no notes)", work)
    assert results["base"]["active_adapter"] is None, "base not clean!"

    adapter_dir = OUT / f"adapter_{lane}"
    if not (adapter_dir / "adapter_config.json").exists():
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16,
                    target_modules=language_lora_targets(llm) or None, max_length=512
                    ).train([{"input": chat(llm, "QUESTION: " + e["input"]),
                              "ideal_output": e["ideal_output"]} for e in corpus],
                            adapter_dir, llm.cfg.name,
                            reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print(f"[{lane}] trained bare LoRA adapter", flush=True)
    # AFTER (weights-only, amnesia-proof)
    results["adapter"] = eval_lane(llm, str(adapter_dir), lane,
                                   f"adapter ({lane}, weights only, no notes)", work)
    (OUT / f"results_{lane}.json").write_text(json.dumps(results, indent=1))
    b, a = results["base"]["mean"], results["adapter"]["mean"]
    print(f"[{lane}] WEIGHTS-ONLY (amnesia-proof): base {b} -> adapter {a}", flush=True)
    return results


def run_all() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="v295_"))
    llm = TransformersLLM(ModelConfig(name=MODEL_NAME, device="auto", temperature=0.0,
                                      max_new_tokens=400))
    res = {}
    for lane in ("L1", "L2"):
        res[lane] = run_lane(lane, llm, work)
    split = {"lane1_composition": res["L1"]["adapter"]["mean"],
             "lane2_arithmetic": res["L2"]["adapter"]["mean"],
             "lane1_base": res["L1"]["base"]["mean"], "lane2_base": res["L2"]["base"]["mean"]}
    (OUT / "split.json").write_text(json.dumps(split, indent=1))
    print(f"SPLIT: Lane1(composition)={split['lane1_composition']}  "
          f"Lane2(arithmetic)={split['lane2_arithmetic']}", flush=True)


# ════════════════════════════════════════════════ adversarial audit
def run_audit() -> None:
    work = Path(tempfile.mkdtemp(prefix="v295a_"))
    findings = []
    ho = {t["id"]: t for t in heldout_tasks()}
    for lane in ("L1", "L2"):
        rp = OUT / f"results_{lane}.json"
        tp = OUT / f"transcripts_{lane}.jsonl"
        if not rp.exists():
            continue
        res = json.loads(rp.read_text())

        # (1) re-derive scores from raw transcripts (re-execute L1 code from scratch)
        rederiv = {"base": [], "adapter": []}
        disc = []
        retrieval_off_ok = True
        code_varies = {}
        ledger = []
        with tp.open() as fh:
            for line in fh:
                rec = json.loads(line)
                if rec.get("phase") != "eval":
                    continue
                t = ho[rec["task"]]
                is_adapter = rec["label"].startswith("adapter")  # base label says "no adapter"
                code = None
                if lane == "L1":
                    code = rec.get("code") or extract_code(rec["text"])
                    got = answer_of(run_code(code, work)[0]) if code else None
                    if is_adapter:
                        # for the composition lane, record WHICH weight the emitted code
                        # embeds (proof it composed live for THIS instance, not memorized)
                        code_varies[rec["task"]] = {"has_heldout_weight": bool(code and str(t["weight"]) in code),
                                                    "code_weight_line": next((ln.strip() for ln in (code or "").splitlines()
                                                                              if "weight" in ln and "=" in ln), None)}
                else:
                    got = answer_of(rec["text"])
                s = 1.0 if (got is not None and abs(got - t["expected"]) <= 0.01) else 0.0
                rederiv["adapter" if is_adapter else "base"].append(s)
                if abs(s - rec["score"]) > 1e-9:
                    disc.append({"task": rec["task"], "label": rec["label"],
                                 "recorded": rec["score"], "recomputed": s})
                if not rec["prompt"].startswith("QUESTION: ") or "rate card:" in rec["prompt"].lower() \
                        or "3.00" in rec["prompt"] or "8.00" in rec["prompt"]:
                    retrieval_off_ok = False
                # manual spot-ledger from the ADAPTER lane
                if is_adapter:
                    ledger.append({"task": rec["task"], "expected": t["expected"], "parsed": got,
                                   "score": s, "code_has_heldout_weight": (code_varies.get(rec["task"]) or {}).get("has_heldout_weight") if lane == "L1" else None,
                                   "text_head": (rec["text"] or "").strip().replace("\n", " ")[:150]})
        re_means = {k: round(sum(v) / len(v), 3) for k, v in rederiv.items() if v}
        # anti-memorization proof (L1): every CORRECT answer came from executing code that
        # embeds the held-out weight (so it cannot be a memorized answer — those weights
        # never trained). The one MISS embeds a DIFFERENT weight (live-compose slip), which
        # is itself evidence the model composes from the input rather than recalling answers.
        mem_proof_ok = True
        if lane == "L1":
            mem_proof_ok = all(code_varies.get(e["task"], {}).get("has_heldout_weight")
                               for e in ledger if e["score"] == 1.0)

        corpus = [json.loads(l) for l in (OUT / f"corpus_{lane}.jsonl").read_text().splitlines()]
        blob = "\n".join(e["input"] + "\n" + e["ideal_output"] for e in corpus)
        ans_leak = sorted({f"{t['expected']:.2f}" for t in ho.values()
                           if f"{t['expected']:.2f}" in blob})
        weight_overlap = sorted({e["weight"] for e in corpus} & HELDOUT_WEIGHTS)

        findings.append({
            "lane": lane,
            "weights_only_base": res["base"]["mean"],
            "weights_only_adapter": res["adapter"]["mean"],
            "rederived_means": re_means,
            "score_discrepancies": disc,
            "retrieval_off_confirmed": retrieval_off_ok,
            "heldout_answer_leak_in_corpus": ans_leak,
            "heldout_weight_overlap": weight_overlap,
            "clean_base": res["base"]["active_adapter"] is None,
            "lane1_code_embeds_heldout_weight": code_varies if lane == "L1" else "n/a",
            "lane1_anti_memorization_ok": mem_proof_ok if lane == "L1" else "n/a",
            "manual_ledger": ledger,
            "verdict": "CONFIRMED" if (not disc and retrieval_off_ok and not ans_leak
                                       and not weight_overlap and res["base"]["active_adapter"] is None
                                       and (lane != "L1" or mem_proof_ok))
                       else "ISSUE",
        })
    split = json.loads((OUT / "split.json").read_text()) if (OUT / "split.json").exists() else {}
    audit = {"split": split, "findings": findings,
             "worst": next((f["lane"] for f in findings if f["verdict"] != "CONFIRMED"),
                           "none — all CONFIRMED")}
    (OUT / "audit.json").write_text(json.dumps(audit, indent=1))
    print(json.dumps(audit, indent=1), flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["run", "audit", "corpus"], default="run")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.phase == "corpus":
        work = Path(tempfile.mkdtemp(prefix="v295c_"))
        for lane in ("L1", "L2"):
            c = build_corpus(lane, work)
            print(f"[{lane}] corpus OK: {len(c)} verified, leak-proof. "
                  f"disjointness={disjointness_report(c)}")
        return
    if args.phase == "audit":
        run_audit()
        return
    run_all()


if __name__ == "__main__":
    main()
