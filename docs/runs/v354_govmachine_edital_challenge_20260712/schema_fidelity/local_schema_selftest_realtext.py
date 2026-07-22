#!/usr/bin/env python3
"""Reproduce the v19 SIMPLE trajectory's exact tool-call shape (1 index + 6
search + 5 read_lines[1-450] + 5 read_lines[450-950] = 17 calls, matching
the real serving log) using the ACTUAL extracted source PDF text for the
read_lines results (evaluation-only reuse of the same source PDF every
SIMPLE diagnostic in this challenge has used as its comparator target — not
training content). Tests whether realistic dense Portuguese legal text,
combined with the budget-recovery-to-base-model path confirmed in
local_schema_selftest.py, reproduces the catastrophic top-level schema
collapse observed in the real run (10/44 fields) that clean synthetic
evidence did not reproduce (44/44 fields at up to 64.7k prompt tokens).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edital_simple_schema import validate  # noqa: E402
from local_schema_selftest import (  # noqa: E402
    SYSTEM_PROMPT, USER_QUESTION, TOOLS, BASE_URL, MODEL,
)

SOURCE = Path(
    "/private/tmp/claude-501/-Users-brunobiangulo-projects-selflearning/"
    "f69207af-125e-463e-8d36-7d740cb0756a/scratchpad/v19_source.txt"
).read_text().splitlines()


def real_lines(start: int, end: int) -> str:
    # 1-indexed, inclusive, matching the real read_lines tool semantics.
    chunk = SOURCE[start - 1:end]
    return "\n".join(f"{start + i}: {line}" for i, line in enumerate(chunk))


def call(call_id: str, name: str, args: dict) -> dict:
    return {"id": call_id, "type": "function",
            "function": {"name": name, "arguments": json.dumps(args)}}


def build_real_trajectory_messages() -> list[dict]:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_QUESTION},
    ]
    # Round 1: index (1 call).
    messages += [
        {"role": "assistant", "content": None,
         "tool_calls": [call("c0", "get_bundle_index", {})]},
        {"role": "tool", "tool_call_id": "c0", "content": (
            "Documents: Edital_PE_17-2026 (43 pages, 1333 indexed lines), "
            "Edital_PE_17-2026/odl (1 page, 1248 indexed lines). Role: edital."
        )},
    ]
    # Round 2: 6 batched search calls, real early-document snippets as hits.
    search_terms = [
        "Lei 14.133 Lei 13.303 regime licitação",
        "data abertura sessão proposta",
        "valor estimado preço máximo",
        "participação exclusivo ME EPP consórcio",
        "habilitação atestado certificação",
        "entrega local execução endereço",
    ]
    search_calls = []
    search_results = []
    for i, term in enumerate(search_terms):
        cid = f"s{i}"
        search_calls.append(call(cid, "search", {"keywords": term}))
        # Use a real ~120-line slice of the actual document as the "hit",
        # varying the offset per search so content isn't identical.
        start = 30 + i * 180
        search_results.append({
            "role": "tool", "tool_call_id": cid,
            "content": real_lines(start, start + 120),
        })
    messages.append({"role": "assistant", "content": None, "tool_calls": search_calls})
    messages += search_results
    # Rounds 3-4: real sequential read_lines sweep, exactly matching the
    # real run's line ranges (1-450, then 450-950, in 100-line chunks).
    for round_start in (1, 450):
        read_calls = []
        read_results = []
        for j in range(5):
            s = round_start + j * 100
            e = s + 50 if round_start == 1 else s + 100
            cid = f"r{round_start}_{j}"
            read_calls.append(call(cid, "read_lines", {
                "doc_id": "Edital_PE_17-2026", "start_line": s, "end_line": e,
            }))
            read_results.append({
                "role": "tool", "tool_call_id": cid,
                "content": real_lines(s, e),
            })
        messages.append({"role": "assistant", "content": None, "tool_calls": read_calls})
        messages += read_results
    return messages


def main() -> None:
    messages = build_real_trajectory_messages()
    prior_tool_calls = sum(
        len(m.get("tool_calls") or []) for m in messages
        if m.get("role") == "assistant"
    )
    print(f"constructed prior_tool_calls={prior_tool_calls} (real run had 17)")
    resp = requests.post(f"{BASE_URL}/v1/chat/completions", json={
        "model": MODEL, "messages": messages, "tools": TOOLS, "max_tokens": 6000,
    }, timeout=900)
    resp.raise_for_status()
    data = resp.json()
    message = data["choices"][0]["message"]
    content = message.get("content") or ""
    print(f"prompt_tokens={data.get('usage', {}).get('prompt_tokens')}")
    print(f"made_tool_calls={bool(message.get('tool_calls'))}")
    text = content.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.lower().startswith("json"):
            text = text[4:]
    try:
        payload = json.loads(text)
    except (TypeError, ValueError):
        payload = None
    print(f"parsed_ok={payload is not None}")
    print("raw_content_head:", content[:300])
    if isinstance(payload, dict):
        print(json.dumps(validate(payload), indent=2, ensure_ascii=False))
        Path("realtext_result.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print("RAW CONTENT (unparsed):")
        print(content)


if __name__ == "__main__":
    main()
