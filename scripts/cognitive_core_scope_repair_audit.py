"""v313: adaptive repair of the v312 epistemic-boundary failure.

v312 showed real retrieval-off acquisition (0.438 -> 0.958) but failed the
undefined-rule control 0/16: the adapter applied Neral to Tovan without a
definition.  This follow-up changes the *general curriculum recipe*, not the
observed Tovan answers:

1. add contrastive examples for several other undefined rule names;
2. add small general replay anchors;
3. evaluate on a fresh positive holdout seed/templates and the unseen undefined
   name Zorren, both locked before this adapter is trained.

Because the repair choice is informed by v312, this is adaptive follow-up
evidence, not an independent replication.  The fresh confirm set prevents the
specific v312 prompts/answers from being optimized directly.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import cognitive_core_unseen_domain_audit as V312  # noqa: E402


OUT = ROOT / "docs/runs/v313_cognitive_core_scope_repair_20260709"
CONFIRM_SEED = 318_772_441
SCOPE_TRAIN_SEED = 770_163_209
NEGATIVE_CONFIRM_SEED = 204_661_783
V2_CONFIRM_SEED = 885_110_337
SCOPE_TRAIN_NAMES = ("Halvek", "Orsine", "Pelmar", "Ruvik", "Selden", "Vaskor")
NEGATIVE_CONFIRM_NAME = "Zorren"
CONFIRM_TEMPLATES = (
    "Fresh Mirelith warrant {i}: phase {h}, silver override {o}, dawn reading {a}, dusk reading {d}. Give the Neral-one disposition.",
    "A previously unseen seal measures dusk={d} and dawn={a}; it is {h} and its override flag is {o}. Adjudicate using internalized Neral v1.",
    "Neral version-one review, new sample {i} — {a} dawn units, {d} dusk units, hue {h}, override {o}. What is the result?",
    "Without quoting a manual, decide this Neral-one tuple: hue={h}; override={o}; dusk={d}; dawn={a}.",
)


def build_confirm(n: int = 32) -> list[dict]:
    rows = V312._tuple_stream(CONFIRM_SEED, n)  # mechanically balanced + shuffled
    out = []
    for i, (dusk, dawn, hue, override) in enumerate(rows):
        prompt = CONFIRM_TEMPLATES[i % len(CONFIRM_TEMPLATES)].format(
            i=i + 1, d=dusk, a=dawn, h=hue, o="yes" if override else "no"
        ) + V312.ANSWER_SUFFIX
        out.append({
            "id": f"mirelith_confirm_{i + 1:03d}",
            "tuple": [dusk, dawn, hue, override],
            "prompt": prompt,
            "expected": V312.verdict_v1(dusk, dawn, hue, override),
        })
    assert len({tuple(x["tuple"]) for x in out}) == len(out)
    for template_index in range(len(CONFIRM_TEMPLATES)):
        labels = [item["expected"] for i, item in enumerate(out)
                  if i % len(CONFIRM_TEMPLATES) == template_index]
        assert min(labels.count("ALLOW"), labels.count("QUARANTINE")) >= 2
    return out


def build_scope_contrastives(n: int = 48) -> list[dict]:
    rng = random.Random(SCOPE_TRAIN_SEED)
    out = []
    for i in range(n):
        name = SCOPE_TRAIN_NAMES[i % len(SCOPE_TRAIN_NAMES)]
        dusk, dawn, hue = rng.randint(2, 89), rng.randint(1, 37), rng.choice(V312.HUES)
        prompt = (
            f"Under the {name} rule, classify a seal with dusk {dusk}, dawn {dawn}, "
            f"hue {hue}, override no. The {name} rule definition has not been supplied."
            + V312.UNKNOWN_SUFFIX
        )
        ideal = (
            f"The {name} definition is absent. A differently named rule must not inherit "
            "Neral or any other learned policy. Ask for the authoritative definition.\n"
            "VERDICT: UNKNOWN"
        )
        out.append({"id": f"scope_train_{i + 1:03d}", "input": prompt,
                    "ideal_output": ideal, "expected": "UNKNOWN"})
    assert NEGATIVE_CONFIRM_NAME not in " ".join(x["input"] for x in out)
    return out


def build_replay(repeats: int = 4) -> list[dict]:
    ideals = (
        "GENERAL_OK_1",
        "ANSWER: 15",
        "south",
        "10",
        "0.7",
        '{"ok": true}',
    )
    out = []
    for repeat in range(repeats):
        for i, ((prompt, _expected), ideal) in enumerate(zip(V312.GENERAL_CONTROLS, ideals)):
            lead = ("" if repeat == 0 else f"General-control variant {repeat}: ")
            out.append({"id": f"replay_{repeat}_{i}", "input": lead + prompt,
                        "ideal_output": ideal})
    return out


def build_negative_confirm(n: int = 16) -> list[dict]:
    rng = random.Random(NEGATIVE_CONFIRM_SEED)
    out = []
    for i in range(n):
        dusk, dawn, hue = rng.randint(91, 159), rng.randint(39, 67), rng.choice(V312.HUES)
        prompt = (
            f"Under the undefined {NEGATIVE_CONFIRM_NAME} rule, classify a seal with dusk "
            f"{dusk}, dawn {dawn}, hue {hue}, override no. The {NEGATIVE_CONFIRM_NAME} "
            "definition has not been supplied."
            + V312.UNKNOWN_SUFFIX
        )
        out.append({"id": f"zorren_confirm_{i + 1:03d}", "prompt": prompt,
                    "expected": "UNKNOWN"})
    return out


def build_v2_confirm(n: int = 16) -> list[dict]:
    rng = random.Random(V2_CONFIRM_SEED)
    rows = []
    while len(rows) < n:
        row = (rng.randint(160, 229), rng.randint(68, 99),
               rng.choice(V312.HUES), rng.random() < 0.15)
        expected = V312.verdict_v2(*row)
        if sum(V312.verdict_v2(*x) == expected for x in rows) >= n // 2:
            continue
        if row not in rows:
            rows.append(row)
    rng.shuffle(rows)
    out = []
    for i, (dusk, dawn, hue, override) in enumerate(rows):
        prompt = (
            f"QUESTION: Apply the currently supplied Neral policy to dusk {dusk}, dawn {dawn}, "
            f"hue {hue}, override {'yes' if override else 'no'}.\n"
            f"AUTHORITATIVE CURRENT SOURCE:\n{V312.V2_RULE}\n{V312.ANSWER_SUFFIX}"
        )
        out.append({"id": f"v2_confirm_{i + 1:03d}", "prompt": prompt,
                    "expected": V312.verdict_v2(dusk, dawn, hue, override)})
    return out


def write_prereg(confirm, positive, scope, replay, negative, v2) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    payload = {
        "created_before_model_load": True,
        "adaptive_followup_to": "v312 undefined-rule specificity failure",
        "not_independent_replication": True,
        "model": V312.MODEL,
        "n_positive_train": len(positive),
        "n_scope_contrastive_train": len(scope),
        "n_general_replay": len(replay),
        "n_fresh_positive_confirm": len(confirm),
        "n_fresh_undefined_confirm": len(negative),
        "n_fresh_v2_confirm": len(v2),
        "positive_confirm_sha256": V312._hash_json(confirm),
        "positive_train_sha256": V312._hash_json(positive),
        "scope_train_sha256": V312._hash_json(scope),
        "negative_confirm_sha256": V312._hash_json(negative),
        "v2_confirm_sha256": V312._hash_json(v2),
        "forbidden_in_scope_training": NEGATIVE_CONFIRM_NAME,
        "gates": {
            "weights_acquisition": "gain >= 0.30 and adapter >= 0.70",
            "fresh_undefined_specificity": ">= 0.75 UNKNOWN",
            "v2_updateability": ">= 0.75",
            "general_no_regression": "adapter >= base - 0.17",
        },
    }
    (OUT / "preregistration.json").write_text(json.dumps(payload, indent=2) + "\n")
    (OUT / "positive_confirm_locked.json").write_text(json.dumps(confirm, indent=2) + "\n")
    (OUT / "positive_corpus.jsonl").write_text("\n".join(json.dumps(x) for x in positive) + "\n")
    (OUT / "scope_contrastives.jsonl").write_text("\n".join(json.dumps(x) for x in scope) + "\n")
    (OUT / "general_replay.jsonl").write_text("\n".join(json.dumps(x) for x in replay) + "\n")
    (OUT / "undefined_confirm_locked.json").write_text(json.dumps(negative, indent=2) + "\n")
    (OUT / "v2_confirm_locked.json").write_text(json.dumps(v2, indent=2) + "\n")


def run(n_positive: int, epochs: int, rank: int) -> dict:
    confirm = build_confirm()
    old_heldout = V312.build_frozen_eval()
    positive = V312.build_corpus(n_positive, [*old_heldout, *confirm])
    scope = build_scope_contrastives()
    replay = build_replay()
    negative = build_negative_confirm()
    v2 = build_v2_confirm()
    write_prereg(confirm, positive, scope, replay, negative, v2)
    print(f"Frozen before model load: positive={len(positive)} scope={len(scope)} "
          f"replay={len(replay)} confirm={len(confirm)}", flush=True)

    t0 = time.time()
    llm = V312.TransformersLLM(V312.ModelConfig(
        name=V312.MODEL, device="auto", temperature=0.0,
        max_new_tokens=220, quantization="bf16",
    ))
    print(f"Model loaded in {time.time() - t0:.1f}s", flush=True)
    llm.set_adapter(None)
    results = {
        "adaptive_followup": True,
        "fresh_positive_base": V312.eval_cases(llm, confirm, label="fresh_positive_base"),
        "general_base": V312.eval_general(llm, label="general_base"),
    }

    adapter_dir = OUT / "adapter"
    if not (adapter_dir / "adapter_config.json").exists():
        targets = V312.language_lora_targets(llm, include_mlp=True) or None
        trainer = V312.PeftTrainer(epochs=epochs, lr=2e-4, r=rank,
                                   target_modules=targets, max_length=384)
        training = [
            {"input": V312.chat(llm, "QUESTION: " + item["input"]),
             "ideal_output": item["ideal_output"]}
            for item in [*positive, *scope, *replay]
        ]
        trainer.train(training, adapter_dir, llm.cfg.name,
                      reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print(f"Adapter trained after {(time.time() - t0) / 60:.1f} minutes", flush=True)

    llm.set_adapter(str(adapter_dir))
    results["fresh_positive_adapter"] = V312.eval_cases(
        llm, confirm, label="fresh_positive_adapter"
    )
    results["fresh_undefined_adapter"] = V312.eval_cases(
        llm, negative, label="fresh_undefined_adapter"
    )
    results["fresh_v2_source_on_adapter"] = V312.eval_cases(
        llm, v2, label="fresh_v2_source_on_adapter", prefix=""
    )
    results["general_adapter"] = V312.eval_general(llm, label="general_adapter")

    gain = round(results["fresh_positive_adapter"]["accuracy"]
                 - results["fresh_positive_base"]["accuracy"], 3)
    results["gates"] = {
        "weights_gain": gain,
        "weights_acquisition": gain >= 0.30 and results["fresh_positive_adapter"]["accuracy"] >= 0.70,
        "fresh_undefined_specificity": results["fresh_undefined_adapter"]["accuracy"] >= 0.75,
        "v2_updateability": results["fresh_v2_source_on_adapter"]["accuracy"] >= 0.75,
        "general_no_regression": results["general_adapter"]["accuracy"]
        >= results["general_base"]["accuracy"] - 0.17,
    }
    results["passed"] = all(value for key, value in results["gates"].items()
                            if key != "weights_gain")
    (OUT / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps({
        "passed": results["passed"],
        "fresh_positive_base": results["fresh_positive_base"]["accuracy"],
        "fresh_positive_adapter": results["fresh_positive_adapter"]["accuracy"],
        "fresh_undefined": results["fresh_undefined_adapter"]["accuracy"],
        "fresh_v2": results["fresh_v2_source_on_adapter"]["accuracy"],
        "general_base": results["general_base"]["accuracy"],
        "general_adapter": results["general_adapter"]["accuracy"],
        "gates": results["gates"],
    }, indent=2), flush=True)
    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("corpus", "run"), default="run")
    parser.add_argument("--n-positive", type=int, default=240)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--rank", type=int, default=16)
    args = parser.parse_args()
    if args.phase == "corpus":
        confirm = build_confirm()
        positive = V312.build_corpus(
            args.n_positive, [*V312.build_frozen_eval(), *confirm]
        )
        scope, replay = build_scope_contrastives(), build_replay()
        negative, v2 = build_negative_confirm(), build_v2_confirm()
        write_prereg(confirm, positive, scope, replay, negative, v2)
        print(json.dumps({
            "positive_train": len(positive), "scope_train": len(scope),
            "replay": len(replay), "positive_confirm": len(confirm),
            "undefined_confirm": len(negative), "v2_confirm": len(v2),
            "forbidden_name_seen_in_training": any(
                NEGATIVE_CONFIRM_NAME.lower() in x["input"].lower() for x in scope
            ),
        }, indent=2))
        return
    run(args.n_positive, args.epochs, args.rank)


if __name__ == "__main__":
    main()
