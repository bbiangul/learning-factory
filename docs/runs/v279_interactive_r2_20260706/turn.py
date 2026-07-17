#!/usr/bin/env python3
"""Helper: run one audit turn against pack 12 and append to transcript."""
import json, subprocess, sys, time

BASE = "http://localhost:8742"
PACK = 12
TRANSCRIPT = "/Users/brunobiangulo/projects/selflearning/docs/runs/v279_interactive_r2_20260706/sales_transcript.jsonl"

def call(endpoint, body):
    out = subprocess.run(
        ["curl", "-s", "--max-time", "300", "-X", "POST", BASE + endpoint,
         "-H", "Content-Type: application/json", "-d", json.dumps(body)],
        capture_output=True, text=True).stdout
    try:
        return json.loads(out)
    except Exception:
        return {"raw": out}

def log(turn, endpoint, request, response, note=""):
    entry = {"turn": turn, "actor": "rakesh", "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
             "endpoint": endpoint, "request": request, "response": response}
    if note:
        entry["note"] = note
    with open(TRANSCRIPT, "a") as f:
        f.write(json.dumps(entry) + "\n")

if __name__ == "__main__":
    turn = int(sys.argv[1])
    kind = sys.argv[2]  # ask | correct
    if kind == "ask":
        q = sys.argv[3]
        ep = f"/packs/{PACK}/ask"
        resp = call(ep, {"question": q})
        log(turn, "POST " + ep, {"question": q}, resp)
    elif kind == "correct":
        q, corr = sys.argv[3], sys.argv[4]
        ep = f"/packs/{PACK}/correct"
        resp = call(ep, {"question": q, "correction": corr})
        log(turn, "POST " + ep, {"question": q, "correction": corr}, resp)
    print(json.dumps(resp, indent=2, ensure_ascii=False)[:4000])
