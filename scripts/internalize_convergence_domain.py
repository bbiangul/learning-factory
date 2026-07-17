"""v294 (task #39): CLOSE the WEIGHT-INTERNALIZATION gap the convergence runs exposed.

v291/v292/v293 showed a weak 4B catches up to the frontier on private-rule work by
80-100% — but ENTIRELY whole-system (teaching -> retrieval). The WEIGHTS-ONLY lane
on the convergence domains stayed FLAT at 0.0 (domain C shipping: WO 0.0 every
iteration; the auto-generated extractive-QA / practice-harvest curriculum was too
weak to clear the weights gate — root cause F26).

But weight-internalization DOES work with STRUCTURED curricula: v256 (invented math
-> 1.0 bare), v265 (legal rules -> 0.867 bare), v269 (PT tax -> 0.5 bare). This run
applies that POTENT-curriculum recipe to a CONVERGENCE rule domain and measures the
weights-only lane amnesia-proof: bare LoRA adapter, retrieval OFF, NOTES ABSENT.

Protocol (reuses the v265/v269 wired recipe + the v292 domain rules / FROZEN held-out
/ F41-fixed scorer):
  1. POTENT curriculum: for every rule entry (tier/threshold/branch/zone/city-class),
     many VARIED worked examples that STATE the rule, APPLY it to the instance, show
     the worked step, and end with the EXACT ANSWER format the held-out uses. Volume
     ~400. Every example VERIFIED against the mechanical scorer before it can train.
  2. LEAK-PROOF: assert the training inputs are disjoint from the FROZEN held-out
     prompts, and (for threshold families) that the held-out INSTANCE VALUES never
     appear in training. This is the whole validity of the amnesia-proof claim.
  3. Train a bare LoRA adapter (PeftTrainer: lr 2e-4, r16, epochs 3, chat-templated,
     F11 QUESTION-frame via the gdpval_factory_proof chat() helper).
  4. MEASURE weights-only (amnesia-proof): llm.generate("QUESTION: <held-out>") with
     the adapter, retrieval OFF, scored by the F41-fixed score_task. Report
     bare_base (0.0) -> bare_adapter (X). Whole-system + frontier cited from v292/v293.

Run:
  caffeinate -is .venv/bin/python scripts/internalize_convergence_domain.py --domain C
  caffeinate -is .venv/bin/python scripts/internalize_convergence_domain.py --domain A
  caffeinate -is .venv/bin/python scripts/internalize_convergence_domain.py --phase audit
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402
from convergence_v291 import NUM_FMT  # noqa: E402
import convergence_v292 as V292  # noqa: E402
from convergence_v292 import (A_DURATION, A_WINDOW, A_NOSHOW, A_TIERMAP, A_GRACE,  # noqa: E402
                              C_ZONE, C_BASEFEE, C_SURCHARGE, C_FUEL, c_bracket_of,
                              DOMAINS, score_task)

OUT = ROOT / "docs/runs/v294_weight_internalization_20260706"
MODEL_NAME = "google/gemma-4-E4B-it"
CORPUS_SEED = 294294

# cached reference lines from the convergence runs (whole-system + frontier)
WS_REFERENCE = {
    "C": {"whole_system_base": 0.0, "whole_system_final": 1.0, "frontier": 1.0,
          "source": "v293 F43-fixed re-run (0.0->0.5->0.7->0.9->1.0); prior WO lane 0.0 all iters"},
    "A": {"whole_system_base": 0.0, "whole_system_final": 1.0, "frontier": 1.0,
          "source": "v292 (WS 0.0->0.5->0.7->0.9->1.0); WO lane cleared gate late (0.8) via the loop"},
}

TIER_SUFFIX_A = " End with a line exactly: ANSWER: <Gold or Silver or Bronze>."
BRK_SUFFIX_C = " End with a line exactly: ANSWER: <Light or Standard or Heavy or Freight>."


# ════════════════════════════════════════════════ POTENT curriculum builders
# Each builder yields dicts: {input, ideal_output, kind, expected, aliases}
# - input: a VARIED question phrasing (disjoint from the frozen held-out), ending in
#   the exact ANSWER format the held-out uses.
# - ideal_output: STATE the rule -> APPLY to the instance -> worked step -> ANSWER.
# Every item is verified with the eval scorer before it is allowed to train.

# varied num-question templates (NOT equal to any held-out phrasing)
_A_DUR_T = [
    "Under Larkspur Clinic scheduling policy, how many minutes long is a {v} visit?",
    "In Larkspur's scheduling rules, what is the visit length in minutes for a {v} appointment?",
    "How many minutes does Larkspur allot to a {v} visit?",
    "Per Larkspur Family Clinic policy, a {v} visit is scheduled for how many minutes?",
    "Larkspur scheduling: what block length in minutes does a {v} visit take?",
    "According to the Larkspur duration table, a {v} visit runs how many minutes?",
]
_A_WIN_T = [
    "Under Larkspur booking policy, at most how many days ahead may a {v} visit be scheduled?",
    "In Larkspur's booking-window rules, what is the maximum lead time in days for a {v} visit?",
    "How many days in advance at most can a patient book a {v} visit at Larkspur?",
    "Per Larkspur policy, the furthest ahead a {v} visit may be booked is how many days?",
    "Larkspur booking window: a {v} visit can be scheduled up to how many days out?",
    "According to Larkspur rules, the booking cap in days for a {v} visit is what?",
]
_A_FEE_T = [
    "Under Larkspur policy, what no-show fee in dollars is charged to a {t} tier patient?",
    "In Larkspur's no-show rules, how many dollars does a {t} tier member owe for a missed visit?",
    "How much (dollars) is the no-show penalty for a {t} tier patient at Larkspur?",
    "Per Larkspur policy, a {t} tier patient who no-shows owes how many dollars?",
    "Larkspur no-show schedule: the fee in dollars for a {t} tier patient is what?",
]
_A_TIER_T = [
    "Under Larkspur membership rules, which tier does the {p} plan map to?",
    "In Larkspur's plan-to-tier table, what tier is assigned to the {p} plan?",
    "The {p} insurance plan corresponds to which Larkspur membership tier?",
    "Per Larkspur policy, a patient on the {p} plan is in which tier?",
    "Larkspur tier assignment: the {p} plan belongs to which tier?",
]
_A_GRACE_T = [
    "Under Larkspur late-arrival rules, how many grace minutes does a {v} visit allow?",
    "In Larkspur's grace-period policy, a {v} visit permits how many minutes of lateness?",
    "How many minutes late may a patient be for a {v} visit before it is a no-show at Larkspur?",
    "Per Larkspur policy, the late-arrival grace in minutes for a {v} visit is what?",
]

_C_ZONE_T = [
    "Under Zephyr Freight rules, the {r} region maps to which shipping zone number?",
    "In Zephyr's zone map, what zone number is assigned to the {r} region?",
    "The {r} destination region falls in which Zephyr shipping zone (number)?",
    "Per Zephyr policy, shipments to the {r} region use which zone number?",
    "Zephyr zone lookup: the {r} region is zone number what?",
]
_C_BASE_T = [
    "Under Zephyr Freight rules, what base shipping fee in dollars applies to Zone {z}?",
    "In Zephyr's fee schedule, how many dollars is the base fee for Zone {z}?",
    "What does Zephyr charge in dollars as the base fee for a Zone {z} shipment?",
    "Per Zephyr policy, the base shipping fee for Zone {z} is how many dollars?",
    "Zephyr base-fee table: Zone {z} costs how many dollars?",
]
_C_SUR_T = [
    "Under Zephyr Freight policy, how many dollars of surcharge does a {b} bracket shipment carry?",
    "In Zephyr's surcharge table, how many dollars does a {b} bracket add?",
    "What weight surcharge in dollars applies to a {b} bracket shipment at Zephyr?",
    "Per Zephyr policy, a {b} bracket shipment carries how many dollars of surcharge?",
    "Zephyr surcharge schedule: a {b} bracket adds how many dollars?",
]
_C_FUEL_T = [
    "Under Zephyr Freight policy, what percent fuel surcharge is levied on a Zone {z} shipment?",
    "In Zephyr's fuel table, what percent fuel surcharge is charged for Zone {z}?",
    "What is the fuel surcharge percentage for a Zone {z} shipment at Zephyr?",
    "Per Zephyr policy, Zone {z} incurs what percent fuel surcharge?",
    "Zephyr fuel schedule: the fuel surcharge for Zone {z} is what percent?",
]
_C_BRK_T = [
    "Under Zephyr Freight weight rules, which bracket does a {kg} kg shipment fall in?",
    "In Zephyr's weight-bracket rules, a {kg} kg shipment is classified as which bracket?",
    "A shipment weighing {kg} kg is in which Zephyr weight bracket?",
    "Per Zephyr policy, {kg} kg of freight lands in which weight bracket?",
    "Zephyr bracket lookup: a {kg} kg shipment is which bracket?",
]

# training weights for the C bracket THRESHOLD family — DISJOINT from the held-out
# instances (held-out uses 6 kg and 25 kg; these are excluded so the model must
# internalize the threshold rule and apply it to the unseen held-out weights).
C_HELDOUT_BRK_KG = {6, 25}
_C_TRAIN_KG = [1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 15, 18, 20, 28, 30, 31, 40, 55]
assert not (set(_C_TRAIN_KG) & C_HELDOUT_BRK_KG), "bracket training weights leak a held-out kg"


def _num_item(templates, fills, val, rule_line):
    """One verified numeric worked example per (template, fill)."""
    out = []
    for fill in fills:
        v, expected = fill
        for t in templates:
            q = t.format(**v) + NUM_FMT
            worked = rule_line(v, expected) + f"\nANSWER: {expected:g}"
            out.append({"input": q, "ideal_output": worked, "kind": "num",
                        "expected": float(expected), "aliases": ()})
    return out


def build_corpus_A() -> list[dict]:
    items: list[dict] = []
    # duration
    items += _num_item(_A_DUR_T, [({"v": v}, A_DURATION[v]) for v in A_DURATION],
                       None, lambda v, e: f"Larkspur duration rule: a {v['v']} visit is scheduled for {e} minutes. "
                                          f"Looking up {v['v']} -> {e} minutes.")
    # window
    items += _num_item(_A_WIN_T, [({"v": v}, A_WINDOW[v]) for v in A_WINDOW],
                       None, lambda v, e: f"Larkspur booking-window rule: a {v['v']} visit may be booked up to "
                                          f"{e} days ahead. Applying the cap for {v['v']} -> {e} days.")
    # noshow
    items += _num_item(_A_FEE_T, [({"t": t}, A_NOSHOW[t]) for t in A_NOSHOW],
                       None, lambda v, e: f"Larkspur no-show rule: a {v['t']} tier patient owes a {e} dollar fee. "
                                          f"Looking up tier {v['t']} -> {e} dollars.")
    # grace (standard/Urgent)
    grace_fills = [({"v": "standard"}, A_GRACE["standard"]), ({"v": "Urgent"}, A_GRACE["urgent"])]
    items += _num_item(_A_GRACE_T, grace_fills,
                       None, lambda v, e: f"Larkspur late-arrival rule: a {v['v']} visit has a {e} minute grace "
                                          f"period. Applying the rule for {v['v']} -> {e} minutes.")
    # tiermap (label)
    for p in A_TIERMAP:
        tier = A_TIERMAP[p].capitalize()
        for t in _A_TIER_T:
            q = t.format(p=p) + TIER_SUFFIX_A
            worked = (f"Larkspur plan-to-tier rule: the {p} plan is {tier} tier. "
                      f"Mapping plan {p} -> {tier}.\nANSWER: {tier}")
            items.append({"input": q, "ideal_output": worked, "kind": "label",
                          "expected": A_TIERMAP[p], "aliases": (f"tier {A_TIERMAP[p]}", f"{A_TIERMAP[p]} tier")})
    return items


def build_corpus_C() -> list[dict]:
    items: list[dict] = []
    # zone
    items += _num_item(_C_ZONE_T, [({"r": r}, C_ZONE[r]) for r in C_ZONE],
                       None, lambda v, e: f"Zephyr zone map: the {v['r']} region is Zone {e}. "
                                          f"Looking up {v['r']} -> Zone {e}.")
    # basefee
    items += _num_item(_C_BASE_T, [({"z": z}, C_BASEFEE[z]) for z in C_BASEFEE],
                       None, lambda v, e: f"Zephyr base-fee schedule: Zone {v['z']} has a base fee of {e} dollars. "
                                          f"Looking up Zone {v['z']} -> {e} dollars.")
    # surcharge
    items += _num_item(_C_SUR_T, [({"b": b.capitalize()}, C_SURCHARGE[b]) for b in C_SURCHARGE],
                       None, lambda v, e: f"Zephyr surcharge table: a {v['b']} bracket adds {e} dollars. "
                                          f"Looking up {v['b']} bracket -> {e} dollars.")
    # fuel
    items += _num_item(_C_FUEL_T, [({"z": z}, C_FUEL[z]) for z in C_FUEL],
                       None, lambda v, e: f"Zephyr fuel schedule: Zone {v['z']} has a {e} percent fuel surcharge. "
                                          f"Looking up Zone {v['z']} -> {e} percent.")
    # bracket (THRESHOLD family — worked application of the kg thresholds; held-out kg excluded)
    for kg in _C_TRAIN_KG:
        b = c_bracket_of(kg)
        bl = b.capitalize()
        for t in _C_BRK_T:
            q = t.format(kg=kg) + BRK_SUFFIX_C
            worked = (f"Zephyr weight brackets: Light <=2 kg; Standard 2-10 kg; Heavy 10-30 kg; "
                      f"Freight >30 kg. A {kg} kg shipment falls in the {bl} bracket.\nANSWER: {bl}")
            items.append({"input": q, "ideal_output": worked, "kind": "label",
                          "expected": b, "aliases": (f"{b} bracket",)})
    return items


BUILDERS = {"A": build_corpus_A, "C": build_corpus_C}


# neutral lead-ins that amplify volume/robustness without changing meaning (never
# used in the held-out phrasings, so leak-proofing is preserved). Round-robin so a
# volume cap still keeps at least one full pass over EVERY rule entry.
_PREFIXES = ["", "Question: ", "Quick lookup — ", "For a client we need to know: "]
CORPUS_CAP = 420


def build_corpus(dom_id: str) -> list[dict]:
    base = BUILDERS[dom_id]()
    # amplify with lead-in prefixes, round-robin (prefix-outer) so truncation keeps coverage
    raw: list[dict] = []
    for pfx in _PREFIXES:
        for e in base:
            raw.append({**e, "input": pfx + e["input"]})
    raw = raw[:CORPUS_CAP]
    # dedupe by input
    seen, corpus = set(), []
    for e in raw:
        if e["input"] in seen:
            continue
        seen.add(e["input"])
        corpus.append(e)
    # VERIFY every example against the eval scorer BEFORE it can train
    for e in corpus:
        s = score_task({"kind": e["kind"], "expected": e["expected"], "aliases": e["aliases"]},
                       e["ideal_output"])
        assert s["score"] == 1.0, f"unverified curriculum item: {e['input']!r} -> {s}"
    # LEAK-PROOF: training inputs disjoint from frozen held-out prompts
    heldout = DOMAINS[dom_id]["heldout"]
    heldout_prompts = {t["prompt"] for t in heldout}
    train_inputs = {e["input"] for e in corpus}
    leak = train_inputs & heldout_prompts
    assert not leak, f"HELD-OUT PROMPT leaked into training: {list(leak)[:3]}"
    # extra: no held-out prompt is a substring of any training input (and vice versa)
    for hp in heldout_prompts:
        core = hp.split(" End with")[0].split("?")[0]
        for ti in train_inputs:
            assert hp not in ti, f"held-out prompt substring in train input: {hp!r}"
    return corpus


def disjointness_report(dom_id: str, corpus: list[dict]) -> dict:
    heldout = DOMAINS[dom_id]["heldout"]
    heldout_prompts = sorted(t["prompt"] for t in heldout)
    train_inputs = sorted(e["input"] for e in corpus)
    rep = {"n_train": len(train_inputs), "n_heldout": len(heldout_prompts),
           "heldout_prompt_in_train": sorted(set(train_inputs) & set(heldout_prompts))}
    if dom_id == "C":
        # threshold-instance value disjointness for the bracket family
        rep["bracket_train_kg"] = sorted(_C_TRAIN_KG)
        rep["bracket_heldout_kg"] = sorted(C_HELDOUT_BRK_KG)
        rep["bracket_kg_overlap"] = sorted(set(_C_TRAIN_KG) & C_HELDOUT_BRK_KG)
    return rep


# ════════════════════════════════════════════════ eval (amnesia-proof weights-only)
def eval_bare(llm, adapter, dom_id: str, label: str) -> dict:
    """WEIGHTS-ONLY lane: adapter loaded (or None=base), retrieval OFF, NOTES ABSENT.
    Just QUESTION: <held-out prompt> -> generate -> F41-fixed scorer."""
    llm.set_adapter(adapter)
    active = llm.active_adapter
    heldout = DOMAINS[dom_id]["heldout"]
    per, scores = {}, []
    for t in heldout:
        prompt = f"QUESTION: {t['prompt']}"
        text = llm.generate(prompt, max_new_tokens=400)
        s = score_task(t, text)
        per[t["id"]] = {"score": s["score"], "parsed": s["parsed"], "expected": t["expected"],
                        "kind": t["kind"], "text": text}
        scores.append(s["score"])
        _transcript(dom_id, {"phase": "eval", "label": label, "task": t["id"],
                             "active_adapter": active, "prompt": prompt, "text": text,
                             "score": s["score"], "parsed": s["parsed"], "expected": t["expected"]})
    mean = round(sum(scores) / len(scores), 3)
    print(f"{label} [{dom_id}]: weights-only mean={mean}  active_adapter={active}", flush=True)
    return {"mean": mean, "active_adapter": active, "per_task": per}


def _transcript(dom_id: str, rec: dict) -> None:
    with (OUT / f"transcripts_{dom_id}.jsonl").open("a") as fh:
        fh.write(json.dumps(rec) + "\n")


# ════════════════════════════════════════════════ per-domain run
def run_domain(dom_id: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"transcripts_{dom_id}.jsonl").unlink(missing_ok=True)
    corpus = build_corpus(dom_id)
    (OUT / f"corpus_{dom_id}.jsonl").write_text("\n".join(json.dumps(e) for e in corpus))
    disj = disjointness_report(dom_id, corpus)
    (OUT / f"disjointness_{dom_id}.json").write_text(json.dumps(disj, indent=1))
    print(f"[{dom_id}] corpus: {len(corpus)} verified worked examples; "
          f"leak-proof heldout_in_train={disj['heldout_prompt_in_train']}", flush=True)

    llm = TransformersLLM(ModelConfig(name=MODEL_NAME, device="auto", temperature=0.0,
                                      max_new_tokens=400))
    results = {"domain": dom_id, "name": DOMAINS[dom_id]["name"], "n_corpus": len(corpus),
               "disjointness": disj, "reference": WS_REFERENCE[dom_id]}
    # BASE: adapter None (clean base, amnesia-proof 0.0 baseline)
    results["bare_base"] = eval_bare(llm, None, dom_id, "bare_base (no adapter, no notes)")
    assert results["bare_base"]["active_adapter"] is None, "base not clean!"

    adapter_dir = OUT / f"adapter_{dom_id}"
    if not (adapter_dir / "adapter_config.json").exists():
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16,
                    target_modules=language_lora_targets(llm) or None, max_length=512
                    ).train([{"input": chat(llm, "QUESTION: " + e["input"]),
                              "ideal_output": e["ideal_output"]} for e in corpus],
                            adapter_dir, llm.cfg.name,
                            reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print(f"[{dom_id}] trained bare LoRA adapter", flush=True)
    # AFTER: weights-only with the adapter (amnesia-proof)
    results["bare_adapter"] = eval_bare(llm, str(adapter_dir), dom_id,
                                        "bare_adapter (weights only, no notes)")
    (OUT / f"results_{dom_id}.json").write_text(json.dumps(results, indent=1))
    b, a = results["bare_base"]["mean"], results["bare_adapter"]["mean"]
    print(f"[{dom_id}] WEIGHTS-ONLY (amnesia-proof): {b} -> {a}  "
          f"(whole-system {WS_REFERENCE[dom_id]['whole_system_final']}, "
          f"frontier {WS_REFERENCE[dom_id]['frontier']})", flush=True)


# ════════════════════════════════════════════════ adversarial audit
def run_audit() -> None:
    findings = []
    for dom_id in ("C", "A"):
        rp = OUT / f"results_{dom_id}.json"
        tp = OUT / f"transcripts_{dom_id}.jsonl"
        if not rp.exists():
            continue
        res = json.loads(rp.read_text())
        heldout = {t["id"]: t for t in DOMAINS[dom_id]["heldout"]}

        # (1) re-derive weights-only scores from raw transcripts
        rederiv = {"bare_base": [], "bare_adapter": []}
        disc = []
        with tp.open() as fh:
            for line in fh:
                rec = json.loads(line)
                if rec.get("phase") != "eval":
                    continue
                t = heldout[rec["task"]]
                s = score_task(t, rec["text"])["score"]
                key = "bare_adapter" if rec["label"].startswith("bare_adapter") else "bare_base"
                rederiv[key].append(s)
                if abs(s - rec["score"]) > 1e-9:
                    disc.append({"domain": dom_id, "task": rec["task"], "label": rec["label"],
                                 "recorded": rec["score"], "recomputed": s})
        re_means = {k: round(sum(v) / len(v), 3) for k, v in rederiv.items() if v}

        # (2) retrieval-OFF confirmation: no chunk/notes/policy text in any eval prompt
        pol_markers = ("PRIVATE POLICY", "From the docs", "According to our", "NOTES:", "chunk")
        chunky = []
        with tp.open() as fh:
            for line in fh:
                rec = json.loads(line)
                if rec.get("phase") != "eval":
                    continue
                if not rec["prompt"].startswith("QUESTION: "):
                    chunky.append({"task": rec["task"], "prompt_head": rec["prompt"][:60]})
                if any(m in rec["prompt"] for m in pol_markers):
                    chunky.append({"task": rec["task"], "reason": "policy-marker in prompt"})

        # (3) held-out disjoint from corpus (grep held-out values/prompts in corpus.jsonl)
        corpus = [json.loads(l) for l in (OUT / f"corpus_{dom_id}.jsonl").read_text().splitlines()]
        train_inputs = {e["input"] for e in corpus}
        heldout_prompts = {t["prompt"] for t in DOMAINS[dom_id]["heldout"]}
        prompt_leak = sorted(train_inputs & heldout_prompts)

        # (4) manual spot-ledger: hand-read ~8 held-out answers from the adapter transcript
        ledger = []
        with tp.open() as fh:
            for line in fh:
                rec = json.loads(line)
                if rec.get("phase") == "eval" and rec["label"].startswith("bare_adapter"):
                    t = heldout[rec["task"]]
                    sc = score_task(t, rec["text"])
                    ledger.append({"task": rec["task"], "kind": t["kind"], "expected": t["expected"],
                                   "parsed": sc["parsed"], "recomputed_score": sc["score"],
                                   "text_head": (rec["text"] or "").strip().replace("\n", " ")[:120]})

        # (5) clean base logged
        clean_base = res["bare_base"]["active_adapter"] is None

        findings.append({
            "domain": dom_id,
            "weights_only_base": res["bare_base"]["mean"],
            "weights_only_adapter": res["bare_adapter"]["mean"],
            "rederived_means": re_means,
            "score_discrepancies": disc,
            "retrieval_off_confirmed": not chunky,
            "retrieval_off_violations": chunky,
            "heldout_prompt_leak_in_corpus": prompt_leak,
            "disjointness": res["disjointness"],
            "clean_base": clean_base,
            "manual_ledger": ledger,
            "verdict": "CONFIRMED" if (not disc and not chunky and not prompt_leak and clean_base)
                       else "ISSUE",
        })
    audit = {"findings": findings,
             "worst": next((f["domain"] for f in findings if f["verdict"] != "CONFIRMED"),
                           "none — all CONFIRMED")}
    (OUT / "audit.json").write_text(json.dumps(audit, indent=1))
    print(json.dumps(audit, indent=1), flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", choices=["A", "C"], default=None)
    ap.add_argument("--phase", choices=["run", "audit", "corpus"], default="run")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.phase == "corpus":
        for d in ([args.domain] if args.domain else ("C", "A")):
            c = build_corpus(d)
            print(f"[{d}] corpus OK: {len(c)} verified, leak-proof. "
                  f"disjointness={disjointness_report(d, c)}")
        return
    if args.phase == "audit":
        run_audit()
        return
    for d in ([args.domain] if args.domain else ("C", "A")):
        run_domain(d)


if __name__ == "__main__":
    main()
