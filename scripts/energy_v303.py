"""v303: per-task ENERGY and DOLLAR measurement for the cognitive core.

Protocol (docs/runs/v303_energy_20260707/):
  1. In another terminal (needs sudo), start Apple's power sampler:
       sudo powermetrics --samplers cpu_power -i 200 -o /tmp/powermetrics_v303.log &
  2. Run this orchestrator. It quiesces, records an idle baseline window, then
     drives phases while timestamping each one:
       idle (60s) -> mps_asks (8 frozen legal tasks x 3) -> mps_train (one
       v301-style gated cycle) -> [--runtime cpu: llamacpp asks instead]
  3. It parses the powermetrics log, integrates Combined Power over each phase,
     subtracts the idle baseline, and reports Wh/task (marginal AND total),
     EUR/task at a parameterized tariff, alongside the pinned frontier dollars.

Honesty notes baked in: package power excludes display + PSU losses (~10%);
tariff is a parameter, not a measurement; frontier ENERGY is never ours to
measure — dollars are exact (API billing), energy cited from literature only.

  .venv/bin/python scripts/energy_v303.py --runtime mps
  .venv/bin/python scripts/energy_v303.py --runtime cpu   (llamacpp Q4)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

OUT = ROOT / "docs/runs/v303_energy_20260707"
LOG = "/tmp/powermetrics_v303.log"
REPS = 3


# ---------------------------------------------------------------- log parsing
_TS = re.compile(r"\*\*\* Sampled system activity \((.+?)\) \(")
_COMBINED = re.compile(r"Combined Power \(CPU \+ GPU \+ ANE\): (\d+) mW")
_CPU_ONLY = re.compile(r"^CPU Power: (\d+) mW", re.M)


def parse_powermetrics(path: str) -> list[tuple[float, float]]:
    """-> [(unix_ts, watts)] per sample block. Prefers the Combined line; falls
    back to CPU Power if the sampler emitted only that."""
    text = Path(path).read_text(errors="replace")
    out = []
    blocks = text.split("*** Sampled system activity")
    for b in blocks[1:]:
        m_ts = re.match(r" \((.+?)\) \(", b)
        if not m_ts:
            continue
        try:
            ts = datetime.strptime(m_ts.group(1).strip(), "%a %b %d %H:%M:%S %Y %z").timestamp()
        except ValueError:
            try:
                ts = datetime.strptime(m_ts.group(1).strip(), "%a %b %d %H:%M:%S %Y").timestamp()
            except ValueError:
                continue
        m_p = _COMBINED.search(b) or _CPU_ONLY.search(b)
        if m_p:
            out.append((ts, int(m_p.group(1)) / 1000.0))
    return out


def integrate_wh(samples: list[tuple[float, float]], t0: float, t1: float) -> tuple[float, float]:
    """-> (energy_Wh, mean_W) over [t0, t1] by trapezoid on the sample series."""
    sel = [(t, w) for t, w in samples if t0 <= t <= t1]
    if len(sel) < 2:
        return 0.0, 0.0
    joules = 0.0
    for (ta, wa), (tb, wb) in zip(sel, sel[1:]):
        joules += (wa + wb) / 2 * (tb - ta)
    dur = sel[-1][0] - sel[0][0]
    return joules / 3600.0, (joules / dur if dur else 0.0)


# ------------------------------------------------------------------ the phases
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", choices=["mps", "cpu"], default="mps")
    ap.add_argument("--log", default=LOG)
    ap.add_argument("--eur-per-kwh", type=float, default=0.20)
    ap.add_argument("--skip-train", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if not Path(args.log).exists():
        raise SystemExit(f"power log {args.log} not found — start powermetrics first "
                         f"(see module docstring)")

    import head2head_v282 as h2h
    import simulate_owner_session_legal as legal
    from learning_core.config import AdapterConfig, EmbeddingConfig, ModelConfig, Settings
    from learning_core.engine import Engine

    model = (ModelConfig(runtime="transformers", name="google/gemma-4-E4B-it",
                         device="mps", temperature=0.0, max_new_tokens=800)
             if args.runtime == "mps" else
             ModelConfig(runtime="llamacpp", name="google/gemma-4-E4B-it-qat-q4_0-gguf",
                         device="cpu", temperature=0.0, max_new_tokens=800))
    d = tempfile.mkdtemp()
    e = Engine(Settings(db_path=f"{d}/energy.db", model=model,
                        embedding=EmbeddingConfig(runtime="stub", dim=64),
                        adapter=AdapterConfig(registry_dir=f"{d}/a")))
    pid = e.db.create_domain_pack("energy-v303", "legal", "")
    for doc in (legal.CONTRACT_PLAYBOOK, legal.MEMO_GUIDE, legal.STATUTE_CARD):
        e.learn(pid, [{"text": doc}], auto_train=False)
    tasks = h2h.build_legal_tasks()
    phases: dict[str, dict] = {}

    def phase(name, fn):
        print(f"--- phase {name}", flush=True)
        t0 = time.time()
        n = fn()
        phases[name] = {"t0": t0, "t1": time.time(), "n": n}
        print(f"    {phases[name]['t1']-t0:.0f}s, n={n}", flush=True)

    phase("idle", lambda: (time.sleep(60), 0)[1])
    def do_asks():
        n = 0
        for _ in range(REPS):
            for t in tasks:
                e.ask(t["prompt"], domain_pack_id=pid)
                n += 1
        return n
    phase(f"{args.runtime}_asks", do_asks)
    if args.runtime == "mps" and not args.skip_train:
        FACTS = [("What is the glimbork fee?", "The glimbork fee is 42 euros"),
                 ("What is the vartek deadline?", "The vartek deadline is the 9th"),
                 ("Who approves snerl refunds?", "Only Marta approves snerl refunds")]
        for q, a in FACTS:
            for i in range(8):
                e.db.conn.execute(
                    "INSERT INTO adapter_training_example(domain_pack_id, input, "
                    "ideal_output, approved_by) VALUES (?,?,?,'user')",
                    (pid, f"({i}) {q}", f"{a} — that is what I have learned."))
        e.db.conn.commit()
        phase("mps_train", lambda: (e.controller.train_and_gate(pid), 24)[1])
    phase("idle2", lambda: (time.sleep(45), 0)[1])

    # ------------------------------------------------------------- integration
    samples = parse_powermetrics(args.log)
    print(f"power samples parsed: {len(samples)}")
    idle_w = ((integrate_wh(samples, phases["idle"]["t0"], phases["idle"]["t1"])[1]
               + integrate_wh(samples, phases["idle2"]["t0"], phases["idle2"]["t1"])[1]) / 2)
    report = {"runtime": args.runtime, "idle_watts": round(idle_w, 2),
              "eur_per_kwh": args.eur_per_kwh, "phases": {}}
    for name, ph in phases.items():
        if name.startswith("idle"):
            continue
        wh, mean_w = integrate_wh(samples, ph["t0"], ph["t1"])
        dur = ph["t1"] - ph["t0"]
        marginal_wh = wh - idle_w * dur / 3600.0
        per = {"n": ph["n"], "duration_s": round(dur, 1),
               "mean_watts": round(mean_w, 2),
               "total_wh": round(wh, 3), "marginal_wh": round(marginal_wh, 3),
               "total_wh_per_task": round(wh / ph["n"], 4) if ph["n"] else None,
               "marginal_wh_per_task": round(marginal_wh / ph["n"], 4) if ph["n"] else None,
               "marginal_eur_per_task": round(marginal_wh / ph["n"] / 1000
                                              * args.eur_per_kwh, 6) if ph["n"] else None}
        report["phases"][name] = per
        print(f"{name}: {json.dumps(per)}")
    report["frontier_reference"] = {
        "dollars": "exact from API billing (v283: $0.054 for the paired suite)",
        "energy": "not measurable by us — literature estimates only (~0.3-3 Wh/query, "
                  "wide error bars), never presented as our measurement"}
    out_file = OUT / f"energy_{args.runtime}.json"
    out_file.write_text(json.dumps(report, indent=1))
    print(f"\nwritten {out_file}")


if __name__ == "__main__":
    main()
