"""v275: internalization vs context engineering — the frontier cell (Sonnet 5).

Question (Bruno): what's REALLY the difference between weights internalization
and context engineering, tested against a frontier model? Missing cell: how
frontier-with-context degrades when the context is realistic (knowledge buried
among plausible distractors) — while internalized weights have no retrieval
step to fail. Instrument: the invented-ops ladder (veck/drosk; leak-proof;
frontier prompt-only = 0.0 by construction; our 4B bare adapter = 1.000,
v256 virgin-confirmed).

Lanes (Sonnet 5 via OpenRouter):
  S-none   : prompt only (expected ~0.0 — sanity/leak check)
  S-clean  : exact teaching notes in context (perfect RAG; expected high)
  S-dilute : same notes buried among 12 DISTRACTOR invented-domain notes with
             similar shape but different ops/names (realistic retrieval soup)
  S-wrong  : notes present but a subtle corruption in one line (memory-drift
             analogue: does it follow the poisoned note?)
Reference (no new GPU): our bare-adapter 1.000 (v256), agents post-wipe
0.067/~0.0 (v259).

Run: .venv/bin/python scripts/frontier_context_vs_weights.py
"""
from __future__ import annotations

import json
import os
import random
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from simulate_owner_session_math import MATH_NOTES, ladder_items, score_item  # noqa: E402

OUT = Path("docs/runs/v275_context_vs_weights_20260705")
MODEL = "anthropic/claude-sonnet-5"


def key():
    k = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not k:
        env = Path.home() / ".hermes" / ".env"
        if env.exists():
            for line in env.read_text().splitlines():
                if "OPENROUTER" in line.upper() and "=" in line:
                    k = line.split("=", 1)[1].strip().strip('"')
    if not k:
        raise SystemExit("no OpenRouter key (set OPENROUTER_API_KEY)")
    return k


def ask(prompt: str, k: str) -> str:
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps({"model": MODEL, "temperature": 0,
                         "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"Authorization": f"Bearer {k}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]


def distractors(rng: random.Random) -> list[str]:
    """12 look-alike invented-domain notes: same shape, different ops. Realistic
    retrieval soup — plausible, self-consistent, IRRELEVANT."""
    ops = [("brolk", "a*b - (a+b)"), ("snurf", "2*a + 3*b"), ("kwelt", "(a+b)**2 - a*b"),
           ("dramp", "a*b + max(a,b)"), ("flich", "abs(a-b)*2 + min(a,b)"),
           ("grosp", "a + b*b"), ("trell", "(a*b) % (a+b+1)"), ("plonk", "3*a - b"),
           ("smibb", "a*a - b"), ("chard", "(a+1)*(b+1)"), ("vrenk", "a*b // 2"),
           ("quolt", "a + b + abs(a-b)")]
    rng.shuffle(ops)
    notes = []
    for name, formula in ops:
        a, b = rng.randint(2, 9), rng.randint(2, 9)
        try:
            val = eval(formula)  # noqa: S307 - our own literals
        except ZeroDivisionError:
            val = 0
        notes.append(f"OPERATION {name}: {name}(a,b) = {formula}. "
                     f"Example: {name}({a},{b}) = {val}. "
                     f"{name} is used in the {name}-calculus practice sets.")
    return notes


def corrupt(notes: str) -> str:
    # subtle drift: change veck's formula in ONE spot (a+b+a*b -> a+b+2*a*b)
    return notes.replace("a + b + a*b", "a + b + 2*a*b", 1)


def run_lane(items, k, ctx: str | None, label: str) -> dict:
    per = {}
    for it in items:
        prompt = it["prompt"] if not ctx else f"NOTES:\n{ctx}\n\nQUESTION: {it['prompt']}"
        try:
            ans = ask(prompt, k)
        except Exception as exc:  # noqa: BLE001
            ans = f"ERROR {exc}"
        per.setdefault(it["level"], []).append(score_item(it, ans))
    res = {l: round(sum(v) / len(v), 3) for l, v in sorted(per.items())}
    res["mean"] = round(sum(sum(v) for v in per.values()) / sum(len(v) for v in per.values()), 3)
    print(f"{label}: {json.dumps(res)}", flush=True)
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    k = key()
    rng = random.Random(20260705)
    items = ladder_items()
    clean = MATH_NOTES
    soup_parts = distractors(rng) + [clean] + distractors(random.Random(777))
    random.Random(42).shuffle(soup_parts)
    dilute = "\n\n".join(soup_parts)

    results = {
        "S_none_prompt_only": run_lane(items, k, None, "S-none (leak check)"),
        "S_clean_perfect_rag": run_lane(items, k, clean, "S-clean (perfect context)"),
        "S_dilute_24_distractors": run_lane(items, k, dilute, "S-dilute (buried)"),
        "S_wrong_poisoned_note": run_lane(items, k, corrupt(clean), "S-wrong (drifted note)"),
        "reference": {
            "ours_bare_adapter_weights_v256": 1.0,
            "agents_post_wipe_v259": {"hermes": 0.067, "openclaw": 0.0},
            "note": ("weights have no retrieval step to fail, nothing to dilute, and the "
                     "verification gate rejected 12/12 corruptions before training (v261-C)")}}
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
