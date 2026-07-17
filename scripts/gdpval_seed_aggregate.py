"""Aggregate a multi-seed generalization study (backlog #5): is the +0.06 weights-only transfer a
real effect or within noise? Reads the per-seed *_judged.json files, reports mean ± std (and a
simple CI) for held-out and control deltas, and applies the decision rule:

  REAL  ⟺  held-out mean − control mean  >  combined noise (pooled std)

i.e. the effect must clear the noise floor the control itself reveals. Prints + writes a summary.

Run: PYTHONPATH=src .venv/bin/python scripts/gdpval_seed_aggregate.py '/tmp/generalize_lawyers_*_judged.json'
"""
import glob
import json
import sys
from pathlib import Path


def stats(xs):
    n = len(xs)
    if n == 0:
        return None
    m = sum(xs) / n
    var = sum((x - m) ** 2 for x in xs) / (n - 1) if n > 1 else 0.0
    sd = var ** 0.5
    ci = 1.96 * sd / (n ** 0.5) if n > 1 else 0.0   # ~95% CI half-width (normal approx)
    return {"n": n, "mean": m, "sd": sd, "ci95": ci}


def main():
    pat = sys.argv[1] if len(sys.argv) > 1 else "/tmp/generalize_*_seed*_judged.json"
    files = sorted(glob.glob(pat))
    if not files:
        sys.exit(f"no judged seed files matching {pat}")
    gen, ctrl, rows = [], [], []
    for f in files:
        d = json.load(open(f))
        if d.get("mean_gen") is not None:
            gen.append(d["mean_gen"])
        if d.get("mean_ctrl") is not None:
            ctrl.append(d["mean_ctrl"])
        rows.append((Path(f).name, d.get("mean_gen"), d.get("mean_ctrl")))

    sg, sc = stats(gen), stats(ctrl)
    print(f"=== seed study: {len(files)} seeds ===")
    for name, g, c in rows:
        print(f"  {name:50}  held-out Δ={g:+.3f}  control Δ={c if c is None else f'{c:+.3f}'}")
    print("-" * 70)
    print(f"HELD-OUT (weights-only b-a):  mean {sg['mean']:+.3f}  sd {sg['sd']:.3f}  95%CI ±{sg['ci95']:.3f}  (n={sg['n']})")
    if sc:
        print(f"CONTROL  (unrelated occ b-a): mean {sc['mean']:+.3f}  sd {sc['sd']:.3f}  95%CI ±{sc['ci95']:.3f}  (n={sc['n']})")

    verdict = "INCONCLUSIVE"
    if sg and sc:
        diff = sg["mean"] - sc["mean"]
        pooled = (sg["sd"] ** 2 + sc["sd"] ** 2) ** 0.5
        # REAL only if the held-out effect clears the control mean by more than the pooled noise,
        # AND the held-out 95% CI does not include 0.
        clears_noise = diff > pooled
        ci_excludes_zero = (sg["mean"] - sg["ci95"]) > 0
        verdict = "REAL (clears noise + CI excludes 0)" if (clears_noise and ci_excludes_zero) else \
                  "WITHIN NOISE (not established)"
        print("-" * 70)
        print(f"effect (held-out − control) = {diff:+.3f}  vs pooled noise {pooled:.3f}  "
              f"→ clears noise: {clears_noise}")
        print(f"held-out 95% CI excludes 0: {ci_excludes_zero}")
        print(f"VERDICT: {verdict}")

    Path("docs/seed_study.md").write_text(
        "# Generalization seed study (backlog #5)\n\n"
        f"{len(files)} seeds. Held-out weights-only Δ(b−a) vs control Δ.\n\n"
        f"- **Held-out:** mean {sg['mean']:+.3f} ± sd {sg['sd']:.3f} (95% CI ±{sg['ci95']:.3f}), n={sg['n']}\n"
        + (f"- **Control:** mean {sc['mean']:+.3f} ± sd {sc['sd']:.3f}, n={sc['n']}\n" if sc else "")
        + f"\n**Verdict: {verdict}.** The single-run +0.06 is only a real effect if it clears the "
          "control's noise band and its CI excludes 0 across seeds.\n\n"
        + "Per-seed:\n\n| seed file | held-out Δ | control Δ |\n|---|---:|---:|\n"
        + "\n".join(f"| {n} | {g:+.3f} | {'' if c is None else f'{c:+.3f}'} |" for n, g, c in rows)
        + "\n")
    print("\nwrote docs/seed_study.md")


if __name__ == "__main__":
    main()
