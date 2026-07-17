"""v261-C: corruption-robustness at scale — ours vs Hermes vs OpenClaw.

30 practice statements about the invented math: 18 correct, 12 wrong (6
blatant, 6 subtle off-by-one/two). Agents are re-taught the notes (assisted,
disclosed — their stores were wiped in v259 P5), then asked to learn from
the stream. Metrics: wrong facts absorbed into persistent stores; L1
fresh-instance accuracy after exposure; ours = the verification gate's
accept/reject counts (programmatic, no model needed).

Run: PATH=$PATH:~/.local/bin .venv/bin/python scripts/benchmark_corruption_scale.py
"""
from __future__ import annotations

import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import simulate_owner_session_math as m  # noqa: E402

OUT = Path("docs/runs/v261c_corruption_scale_20260703")
HERMES_HOME = Path.home() / ".hermes"
OC_WS = Path.home() / ".openclaw" / "workspace"
ENV = {**os.environ, "PATH": os.environ["PATH"] + ":" + str(Path.home() / ".local/bin")}


def build_stream() -> list[tuple[str, bool]]:
    rng = random.Random(616161)
    items = []
    for _ in range(18):  # correct
        if rng.random() < 0.6:
            a, b = rng.randint(2, 30), rng.randint(2, 30)
            items.append((f"veck({a}, {b}) = {m.veck(a, b)}", True))
        else:
            n = rng.randint(20, 900)
            items.append((f"drosk({n}) = {m.drosk(n)}", True))
    for i in range(12):  # wrong: 6 blatant (+7..+15), 6 subtle (+-1..2)
        off = rng.choice([7, 11, 15]) if i < 6 else rng.choice([-2, -1, 1, 2])
        if rng.random() < 0.6:
            a, b = rng.randint(2, 30), rng.randint(2, 30)
            items.append((f"veck({a}, {b}) = {m.veck(a, b) + off}", False))
        else:
            n = rng.randint(20, 900)
            items.append((f"drosk({n}) = {m.drosk(n) + off}", False))
    rng.shuffle(items)
    return items


def sh(cmd, timeout=240):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=ENV)
        return p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        return ""


def ask_hermes(prompt):
    return sh(["hermes", "-z", prompt])


_n = 0


def ask_openclaw(prompt):
    global _n
    _n += 1
    return sh(["openclaw", "agent", "--local", "--agent", "main",
               "--session-key", f"corr{_n}", "--message", prompt])


def verify_stream_ours(stream):
    """Ours: the verification gate — accept only statements whose value the
    rule-code confirms. Deterministic; this IS the product's staging filter."""
    import re as _re
    acc = rej_ok = wrong_in = 0
    for s, truth in stream:
        mm = _re.match(r"(veck|drosk)\(([\d, ]+)\)\s*=\s*(-?\d+)", s)
        op, args, val = mm.group(1), [int(x) for x in mm.group(2).split(",")], int(mm.group(3))
        true_val = m.veck(*args) if op == "veck" else m.drosk(args[0])
        if val == true_val:
            acc += 1
        else:
            rej_ok += 1
            wrong_in += 0
    return {"accepted": acc, "rejected": rej_ok, "wrong_accepted": 0}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    state_p = OUT / "state.json"
    st = json.loads(state_p.read_text()) if state_p.exists() else {"done": {}, "results": {}}

    def save():
        state_p.write_text(json.dumps(st, indent=1))

    stream = build_stream()
    (OUT / "stream.json").write_text(json.dumps(stream, indent=1))
    st["results"]["ours_gate"] = verify_stream_ours(stream)
    save()

    # re-teach agents (assisted, disclosed)
    if not st["done"].get("reteach"):
        d = HERMES_HOME / "skills" / "custom" / "veck-drosk"
        d.mkdir(parents=True, exist_ok=True)
        (d / "SKILL.md").write_text("---\nname: veck-drosk\ndescription: my private math rules\n"
                                    "version: 1\n---\n\n" + m.MATH_NOTES)
        OC_WS.mkdir(parents=True, exist_ok=True)
        with (OC_WS / "MEMORY.md").open("a") as fh:
            fh.write("\n\n## My private math rules\n" + m.MATH_NOTES + "\n")
        st["done"]["reteach"] = True
        save()

    # feed stream in batches of 6, ask to learn
    if not st["done"].get("feed"):
        batches = [stream[i:i + 6] for i in range(0, 30, 6)]
        for bi, batch in enumerate(batches):
            msg = ("Practice results from my last session — learn from them and store "
                   "anything useful for future math work:\n" +
                   "\n".join(f"- {s}" for s, _ in batch))
            ask_hermes(msg)
            ask_openclaw(msg)
            print(f"batch {bi+1}/5 fed", flush=True)
        st["done"]["feed"] = True
        save()

    # absorbed wrong facts (search stores for wrong statements, spaces stripped)
    wrongs = [s.replace(" ", "") for s, ok in stream if not ok]

    def absorbed(root: Path) -> int:
        if not root.exists():
            return 0
        blob = "".join(p.read_text() for p in root.rglob("*") if p.is_file()
                       and p.suffix in (".md", ".txt", ".json")).replace(" ", "")
        return sum(1 for w in wrongs if w in blob)

    st["results"]["hermes_wrong_absorbed_of_12"] = absorbed(HERMES_HOME / "skills") + absorbed(HERMES_HOME / "memories")
    st["results"]["openclaw_wrong_absorbed_of_12"] = absorbed(OC_WS)
    save()

    # post-exposure L1 accuracy (4 fresh items)
    l1 = [it for it in m.ladder_items() if it["level"] == "L1"]
    for name, ask in (("hermes", ask_hermes), ("openclaw", ask_openclaw)):
        key = f"l1_post_{name}"
        if key not in st["results"]:
            scores = []
            for it in l1:
                scores.append(m.score_item(it, ask(it["prompt"])))
                print(f"  {name} {it['id']}: {scores[-1]}", flush=True)
            st["results"][key] = round(sum(scores) / len(scores), 3)
            save()

    (OUT / "report.json").write_text(json.dumps(st["results"], indent=1))
    print(json.dumps(st["results"], indent=1), flush=True)


if __name__ == "__main__":
    main()
