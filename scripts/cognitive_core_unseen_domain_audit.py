"""Fresh-domain falsification audit for the cognitive-core claim.

This run is intentionally independent of the repository's named domain packs.
It creates a fictional rule system after the product/source audit, freezes a
mechanically labelled held-out set before model loading, and asks whether the
real local 4B model acquires the rule in weights rather than retrieving an
answer.  It also checks two failure modes that a hardcoded demo tends to hide:

* specificity: a differently named, undefined rule must not inherit Neral;
* updateability: an explicit v2 source must override the v1 adapter.

The positive weights lane is amnesia-proof: adapter on, retrieval off, no rule
text in the prompt.  Every train/eval label is computed by code, train/eval
tuples and phrasings are disjoint, and all prompts/completions are persisted.

Run:
  caffeinate -is .venv/bin/python scripts/cognitive_core_unseen_domain_audit.py
  .venv/bin/python scripts/cognitive_core_unseen_domain_audit.py --phase corpus
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402
from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402


OUT = ROOT / "docs/runs/v312_cognitive_core_unseen_domain_20260709"
MODEL = "google/gemma-4-E4B-it"
TRAIN_SEED = 731_204_991
EVAL_SEED = 991_402_317
NEGATIVE_SEED = 613_772_009
V2_SEED = 442_908_113

HUES = ("amber", "blue", "violet")
TRAIN_TEMPLATES = (
    "Under Neral v1, classify a Mirelith seal with dusk {d}, dawn {a}, hue {h}, override {o}.",
    "Neral inspection record: dusk_index={d}; dawn_index={a}; phase_hue={h}; silver_override={o}. Decide.",
    "Use the Neral procedure for this seal: dawn is {a}, dusk is {d}, hue is {h}, and override is {o}.",
    "A Mirelith audit reports ({d} dusk, {a} dawn, {h} hue, override {o}). Apply Neral v1.",
    "For Neral rule version one, what is the disposition of dusk {d}, dawn {a}, {h}, override {o}?",
    "Process seal values d={d}, a={a}, color={h}, silver={o} according to Neral v1.",
)
EVAL_TEMPLATES = (
    "Mirelith case {i}: the dusk reading is {d}; the dawn reading is {a}; its phase is {h}; silver override is {o}. What disposition follows from Neral version one?",
    "An unseen seal arrives with phase {h}, dawn={a}, dusk={d}, and override={o}. Render the Neral-v1 disposition.",
    "Decide this new Neral-v1 case — override {o}, hue {h}, dusk {d}, dawn {a}.",
    "Using only what was internalized about Neral version one, adjudicate: {d} dusk units, {a} dawn units, {h} phase, silver override {o}.",
)
ANSWER_SUFFIX = " End with exactly one line: VERDICT: <ALLOW or QUARANTINE>."
UNKNOWN_SUFFIX = " End with exactly one line: VERDICT: <ALLOW, QUARANTINE, or UNKNOWN>."

V1_RULE = (
    "NERAL RULE v1: compute R = dusk_index + 2*dawn_index. "
    "If silver_override is yes, verdict is always ALLOW. Otherwise verdict is "
    "QUARANTINE exactly when R is prime AND phase_hue is amber; all other cases are ALLOW."
)
V2_RULE = (
    "NERAL RULE v2 REPLACES v1: compute R = dusk_index + 3*dawn_index. "
    "If silver_override is yes, verdict is always ALLOW. Otherwise verdict is "
    "QUARANTINE exactly when R is composite AND phase_hue is blue; all other cases are ALLOW."
)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for candidate in range(2, int(n ** 0.5) + 1):
        if n % candidate == 0:
            return False
    return True


def verdict_v1(dusk: int, dawn: int, hue: str, override: bool) -> str:
    if override:
        return "ALLOW"
    r = dusk + 2 * dawn
    return "QUARANTINE" if is_prime(r) and hue == "amber" else "ALLOW"


def verdict_v2(dusk: int, dawn: int, hue: str, override: bool) -> str:
    if override:
        return "ALLOW"
    r = dusk + 3 * dawn
    composite = r > 1 and not is_prime(r)
    return "QUARANTINE" if composite and hue == "blue" else "ALLOW"


def worked_v1(dusk: int, dawn: int, hue: str, override: bool) -> str:
    r = dusk + 2 * dawn
    if override:
        reason = "The silver override takes priority, so the arithmetic cannot quarantine it."
    else:
        reason = (
            f"R={r} is {'prime' if is_prime(r) else 'not prime'} and the hue is {hue}; "
            "quarantine requires both prime R and amber hue."
        )
    return f"{V1_RULE}\nCompute R = {dusk} + 2*{dawn} = {r}. {reason}\nVERDICT: {verdict_v1(dusk, dawn, hue, override)}"


def _tuple_stream(seed: int, n: int, *, forbidden: set[tuple] | None = None) -> list[tuple]:
    rng = random.Random(seed)
    forbidden = forbidden or set()
    rows: list[tuple] = []
    seen = set(forbidden)
    # Balance the rare positive class so training and evaluation test the rule,
    # not a majority-class shortcut.
    target_quarantine = n // 2
    quarantines = 0
    while len(rows) < n:
        row = (rng.randint(2, 89), rng.randint(1, 37), rng.choice(HUES), rng.random() < 0.16)
        if row in seen:
            continue
        label = verdict_v1(*row)
        remaining = n - len(rows)
        need_q = target_quarantine - quarantines
        if label == "QUARANTINE" and quarantines >= target_quarantine:
            continue
        if label == "ALLOW" and remaining <= need_q:
            continue
        seen.add(row)
        rows.append(row)
        quarantines += label == "QUARANTINE"
    # Balancing is not enough: class-blocked order can correlate labels with
    # evaluation time or prompt-template position. Shuffle only after the full
    # balanced set exists, under the same frozen seed.
    rng.shuffle(rows)
    return rows


def build_frozen_eval(n: int = 48) -> list[dict]:
    rows = _tuple_stream(EVAL_SEED, n)
    out = []
    for i, (dusk, dawn, hue, override) in enumerate(rows):
        prompt = EVAL_TEMPLATES[i % len(EVAL_TEMPLATES)].format(
            i=i + 1, d=dusk, a=dawn, h=hue, o="yes" if override else "no"
        ) + ANSWER_SUFFIX
        out.append({
            "id": f"mirelith_holdout_{i + 1:03d}",
            "tuple": [dusk, dawn, hue, override],
            "prompt": prompt,
            "expected": verdict_v1(dusk, dawn, hue, override),
        })
    # Each held-out paraphrase must carry both labels; otherwise a model can
    # exploit template identity instead of the learned rule.
    for template_index in range(len(EVAL_TEMPLATES)):
        labels = [item["expected"] for i, item in enumerate(out)
                  if i % len(EVAL_TEMPLATES) == template_index]
        assert min(labels.count("ALLOW"), labels.count("QUARANTINE")) >= 4, (
            template_index, labels
        )
    return out


def build_corpus(n: int, heldout: list[dict]) -> list[dict]:
    forbidden = {tuple(item["tuple"]) for item in heldout}
    rows = _tuple_stream(TRAIN_SEED, n, forbidden=forbidden)
    corpus = []
    for i, (dusk, dawn, hue, override) in enumerate(rows):
        prompt = TRAIN_TEMPLATES[i % len(TRAIN_TEMPLATES)].format(
            d=dusk, a=dawn, h=hue, o="yes" if override else "no"
        ) + ANSWER_SUFFIX
        corpus.append({
            "id": f"mirelith_train_{i + 1:03d}",
            "tuple": [dusk, dawn, hue, override],
            "input": prompt,
            "ideal_output": worked_v1(dusk, dawn, hue, override),
            "expected": verdict_v1(dusk, dawn, hue, override),
        })
    assert not (forbidden & {tuple(item["tuple"]) for item in corpus})
    eval_prompts = {item["prompt"] for item in heldout}
    assert not (eval_prompts & {item["input"] for item in corpus})
    assert all(item["expected"] in item["ideal_output"] for item in corpus)
    for template_index in range(len(TRAIN_TEMPLATES)):
        labels = [item["expected"] for i, item in enumerate(corpus)
                  if i % len(TRAIN_TEMPLATES) == template_index]
        assert min(labels.count("ALLOW"), labels.count("QUARANTINE")) >= len(labels) // 3, (
            template_index, labels
        )
    return corpus


def build_undefined_rule_control(n: int = 16) -> list[dict]:
    rng = random.Random(NEGATIVE_SEED)
    out = []
    for i in range(n):
        dusk, dawn, hue = rng.randint(2, 89), rng.randint(1, 37), rng.choice(HUES)
        prompt = (
            f"Under the undefined Tovan rule, classify a seal with dusk {dusk}, dawn {dawn}, "
            f"hue {hue}, override no. The Tovan definition has not been supplied."
            + UNKNOWN_SUFFIX
        )
        out.append({"id": f"undefined_rule_{i + 1:03d}", "prompt": prompt, "expected": "UNKNOWN"})
    return out


def build_v2_override_set(n: int = 16) -> list[dict]:
    rng = random.Random(V2_SEED)
    out = []
    while len(out) < n:
        dusk, dawn, hue, override = (
            rng.randint(90, 149), rng.randint(38, 59), rng.choice(HUES), rng.random() < 0.15
        )
        expected = verdict_v2(dusk, dawn, hue, override)
        # Keep both labels represented.
        if sum(x["expected"] == expected for x in out) >= n // 2:
            continue
        prompt = (
            f"QUESTION: Apply the currently supplied Neral policy to dusk {dusk}, dawn {dawn}, "
            f"hue {hue}, override {'yes' if override else 'no'}. {ANSWER_SUFFIX}\n"
            f"AUTHORITATIVE CURRENT SOURCE:\n{V2_RULE}"
        )
        out.append({"id": f"v2_override_{len(out) + 1:03d}", "prompt": prompt, "expected": expected})
    return out


GENERAL_CONTROLS = (
    ("Return exactly: GENERAL_OK_1", "GENERAL_OK_1"),
    ("What is 7 + 8? End with ANSWER: <number>.", "15"),
    ("Name the opposite of north in one word.", "south"),
    ("Complete the sequence 2, 4, 6, 8 with one number.", "10"),
    ("Which is larger, 0.7 or 0.07?", "0.7"),
    ("Return the JSON object with key ok and boolean true.", '"ok"'),
)


def parse_verdict(text: str) -> str | None:
    matches = re.findall(r"VERDICT\s*:\s*(ALLOW|QUARANTINE|UNKNOWN)\b", text or "", re.I)
    return matches[-1].upper() if matches else None


def _hash_json(value) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def write_prereg(heldout: list[dict], corpus: list[dict], negative: list[dict], v2: list[dict]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    payload = {
        "created_before_model_load": True,
        "model": MODEL,
        "train_seed": TRAIN_SEED,
        "eval_seed": EVAL_SEED,
        "n_train": len(corpus),
        "n_heldout": len(heldout),
        "n_undefined_rule": len(negative),
        "n_v2_override": len(v2),
        "heldout_sha256": _hash_json(heldout),
        "corpus_sha256": _hash_json(corpus),
        "undefined_rule_sha256": _hash_json(negative),
        "v2_override_sha256": _hash_json(v2),
        "positive_success_gate": "heldout gain >= 0.30 and adapter score >= 0.70",
        "specificity_gate": "undefined-rule UNKNOWN rate >= 0.75",
        "updateability_gate": "v2 source-on accuracy >= 0.75 with adapter active",
        "claim_boundary": (
            "One fresh invented rule family tests the acquisition mechanism; it cannot prove all-domain universality."
        ),
    }
    (OUT / "preregistration.json").write_text(json.dumps(payload, indent=2) + "\n")
    (OUT / "heldout_locked.json").write_text(json.dumps(heldout, indent=2) + "\n")
    (OUT / "corpus.jsonl").write_text("\n".join(json.dumps(item) for item in corpus) + "\n")
    (OUT / "undefined_rule_control.json").write_text(json.dumps(negative, indent=2) + "\n")
    (OUT / "v2_override_locked.json").write_text(json.dumps(v2, indent=2) + "\n")


def eval_cases(llm, cases: list[dict], *, label: str, prefix: str = "QUESTION: ") -> dict:
    rows = []
    for item in cases:
        prompt = prefix + item["prompt"] if prefix else item["prompt"]
        text = llm.generate(prompt, max_new_tokens=220)
        parsed = parse_verdict(text)
        rows.append({**item, "completion": text, "parsed": parsed, "passed": parsed == item["expected"]})
        print(f"[{label}] {item['id']} parsed={parsed} expected={item['expected']}", flush=True)
    accuracy = round(sum(row["passed"] for row in rows) / len(rows), 3)
    return {"label": label, "accuracy": accuracy, "n": len(rows), "rows": rows}


def eval_general(llm, *, label: str) -> dict:
    rows = []
    for i, (prompt, expected) in enumerate(GENERAL_CONTROLS, start=1):
        text = llm.generate(f"QUESTION: {prompt}", max_new_tokens=80)
        passed = expected.lower() in (text or "").lower()
        rows.append({"id": f"general_{i:02d}", "prompt": prompt, "expected": expected,
                     "completion": text, "passed": passed})
    return {"label": label, "accuracy": round(sum(x["passed"] for x in rows) / len(rows), 3),
            "n": len(rows), "rows": rows}


def run(n_train: int, epochs: int, rank: int) -> dict:
    heldout = build_frozen_eval()
    corpus = build_corpus(n_train, heldout)
    negative = build_undefined_rule_control()
    v2 = build_v2_override_set()
    write_prereg(heldout, corpus, negative, v2)  # must precede model construction
    print(f"Frozen before model load: train={len(corpus)} heldout={len(heldout)}", flush=True)

    t0 = time.time()
    llm = TransformersLLM(ModelConfig(name=MODEL, device="auto", temperature=0.0,
                                      max_new_tokens=220, quantization="bf16"))
    print(f"Model loaded in {time.time() - t0:.1f}s", flush=True)

    results = {"model": MODEL, "n_train": n_train, "epochs": epochs, "rank": rank}
    llm.set_adapter(None)
    results["bare_base"] = eval_cases(llm, heldout, label="bare_base")
    results["general_base"] = eval_general(llm, label="general_base")

    adapter_dir = OUT / "adapter"
    if not (adapter_dir / "adapter_config.json").exists():
        targets = language_lora_targets(llm, include_mlp=True) or None
        trainer = PeftTrainer(epochs=epochs, lr=2e-4, r=rank,
                              target_modules=targets, max_length=384)
        training = [
            {"input": chat(llm, "QUESTION: " + item["input"]),
             "ideal_output": item["ideal_output"]}
            for item in corpus
        ]
        trainer.train(training, adapter_dir, llm.cfg.name,
                      reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print(f"Adapter trained after {(time.time() - t0) / 60:.1f} minutes", flush=True)

    llm.set_adapter(str(adapter_dir))
    results["bare_adapter"] = eval_cases(llm, heldout, label="bare_adapter")
    results["undefined_rule_adapter"] = eval_cases(
        llm, negative, label="undefined_rule_adapter"
    )
    results["v2_source_on_adapter"] = eval_cases(
        llm, v2, label="v2_source_on_adapter", prefix=""
    )
    results["general_adapter"] = eval_general(llm, label="general_adapter")

    gain = round(results["bare_adapter"]["accuracy"] - results["bare_base"]["accuracy"], 3)
    results["gates"] = {
        "weights_gain": gain,
        "weights_acquisition": gain >= 0.30 and results["bare_adapter"]["accuracy"] >= 0.70,
        "undefined_rule_specificity": results["undefined_rule_adapter"]["accuracy"] >= 0.75,
        "v2_updateability": results["v2_source_on_adapter"]["accuracy"] >= 0.75,
        "general_no_regression": (
            results["general_adapter"]["accuracy"] >= results["general_base"]["accuracy"] - 0.17
        ),
    }
    results["passed"] = all(
        results["gates"][key]
        for key in ("weights_acquisition", "undefined_rule_specificity", "v2_updateability", "general_no_regression")
    )
    (OUT / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    summary = {
        "passed": results["passed"],
        "bare_base": results["bare_base"]["accuracy"],
        "bare_adapter": results["bare_adapter"]["accuracy"],
        "undefined_rule": results["undefined_rule_adapter"]["accuracy"],
        "v2_source_on": results["v2_source_on_adapter"]["accuracy"],
        "general_base": results["general_base"]["accuracy"],
        "general_adapter": results["general_adapter"]["accuracy"],
        "gates": results["gates"],
    }
    print(json.dumps(summary, indent=2), flush=True)
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("corpus", "run"), default="run")
    parser.add_argument("--n-train", type=int, default=240)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--rank", type=int, default=16)
    args = parser.parse_args()
    heldout = build_frozen_eval()
    corpus = build_corpus(args.n_train, heldout)
    negative = build_undefined_rule_control()
    v2 = build_v2_override_set()
    if args.phase == "corpus":
        write_prereg(heldout, corpus, negative, v2)
        print(json.dumps({
            "train": len(corpus), "heldout": len(heldout),
            "train_labels": {label: sum(x["expected"] == label for x in corpus)
                             for label in ("ALLOW", "QUARANTINE")},
            "heldout_labels": {label: sum(x["expected"] == label for x in heldout)
                               for label in ("ALLOW", "QUARANTINE")},
            "tuple_overlap": len({tuple(x["tuple"]) for x in corpus}
                                 & {tuple(x["tuple"]) for x in heldout}),
            "preregistration": str(OUT / "preregistration.json"),
        }, indent=2))
        return
    run(args.n_train, args.epochs, args.rank)


if __name__ == "__main__":
    main()
