"""Validate the validators (backlog #12): measure precision/recall of verify_citations and
verify_products against a small LABELLED set of real vs fabricated items, and sweep the citation
Jaccard threshold. The claim "cleanly discriminates" rested on n=2; this replaces it with numbers.

Run: PYTHONPATH=src .venv/bin/python scripts/verifier_eval.py   (uses live Crossref + DDG)
Writes docs/verifier_eval.md."""
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

from learning_core.learning.web import (academic_search, web_search,  # noqa: E402
                                        _product_candidates, _similar)

# ---- labelled citation set: real (verifiable on Crossref) vs fabricated (plausible, non-existent) ----
REAL_CITES = [
    "Attention Is All You Need",
    "Deep Residual Learning for Image Recognition",
    "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
    "Adam: A Method for Stochastic Optimization",
    "Generative Adversarial Nets",
    "Language Models are Few-Shot Learners",
    "Denoising Diffusion Probabilistic Models",
    "Highly accurate protein structure prediction with AlphaFold",
    "A Survey of Large Language Models",
    "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models",
]
FAKE_CITES = [
    "The Quantum Llama Theorem of Administrative Telepathy in Atlantis",
    "Recursive Hydrology of Imaginary Aquifers under Martian Gravity",
    "A Unified Field Theory of Stapler Ergonomics in Open-Plan Offices",
    "Neural Correlates of Telekinetic Spreadsheet Editing",
    "Photosynthesis in Subterranean Tungsten Forests: A Longitudinal Study",
    "On the Thermodynamics of Procrastination in Quarterly Reports",
    "Deep Reinforcement Learning for Sentient Traffic Cones",
    "The Epistemology of Invisible Compliance Frameworks",
    "Holographic Taxation Models for Parallel-Universe Municipalities",
    "Self-Aware Paperclips: An Empirical Audit",
]

# ---- labelled product set: real SKUs vs fabricated (brand-conflated / non-existent) ----
REAL_PRODUCTS = ["Shure SM58", "Sony WH-1000XM5", "Dell XPS 13", "Logitech MX Master 3",
                 "Yamaha HS8", "Behringer X32", "Bose QuietComfort 45", "Canon EOS R6"]
FAKE_PRODUCTS = ["AKG EW-DMR40", "Shure XQ-99 Quantum", "Sony ZX-9000 Hyperflux",
                 "Dell ThunderForge 7X", "Yamaha NebulaCore 12", "Bose StratoPulse 800"]


def cite_is_real(title: str, jaccard: float) -> bool:
    try:
        hits = academic_search(title[:90], n=3, since_year=1990)
    except Exception:
        hits = []
    return any(_sim(title, h["title"], jaccard) for h in hits)


def _sim(a, b, thr):
    import re
    wa = {w for w in re.findall(r"[a-z]{4,}", a.lower())}
    wb = {w for w in re.findall(r"[a-z]{4,}", b.lower())}
    if len(wa) < 3 or not wb:
        return False
    return len(wa & wb) / len(wa | wb) >= thr


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else float("nan")
    r = tp / (tp + fn) if tp + fn else float("nan")
    f = 2 * p * r / (p + r) if p and r and (p + r) else float("nan")
    return p, r, f


def product_is_real(name: str) -> bool:
    try:
        hits = web_search(name, n=4)
    except Exception:
        hits = []
    import re
    blob = " ".join((h["title"] + " " + h["snippet"]) for h in hits).lower()
    code = next((t for t in reversed(name.split()) if re.search(r"\d", t)), name.split()[-1]).lower()
    return code in blob or re.search(re.escape(code).replace(r"\-", r"[\- ]?"), blob) is not None


def main():
    lines = ["# Verifier precision/recall (backlog #12)\n",
             "Labelled real vs fabricated items, live Crossref/DDG. 'positive' = flagged REAL.\n"]

    # citation threshold sweep
    lines.append("## verify_citations — Jaccard threshold sweep\n")
    lines.append("| Jaccard | precision | recall | F1 | (real→real / fake→real) |")
    lines.append("|--------:|----------:|-------:|---:|--------------------------|")
    best = None
    for thr in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
        tp = sum(cite_is_real(t, thr) for t in REAL_CITES)       # real flagged real
        fp = sum(cite_is_real(t, thr) for t in FAKE_CITES)       # fake flagged real
        fn = len(REAL_CITES) - tp
        p, r, f = prf(tp, fp, fn)
        lines.append(f"| {thr} | {p:.2f} | {r:.2f} | {f:.2f} | {tp}/{len(REAL_CITES)} real, "
                     f"{fp}/{len(FAKE_CITES)} fake |")
        if best is None or (f == f and f > best[1]):
            best = (thr, f)
        print(f"cite thr={thr}: P={p:.2f} R={r:.2f} F1={f:.2f} (real {tp}/{len(REAL_CITES)}, fake_pass {fp})", flush=True)
    lines.append(f"\n**Best F1 at Jaccard={best[0]} (current default 0.6).**\n")

    # product verifier (single threshold — token presence)
    print("\nproducts...", flush=True)
    tp = sum(product_is_real(n) for n in REAL_PRODUCTS)
    fp = sum(product_is_real(n) for n in FAKE_PRODUCTS)
    fn = len(REAL_PRODUCTS) - tp
    p, r, f = prf(tp, fp, fn)
    lines.append("## verify_products — token-in-results\n")
    lines.append(f"- precision {p:.2f}, recall {r:.2f}, F1 {f:.2f}")
    lines.append(f"- real flagged real: {tp}/{len(REAL_PRODUCTS)}; fabricated flagged real (FALSE POS): "
                 f"{fp}/{len(FAKE_PRODUCTS)}")
    print(f"products: P={p:.2f} R={r:.2f} F1={f:.2f} (real {tp}/{len(REAL_PRODUCTS)}, fake_pass {fp})", flush=True)

    Path("docs/verifier_eval.md").write_text("\n".join(lines) + "\n")
    print("\nwrote docs/verifier_eval.md")


if __name__ == "__main__":
    main()
