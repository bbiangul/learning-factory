"""v298: HELD-OUT battery for the de-hardcoded supersede mechanism.

Written BEFORE observing the new mechanism's behavior (the v296 discipline:
no tuning on the eval). 24 hand-labeled pairs across 6 languages/registers,
none reused from the v297 personas' exact sentences except the four canonical
regression anchors (marked). Each case: teach A, teach B, then check whether
A's chunk was superseded — expected label is my hand judgment of what a
correct system should do.

Runs against the LIVE server (real model tiebreak, real embedder):
  .venv/bin/python scripts/supersede_battery_v298.py [--base http://127.0.0.1:8742]
Creates one scratch workspace per case; prints a PASS/FAIL ledger and totals.
"""
import argparse
import json
import sys
import time
import urllib.request

# (A = taught first, B = taught second, expect_supersede_A, note)
CASES = [
    # --- regression anchors from v297 (the 4 canonical shapes) ---
    ("o pão de água custa 0,35€",
     "o pão de água já não é 0,35, agora é 0,40", True, "anchor: PT restatement"),
    ("i sell dunks low panda at 140",
     "panda dunks going for 155 now", True, "anchor: EN slang paraphrase"),
    ("tecno spark 20 dey go for 145000 naira",
     "tecno spark 20 no be 145000 again o, na 152000 now", True, "anchor: pidgin negation"),
    ("jordan 4 bred restock is $210 wholesale",
     "jordan 1 low bred toe is 180", False, "anchor: different products, shared brand"),
    # --- fresh should-supersede ---
    ("large coffee is 4.50",
     "large coffee price went up to 4.80", True, "EN plain update"),
    ("a consulta custa 300 reais",
     "a consulta subiu para 350 reais", True, "PT-BR verb change"),
    ("der Ölwechsel kostet 89 Euro",
     "Ölwechsel jetzt 99 Euro", True, "DE terse update"),
    ("la entrega cuesta 5 euros",
     "ahora la entrega son 7 euros", True, "ES reorder"),
    ("wifi password is sunshine42",
     "changed the wifi password to bluesky77", True, "non-price fact update"),
    ("delivery takes 3 days",
     "delivery now takes 5 days", True, "duration update"),
    ("membership discount na 10 percent",
     "membership discount don change to 15 percent", True, "pidgin percent"),
    ("standard room rate is 120 per night",
     "standard room now 135 a night", True, "EN hotel"),
    # --- fresh should-NOT-supersede ---
    ("small coffee is 2.50",
     "large coffee is 4.50", False, "different sizes = different items"),
    ("consulta inicial custa 400 reais",
     "parecer escrito custa 1500 reais", False, "PT different services"),
    ("yeezy 350 zebra 260",
     "yeezy 350 slate 300", False, "different colorways, shared model"),
    ("room 12 rents for 950",
     "room 14 rents for 900", False, "different rooms"),
    ("der Ölwechsel kostet 89 Euro",
     "die Inspektion kostet 189 Euro", False, "DE different services"),
    ("shipping to lagos na 2000",
     "shipping to abuja na 3500", False, "pidgin different destinations"),
    ("opening hours: 9 to 18",
     "we have 12 tables", False, "unrelated facts"),
    ("iphone 13 case is 15",
     "iphone 13 screen protector is 9", False, "same device, different products"),
    # --- structural protections ---
    ("price list:\ncroissant 1,10\nbola 1,50\nsalgado 0,60",
     "croissant agora custa 1,20", False, "one-line update must NOT retire a list"),
    ("late fee is $50 after the 5th",
     "late fee is $50 after the 5th", False, "identical re-teach (dedupe path, no self-supersede of the new)"),
    ("o aluguel é 950",
     "the rent for oak street is 950 a month", False, "cross-language similar numbers, different specificity — conservative NO"),
    ("gym membership is 40 a month",
     "gym membership: 40/month, includes sauna, towels extra, cancel anytime with 30 days notice",
     True, "richer restatement of the same fact may retire the thin one"),
]


def api(base, path, payload):
    req = urllib.request.Request(base + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8742")
    args = ap.parse_args()
    run_tag = str(int(time.time()))[-6:]
    results, correct = [], 0
    for i, (a, b, expect, note) in enumerate(CASES):
        pid = api(args.base, "/packs", {"name": f"battery-v298-{run_tag}-{i}", "occupation": "test"})["id"]
        api(args.base, f"/packs/{pid}/ask", {"question": a, "mode": "teach"})
        r = api(args.base, f"/packs/{pid}/ask", {"question": b, "mode": "teach"})
        applied = r.get("routed", {}).get("applied") or {}
        retired = "superseded" in applied
        nominated = bool(r.get("replace_suggestions"))
        # v298 confirm-based contract: silent loss impossible; TRUE passes when
        # auto-retired (rule 1) or nominated (user confirms with one click);
        # FALSE fails ONLY on auto-retire; nomination is acceptable noise.
        ok = (retired or nominated) if expect else (not retired)
        noise = (not expect) and nominated
        correct += ok
        results.append({"case": i, "expect": expect, "auto": retired,
                        "nominated": nominated, "ok": ok, "noise": noise, "note": note})
        print(f"{'PASS' if ok else 'FAIL'}{' (noise chip)' if noise else ''} "
              f"[{i:02d}] expect={expect} auto={retired} nominated={nominated} — {note}",
              flush=True)
    print(f"\nBATTERY: {correct}/{len(CASES)} "
          f"({100 * correct / len(CASES):.0f}%)")
    json.dump(results, open("docs/runs/v298_supersede_battery.json", "w"), indent=1)
    return 0 if correct == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
