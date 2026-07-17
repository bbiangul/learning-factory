"""v265: REAL-knowledge internalization — the firm contract playbook into weights.

The factory self-learns: from the owner's real-shaped rulebook (6 machine-
checkable NDA rules) it GENERATES its own clause-review curriculum (varied
clause phrasings from structured facts), computes every verdict mechanically
from the rules (tool-verified by construction), verifies each example against
the same scorer used at eval, trains via the wired recipe, and is then
evaluated BARE (no notes, no retrieval — amnesia-proof by construction)
against the base model on:
  (a) the frozen v245 held-out (3 verdicts + 2 memos), and
  (b) the VIRGIN Sonnet-authored v249 legal set (8 verdicts + 2 memos) —
      adversarially phrased, never touched by any training design.

Reference points: Sonnet-5 prompt-only scored 0.500 (v249) / 0.590 (v245) on
these sets; v245 bare base ~0.41.

Run: .venv/bin/python scripts/internalize_real_legal.py
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from learning_core.config import ModelConfig  # noqa: E402
from learning_core.learning.trainer import PeftTrainer  # noqa: E402
from learning_core.llm.gateway import TransformersLLM  # noqa: E402

from gdpval_factory_proof import chat, language_lora_targets  # noqa: E402
import simulate_owner_session_legal as legal  # noqa: E402

OUT = Path("docs/runs/v265_real_legal_internalization_20260703")
CORPUS_SEED = 727272
CARVEOUTS = ["public knowledge", "prior possession", "independent development", "court order"]

TERM_PHRASES = ["a term of {m} months", "{y} years from the date of disclosure",
                "a confidentiality period of {y} years", "{m} months following receipt"]
LAW_PHRASES = ["governed by the laws of {law}", "This Agreement is subject to {law} law",
               "{law} law shall apply"]


def gen_fact(rng: random.Random) -> dict:
    return {
        "term_months": rng.choice([12, 24, 30, 36, 48, 60, 72]),
        "mutual": rng.random() < 0.7,
        "carveouts": sorted(rng.sample(CARVEOUTS, rng.choice([2, 3, 4, 4, 4]))),
        "non_compete": rng.random() < 0.25,
        "governing_law": rng.choice(["Delaware", "Delaware", "Delaware", "New York",
                                     "California", "Texas"]),
        "damages_multiplier": rng.choice([None, None, 1, 2, 3, 5]),
    }


def expected(f: dict) -> dict:
    v = []
    if f["term_months"] > 36:
        v.append("term_limit")
    if not f["mutual"]:
        v.append("mutuality")
    if set(f["carveouts"]) != set(CARVEOUTS):
        v.append("carve_outs")
    if f["non_compete"]:
        v.append("non_compete")
    if f["governing_law"] != "Delaware":
        v.append("governing_law")
    if f["damages_multiplier"] is not None and f["damages_multiplier"] > 2:
        v.append("damages_cap")
    return {"compliant": not v, "violations": sorted(v)}


def clause_text(f: dict, rng: random.Random) -> str:
    tp = rng.choice(TERM_PHRASES)
    term = tp.format(m=f["term_months"], y=f["term_months"] // 12)
    parts = [f"The {'parties' if f['mutual'] else 'receiving party'} shall keep the "
             f"Confidential Information secret for {term}."]
    if not f["mutual"]:
        parts.append("The obligations bind the receiving party only.")
    parts.append("Excluded: " + ", ".join(f["carveouts"]) + ".")
    if f["non_compete"]:
        parts.append(rng.choice([
            "Recipient shall not engage in any competing business for one year.",
            "Recipient agrees not to solicit Discloser's clients for two years."]))
    if f["damages_multiplier"] is not None:
        parts.append(f"Breach entitles the disclosing party to liquidated damages of "
                     f"{f['damages_multiplier']}x fees paid.")
    parts.append(rng.choice(LAW_PHRASES).format(law=f["governing_law"]) + ".")
    return " ".join(parts)


def worked_output(f: dict, exp: dict) -> str:
    checks = []
    checks.append(f"term: {f['term_months']} months vs 36-month limit -> "
                  f"{'FAIL' if f['term_months'] > 36 else 'ok'}")
    checks.append(f"mutuality: {'mutual, ok' if f['mutual'] else 'one-way, FAIL'}")
    checks.append(f"carve-outs: {len(f['carveouts'])}/4 -> "
                  f"{'ok' if set(f['carveouts']) == set(CARVEOUTS) else 'FAIL'}")
    checks.append(f"non-compete/solicitation: {'present, FAIL' if f['non_compete'] else 'absent, ok'}")
    checks.append(f"governing law: {f['governing_law']} -> "
                  f"{'ok' if f['governing_law'] == 'Delaware' else 'FAIL (must be Delaware)'}")
    if f["damages_multiplier"] is not None:
        checks.append(f"damages: {f['damages_multiplier']}x vs 2x cap -> "
                      f"{'FAIL' if f['damages_multiplier'] > 2 else 'ok'}")
    payload = json.dumps({"compliant": exp["compliant"], "violations": exp["violations"],
                          "rationale": "playbook rules applied"})
    return "Playbook check:\n- " + "\n- ".join(checks) + f"\n\n```json\n{payload}\n```"


def build_corpus(n: int = 350) -> list[dict]:
    rng = random.Random(CORPUS_SEED)
    out, seen = [], set()
    while len(out) < n:
        f = gen_fact(rng)
        exp = expected(f)
        text = clause_text(f, rng)
        if text in seen:
            continue
        seen.add(text)
        item = {"input": "Clause: '" + text + "'" + legal.VERDICT_INSTRUCTION,
                "ideal_output": worked_output(f, exp)}
        # VERIFY with the same scorer used at eval — only exact-correct examples train
        s = legal.score_verdict({"expected": exp}, item["ideal_output"])
        assert s["score"] == 1.0, s
        out.append(item)
    # memo exemplars satisfying the memo-guide checks (sections, citation, table)
    for i in range(40):
        f = gen_fact(rng)
        exp = expected(f)
        rows = "\n".join(f"| {r} | {'fail' if r in exp['violations'] else 'pass'} |"
                         for r in ["term_limit", "mutuality", "carve_outs", "non_compete",
                                   "governing_law", "damages_cap"])
        out.append({
            "input": ("Write the client review memo for this NDA excerpt, following the firm "
                      "memo guide: '" + clause_text(f, rng) + "'"),
            "ideal_output": (
                "## Question Presented\nIs the NDA compliant with our playbook "
                "[Contract Playbook]?\n\n## Short Answer\n"
                + ("Yes, it complies." if exp["compliant"] else
                   "No; it violates: " + ", ".join(exp["violations"]) + ".")
                + "\n\n## Analysis\n| rule | status |\n|---|---|\n" + rows
                + "\n\n## Risks\n"
                + ("None material." if exp["compliant"] else
                   "Enforceability and term exposure on the failing rules.")
                + "\n\n## Recommendation\n"
                + ("Sign as drafted." if exp["compliant"] else
                   "Counter-propose corrections to the failing rules before signing."))})
    return out


def run_eval(llm, adapter, label) -> dict:
    llm.set_adapter(adapter)
    virgin = json.loads(Path("docs/runs/v249_virgin_heldout_20260702/virgin_heldout.json"
                             ).read_text())["legal"]

    def score_set(tasks, name):
        per = {}
        for t in tasks:
            text = llm.generate(f"QUESTION: {t['prompt']}", max_new_tokens=700)
            if t["kind"] == "verdict":
                s = legal.score_verdict(t, text)["score"]
            else:
                checks = t.get("checks")
                if checks:
                    s = legal.score_memo(t, text)["score"]
                else:  # virgin memo format
                    low = text.lower()
                    cs = [tok.lower() in low for tok in t.get("required_tokens", [])]
                    cs += [any(w.lower() in low for w in t.get("conclusion_words", []))] \
                        if t.get("conclusion_words") else []
                    s = round(sum(cs) / len(cs), 3) if cs else 0.0
            per[t["id"]] = s
        return {"mean": round(sum(per.values()) / len(per), 3), "per_task": per}

    res = {"v245_frozen": score_set(legal.HELDOUT, "v245"),
           "v249_virgin": score_set(virgin, "v249")}
    print(f"{label}: v245={res['v245_frozen']['mean']} v249_virgin={res['v249_virgin']['mean']}",
          flush=True)
    return res


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    corpus = build_corpus()
    (OUT / "corpus.jsonl").write_text("\n".join(json.dumps(e) for e in corpus))
    print(f"corpus: {len(corpus)} self-generated, scorer-verified examples", flush=True)
    llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                      temperature=0.0, max_new_tokens=700))
    results = {}
    results["bare_base"] = run_eval(llm, None, "bare_base (no notes, no adapter)")
    adapter_dir = OUT / "adapter"
    if not (adapter_dir / "adapter_config.json").exists():
        llm.set_adapter(None)
        PeftTrainer(epochs=3, lr=2e-4, r=16,
                    target_modules=language_lora_targets(llm) or None, max_length=768
                    ).train([{"input": chat(llm, "QUESTION: " + e["input"]),
                              "ideal_output": e["ideal_output"]} for e in corpus],
                            adapter_dir, llm.cfg.name,
                            reuse_base=llm.clean_base(), reuse_tok=llm.tokenizer)
        print("trained", flush=True)
    results["bare_adapter"] = run_eval(llm, str(adapter_dir), "bare_adapter (weights only)")
    results["reference"] = {"sonnet_prompt_only_v249": 0.500,
                            "sonnet_prompt_only_v245": 0.590,
                            "ours_with_notes_and_loop_v249": 1.000}
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
