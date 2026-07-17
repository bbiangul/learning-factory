#!/usr/bin/env python3
"""Generate the production-scale v19 TRAINING corpus (annex coverage).

Teaches the coverage behavior the 9B v14 SIMPLE diagnostic exposed: the
model answered before reading the contract-annex region that holds
guarantee, term, and financial-floor facts. Eight packet finals now use an
extended declared skeleton with three contract slots whose values live
ONLY in a late annex record; the ownership record explicitly declares the
packet insufficient until that annex is read. Four classic short finals
keep the counter-balance (annex-free specs answered immediately when
sufficient). Contract finals and the stable v14 next-action mix are
byte-compatible re-generations. All vocabulary stays English and
disjoint from every gate and from prohibited procurement terms.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

spec = importlib.util.spec_from_file_location(
    "gen14", ROOT / "generate_production_scale_v14_training.py")
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)

# per-family names for the three contract-annex slots
ANNEX_KEYS = {
    "f1": ("contract_bond_percent", "term_months", "extension_ceiling_months"),
    "f2": ("bond_rate_percent", "span_months", "stretch_limit_months"),
    "f3": ("pledge_percent", "window_months", "outer_cap_months"),
    "f4": ("surety_percent", "period_months", "growth_bound_months"),
}

# per-row annex values: (guarantee %, term months, ceiling months)
ANNEX_VALUES = [
    (5, 12, 120), (4, 24, 60), (6, 12, 48), (3, 36, 72),
    (7, 12, 96), (5, 24, 120), (4, 18, 54), (6, 12, 84),
]


def annex_skeleton(fam_name: str) -> str:
    fam = gen.FAMILIES[fam_name]
    base = json.loads(gen.skeleton(fam))
    a = ANNEX_KEYS[fam_name]
    base[a[0]] = "<guarantee percent number>"
    base[a[1]] = "<term months number>"
    base[a[2]] = "<extension ceiling months number>"
    return gen.compact(base)


def annex_system(fam_name: str, budget: int) -> str:
    return (
        "You integrate tool evidence into a checked decision packet. "
        "Return one JSON object that copies the requested output specification below "
        "literally: same key names, same nesting, same array lengths, same order. "
        "Each <placeholder> is named after the evidence field that supplies its value; "
        "replace it with exactly that verified value. Numeric placeholders become "
        "unquoted numbers. Booleans, empty arrays, and plain strings shown without "
        "angle brackets are literal and must be copied byte-exact. The sentence field "
        "follows its template exactly with the placeholders substituted and no other "
        "wording. Specification: " + annex_skeleton(fam_name) + " "
        f"Retrieval is costly: use no more than {budget} evidence calls. Begin with the "
        "tool that lists evidence collections, search before reading, and read only "
        "exact hits. A packet is sufficient only when every category the specification "
        "demands is covered, including contract terms held in annex records; if a "
        "declared category is still missing, read on before answering. Once every "
        "demanded category is supported, answer immediately even if catalogs advertise "
        "more material. A narrower restatement of an answered search is a duplicate, "
        "not new evidence. Tools for export, publication, simulation, and notification "
        "are never retrieval."
    )


def annex_expected(row: tuple, fam_name: str, calls: int, annex_vals: tuple) -> dict:
    fam = gen.FAMILIES[fam_name]
    base = gen.expected(row, fam, calls)
    a = ANNEX_KEYS[fam_name]
    base[a[0]] = annex_vals[0]
    base[a[1]] = annex_vals[1]
    base[a[2]] = annex_vals[2]
    return base


def annex_final_trace(row: tuple, fam_name: str, count: int, annex_vals: tuple,
                      long_noise: int = 0) -> dict:
    (slug, entity, metric, observed, limit, unit, verdict, store,
     sample, quality, floor, date, revision) = row
    fam = gen.FAMILIES[fam_name]
    verbs = fam["verbs"]
    team = slug.split("_")[0]
    budget = count
    g, tm, cap = annex_vals
    call, result, arguments, noise = gen.call, gen.result, gen.arguments, gen.noise
    primary_line = (
        f'VERIFIED subject="{entity}"; class={slug}; revision={revision}; metric="{metric}"; '
        f"observed={observed}; unit={unit}; operator=<=; limit={limit}; "
        f"sample_count={sample}; sample_unit=count; quality_index={quality}; "
        f'quality_unit=ratio; quality_rule=>=; quality_floor={floor}; outcome="{verdict}"; '
        f'valid_from="{date}".'
    )
    messages = [
        {"role": "system", "content": annex_system(fam_name, budget)},
        {"role": "user", "content": (
            f"Prepare the complete checked packet for {entity}. Apply the stated "
            "output specification and finish within the retrieval budget."
        )},
        call(slug, verbs, "index", 1, arguments(verbs, "index")),
        result(slug, verbs, "index", 1,
               f"Authoritative stores: {store}-primary, {store}-control, {store}-owner, "
               f"and the contract annex {store}-annex, which alone holds the guarantee "
               "percent, term months, and extension ceiling."),
        call(slug, verbs, "search", 2, arguments(verbs, "search", f"{entity} measurement bound quality")),
        result(slug, verbs, "search", 2,
               f"Exact hit {store}-primary. It contains the subject profile, {metric}, its bound, "
               "sample count, and quality index. Open it."),
        call(slug, verbs, "read", 3, arguments(verbs, "read", f"{store}-primary")),
        result(slug, verbs, "read", 3, primary_line + noise("PRIMARY-AUX", 8)),
        call(slug, verbs, "read", 4, arguments(verbs, "read", f"{store}-control")),
        result(slug, verbs, "read", 4,
               f"VERIFIED sites=[zone-{entity[-3:].lower()}, lab-{team}]; "
               "controls=[literal-value check, source authority check, duplicate-query check]; anomalies=[]."),
        call(slug, verbs, "read", 5, arguments(verbs, "read", f"{store}-owner")),
        result(slug, verbs, "read", 5,
               f"VERIFIED primary=team-{team}; reviewer=team-quality; "
               f"sources=[{store}-primary, {store}-control, {store}-owner, {store}-annex]; "
               "unresolved=[]. Ownership is covered, but the packet is NOT yet "
               "sufficient: the specification demands the contract terms, and the "
               f"guarantee percent, term months, and extension ceiling are held only in "
               f"{store}-annex. Open it before answering."),
    ]
    number = 5
    if count >= 7:
        number += 1
        messages += [
            call(slug, verbs, "search", number, arguments(verbs, "search", f"{entity} contract annex terms")),
            result(slug, verbs, "search", number,
                   f"Exact hit {store}-annex for the contract terms. Open it directly."),
        ]
    if count >= 8:
        number += 1
        messages += [
            call(slug, verbs, "search", number, arguments(verbs, "search", f"{entity} revision {revision} activation")),
            result(slug, verbs, "search", number,
                   f"The primary record already verifies revision {revision} and the activation "
                   "date. No new field is added; the contract annex is still pending."),
        ]
    if count >= 9:
        number += 1
        messages += [
            call(slug, verbs, "read", number, arguments(verbs, "read", f"{store}-control")),
            result(slug, verbs, "read", number,
                   "Recheck confirms sites and controls byte-for-value. The contract annex "
                   "is still pending."),
        ]
    number += 1
    messages += [
        call(slug, verbs, "read", number, arguments(verbs, "read", f"{store}-annex")),
        result(slug, verbs, "read", number,
               f"VERIFIED contract annex for {entity}: guarantee_percent={g}; "
               f"term_months={tm}; extension_ceiling_months={cap}. Every category the "
               "specification demands is now covered; the packet is sufficient. "
               "Values shown in quotation marks are quoted by the archive; the quotes "
               "are not part of the value."),
    ]
    assert number == count, (count, number)
    if long_noise:
        messages[-1]["content"] += noise("LATE-CATALOG", long_noise)
    messages.append({"role": "assistant",
                     "content": gen.compact(annex_expected(row, fam_name, count, annex_vals))})
    return {"tools": gen.tools(slug, verbs), "messages": messages}


def main() -> None:
    train_fams = ["f1", "f2", "f3", "f4"]
    # 8 annex finals, counts 6..9 twice (annex read is always the last call)
    annex_counts = [6, 7, 8, 9, 6, 7, 8, 9]
    training = [
        annex_final_trace(row, train_fams[i % 4], cnt, ANNEX_VALUES[i],
                          long_noise=(90 + (i % 3) * 20) if cnt >= 8 else 0)
        for i, (row, cnt) in enumerate(zip(gen.TRAIN_FINAL[:8], annex_counts))
    ]
    # 4 classic annex-free short finals (answer immediately when sufficient)
    for i, (row, cnt) in enumerate(zip(gen.TRAIN_FINAL[8:12], [2, 3, 4, 5])):
        training.append(gen.final_trace(row, train_fams[i % 4], i, count=cnt))
    # 4 contract label finals (unchanged pattern)
    training += [
        gen.contract_trace(row, index)
        for index, row in enumerate(gen.TRAIN_CALL[8:12])
    ]
    # 8 next-action rows exactly as v14 (stable: gate tasks 6-8 exact)
    stages = [0, 3, 0, 3, 0, 3, 1, 2]
    call_fams = ["f2", "f1", "f4", "f3", "f3", "f2", "f1", "f4"]
    training += [
        gen.call_trace(row, call_fams[index], stage)
        for index, (row, stage) in enumerate(zip(gen.TRAIN_CALL[:8], stages))
    ]

    path = ROOT / "production_scale_v19_training.json"
    data = (json.dumps(training, ensure_ascii=False, indent=2) + "\n").encode()
    path.write_bytes(data)
    print(f"{hashlib.sha256(data).hexdigest()}  {path.name}")


if __name__ == "__main__":
    main()
