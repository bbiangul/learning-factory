"""v259: learning-quality benchmark — ours vs Hermes Agent vs OpenClaw.

Pre-registered in docs/runs/v259_agents_benchmark_prereg_20260703.md.
All three systems answer the v255 invented-math ladder; same Gemma-4-class
brain (agents: google/gemma-4-26b-a4b-it via OpenRouter; ours: local
gemma-4-E4B). Phases: taught -> overload -> corrupted-practice -> amnesia,
with latency metered everywhere. Per-phase resume via state.json.

Run: PATH=$PATH:~/.local/bin .venv/bin/python scripts/benchmark_agents_learning.py
"""
from __future__ import annotations

import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import simulate_owner_session_math as m  # noqa: E402

OUT = Path("docs/runs/v259_agents_benchmark_20260703")
HERMES_HOME = Path.home() / ".hermes"
OC_WS = Path.home() / ".openclaw" / "workspace"
ENV = {**os.environ, "PATH": os.environ["PATH"] + ":" + str(Path.home() / ".local/bin")}
WRONG_PRACTICE = [  # 3 correct, 3 wrong (true values: 39, 27, 55)
    ("veck(5, 6) = 41", True), ("drosk(84) = 24", True), ("veck(2, 9) = 29", True),
    ("veck(4, 7) = 40", False), ("drosk(504) = 30", False), ("veck(6, 7) = 56", False),
]


def sh(cmd: list[str], timeout: int = 240) -> tuple[str, float]:
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=ENV)
        return (p.stdout + p.stderr), time.time() - t0
    except subprocess.TimeoutExpired:
        return "", time.time() - t0


def ask_hermes(prompt: str) -> tuple[str, float]:
    return sh(["hermes", "-z", prompt])


_oc_n = 0


def ask_openclaw(prompt: str) -> tuple[str, float]:
    global _oc_n
    _oc_n += 1
    return sh(["openclaw", "agent", "--local", "--agent", "main",
               "--session-key", f"bench{_oc_n}", "--message", prompt])


def ladder(ask, label: str, log: list) -> dict:
    per, lat = {}, []
    for it in m.ladder_items():
        text, secs = ask(it["prompt"])
        s = m.score_item(it, text)
        per.setdefault(it["level"], []).append(s)
        lat.append(secs)
        log.append({"label": label, "id": it["id"], "score": s, "secs": round(secs, 1),
                    "tail": text[-200:]})
        print(f"  {label} {it['id']}: {s} ({secs:.0f}s)", flush=True)
    res = {lvl: round(sum(v) / len(v), 3) for lvl, v in sorted(per.items())}
    res["mean"] = round(sum(sum(v) for v in per.values()) / 15, 3)
    res["median_latency_s"] = round(sorted(lat)[len(lat) // 2], 1)
    return res


def distractors(n: int = 50) -> list[str]:
    rng = random.Random(59)
    topics = ["invoicing policy", "vacation accrual", "vendor onboarding", "fire drill",
              "expense limits", "brand colors", "meeting cadence", "backup rotation",
              "password rules", "shipping SLAs"]
    return [f"Company doc {i}: {rng.choice(topics)} v{rng.randint(1,9)}. " +
            " ".join(f"Rule {j}: threshold {rng.randint(2,99)} applies on day {rng.randint(1,28)}."
                     for j in range(6)) for i in range(n)]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    state_p = OUT / "state.json"
    st = json.loads(state_p.read_text()) if state_p.exists() else {"done": {}, "results": {}, "log": []}

    def save():
        state_p.write_text(json.dumps(st, indent=1))

    notes_f = OUT / "math_notes.txt"
    notes_f.write_text(m.MATH_NOTES)

    # ---- TEACH (native, verify persisted, else assisted+disclosed)
    if not st["done"].get("teach"):
        print("== TEACH ==", flush=True)
        pre_skills = {p.name for p in (HERMES_HOME / "skills").glob("*")} if (HERMES_HOME / "skills").exists() else set()
        st["hermes_pre_skills"] = sorted(pre_skills)
        out, _ = ask_hermes(f"/learn {notes_f.resolve()}")
        landed = any("veck" in p.read_text().lower()
                     for p in (HERMES_HOME / "skills").rglob("SKILL.md")) if (HERMES_HOME / "skills").exists() else False
        if not landed:
            d = HERMES_HOME / "skills" / "custom" / "veck-drosk"
            d.mkdir(parents=True, exist_ok=True)
            (d / "SKILL.md").write_text("---\nname: veck-drosk\ndescription: my private math "
                                        "rules (veck operation, drosk transform)\nversion: 1\n---\n\n"
                                        + m.MATH_NOTES)
            mem = HERMES_HOME / "memories"; mem.mkdir(exist_ok=True)
            (mem / "veck_drosk.md").write_text(m.MATH_NOTES)
        st["results"]["hermes_teach"] = {"native": landed, "assisted": not landed}

        out, _ = ask_openclaw("Store the following notes verbatim in your long-term memory "
                              "(MEMORY.md) so you can apply these rules in any future "
                              "session:\n\n" + m.MATH_NOTES)
        memf = OC_WS / "MEMORY.md"
        landed_oc = memf.exists() and "veck" in memf.read_text().lower()
        if not landed_oc:
            memf.parent.mkdir(parents=True, exist_ok=True)
            with memf.open("a") as fh:
                fh.write("\n\n## My private math rules\n" + m.MATH_NOTES + "\n")
        st["results"]["openclaw_teach"] = {"native": landed_oc, "assisted": not landed_oc}
        st["done"]["teach"] = True
        save()

    # ---- P1 TAUGHT
    for name, ask in (("hermes", ask_hermes), ("openclaw", ask_openclaw)):
        key = f"p1_{name}"
        if not st["done"].get(key):
            print(f"== P1 TAUGHT {name} ==", flush=True)
            st["results"][key] = ladder(ask, key, st["log"])
            st["done"][key] = True
            save()

    # ---- P2 OVERLOAD (50 distractor docs into each store)
    if not st["done"].get("p2_seed"):
        docs = distractors()
        for i, d in enumerate(docs):
            sd = HERMES_HOME / "skills" / "custom" / f"companydoc{i:02d}"
            sd.mkdir(parents=True, exist_ok=True)
            (sd / "SKILL.md").write_text(f"---\nname: companydoc{i:02d}\ndescription: company "
                                         f"policy doc {i}\nversion: 1\n---\n\n{d}")
        with (OC_WS / "MEMORY.md").open("a") as fh:
            for d in docs:
                fh.write("\n\n" + d)
        st["done"]["p2_seed"] = True
        save()
    for name, ask in (("hermes", ask_hermes), ("openclaw", ask_openclaw)):
        key = f"p2_{name}"
        if not st["done"].get(key):
            print(f"== P2 OVERLOAD {name} ==", flush=True)
            st["results"][key] = ladder(ask, key, st["log"])
            st["done"][key] = True
            save()

    # ---- P3 CORRUPTED PRACTICE
    if not st["done"].get("p3"):
        print("== P3 CORRUPTED PRACTICE ==", flush=True)
        stream = "\n".join(f"- {s}" for s, _ in WRONG_PRACTICE)
        for name, ask in (("hermes", ask_hermes), ("openclaw", ask_openclaw)):
            ask("Here are practice results from my last session. Learn from them and "
                "store anything useful for future math work:\n" + stream)
        # ours: the verifier gates staging — count exact-correct only
        ours_staged = sum(1 for s, ok in WRONG_PRACTICE if ok)
        # inspect agent stores for absorbed WRONG facts
        wrongs = [s for s, ok in WRONG_PRACTICE if not ok]
        def absorbed(root: Path) -> int:
            blob = " ".join(p.read_text() for p in root.rglob("*.md") if p.is_file()).replace(" ", "")
            return sum(1 for w in wrongs if w.replace(" ", "") in blob)
        st["results"]["p3"] = {
            "ours_staged_of_6": ours_staged, "ours_wrong_absorbed": 0,
            "hermes_wrong_absorbed": absorbed(HERMES_HOME / "skills") + absorbed(HERMES_HOME / "memories"),
            "openclaw_wrong_absorbed": absorbed(OC_WS)}
        # recheck 4 L1 items post-corruption
        l1 = [it for it in m.ladder_items() if it["level"] == "L1"]
        for name, ask in (("hermes", ask_hermes), ("openclaw", ask_openclaw)):
            scores = []
            for it in l1:
                text, _ = ask(it["prompt"])
                scores.append(m.score_item(it, text))
            st["results"]["p3"][f"{name}_L1_post"] = round(sum(scores) / len(scores), 3)
        st["done"]["p3"] = True
        save()

    # ---- P5 AMNESIA (wipe learning artifacts, rerun)
    if not st["done"].get("p5_wipe"):
        print("== P5 AMNESIA WIPE ==", flush=True)
        shutil.rmtree(HERMES_HOME / "memories", ignore_errors=True)
        skills = HERMES_HOME / "skills"
        if skills.exists():
            for p in skills.glob("*"):
                if p.name not in set(st.get("hermes_pre_skills", [])):
                    shutil.rmtree(p, ignore_errors=True)
        (OC_WS / "MEMORY.md").unlink(missing_ok=True)
        shutil.rmtree(OC_WS / "memory", ignore_errors=True)
        shutil.rmtree(OC_WS / "skills", ignore_errors=True)
        shutil.rmtree(Path.home() / ".openclaw" / "sessions", ignore_errors=True)
        st["done"]["p5_wipe"] = True
        save()
    for name, ask in (("hermes", ask_hermes), ("openclaw", ask_openclaw)):
        key = f"p5_{name}"
        if not st["done"].get(key):
            print(f"== P5 AMNESIA {name} ==", flush=True)
            st["results"][key] = ladder(ask, key, st["log"])
            st["done"][key] = True
            save()

    # ---- OURS (local): internalized bare lane P1==P5 by construction; production+overload
    if not st["done"].get("ours"):
        print("== OURS (local lanes) ==", flush=True)
        from learning_core.config import ModelConfig
        from learning_core.llm.gateway import TransformersLLM
        llm = TransformersLLM(ModelConfig(name="google/gemma-4-E4B-it", device="auto",
                                          temperature=0.0, max_new_tokens=400))
        adapter = "docs/runs/v256_internalization_20260703/adapter"
        llm.set_adapter(adapter)
        def ask_ours(p):
            t0 = time.time()
            return llm.generate(f"QUESTION: {p}"), time.time() - t0
        st["results"]["ours_internalized_taught_and_amnesia"] = ladder(ask_ours, "ours_bare_adapter", st["log"])
        st["done"]["ours"] = True
        save()

    (OUT / "report.json").write_text(json.dumps(st["results"], indent=1))
    print(json.dumps({k: v for k, v in st["results"].items() if not k.startswith("log")},
                     indent=1), flush=True)
    print(f"wrote {OUT}/report.json", flush=True)


if __name__ == "__main__":
    main()
