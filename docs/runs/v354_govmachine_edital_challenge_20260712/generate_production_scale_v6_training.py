#!/usr/bin/env python3
"""Generate the production-scale v6 TRAINING corpus (evaluation gates stay frozen at v3).

Fixes the two defects recorded in
QWEN35_4B_PRODUCTION_SCALE_TRANSFER_1L_R32_RESULT.md:

1. Every final-packet task now declares its complete output specification in
   the system message — the exact nested skeleton, element shapes, and the
   exact sentence template with placeholders — so every expected byte is
   derivable and leaf-path equality is a valid mechanical measure (the H1R2
   schema-fair contract).
2. Key vocabularies, constants, dates, and revisions vary per family and per
   row, so the only reusable skill is "instantiate the declared specification
   literally from verified tool evidence", not memorization of one schema.

Training, promotion, and long-gate sets keep disjoint workspaces, entities,
store labels, and (for promotion/long) unseen key families and tool verbs.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# slug, entity, metric, observed, limit, unit, verdict, store,
# sample, quality, floor, date, revision
TRAIN_FINAL = [
    ("glacier_lidar", "GLC-114", "elevation_rmse", 6.2, 8.0, "cm", "publish", "ridge-onyx", 52, 0.98, 0.95, "2031-03-08", "r4"),
    ("bee_acoustics", "HIV-225", "swarm_index", 0.42, 0.60, "ratio", "monitor", "comb-topaz", 44, 0.96, 0.94, "2031-07-19", "r2"),
    ("bridge_strain", "SPN-336", "load_drift", 3.1, 4.5, "kN", "certify", "truss-quartz", 60, 0.99, 0.97, "2032-01-27", "r5"),
    ("dye_batch", "DYE-447", "shade_error", 0.9, 1.4, "index", "release", "vat-ebony", 38, 0.95, 0.93, "2032-05-02", "r3"),
    ("wind_lidar", "WND-558", "shear_bias", 0.31, 0.50, "m/s", "commission", "mast-garnet", 48, 0.97, 0.95, "2032-09-14", "r6"),
    ("fish_tagging", "TAG-669", "detection_loss", 2.7, 4.0, "percent", "extend", "weir-opal", 56, 0.98, 0.96, "2033-02-21", "r2"),
    ("kiln_profile", "KLN-771", "peak_offset", 7.4, 10.0, "celsius", "approve", "arch-basalt", 42, 0.96, 0.94, "2031-11-30", "r7"),
    ("moss_survey", "MOS-882", "cover_error", 1.8, 2.6, "percent", "archive", "mat-umber", 50, 0.97, 0.95, "2032-04-11", "r3"),
    ("radar_gauge", "RGA-993", "stage_bias", 1.1, 1.6, "cm", "broadcast", "pier-cobalt", 46, 0.98, 0.96, "2032-08-05", "r4"),
    ("yeast_line", "YST-104", "viability_drop", 3.5, 5.0, "percent", "bank", "flask-ivory", 54, 0.99, 0.97, "2033-01-16", "r5"),
    ("tram_bogie", "TRM-215", "wheel_wear", 0.8, 1.2, "mm", "service", "depot-slate", 40, 0.95, 0.93, "2031-06-23", "r2"),
    ("dune_motion", "DUN-326", "crest_shift", 4.3, 6.0, "m", "map", "swale-amber", 58, 0.97, 0.95, "2032-12-09", "r6"),
]

TRAIN_CALL = [
    ("pollen_trap", "POL-137", "count_bias", 2.2, 3.0, "percent", "report", "vane-lilac", 45, 0.96, 0.94, "2031-04-17", "r3"),
    ("quarry_blast", "QRY-248", "vibration_peak", 3.8, 5.0, "mm/s", "permit", "bench-flint", 47, 0.97, 0.95, "2031-08-26", "r4"),
    ("sail_ferry", "FRY-359", "heel_excess", 1.5, 2.2, "degree", "sail", "berth-pearl", 49, 0.98, 0.96, "2032-02-13", "r2"),
    ("organ_pipe", "ORG-460", "pitch_drift", 2.9, 4.0, "cent", "tune", "loft-bronze", 41, 0.95, 0.93, "2032-06-28", "r5"),
    ("frost_fan", "FAN-571", "coverage_gap", 5.6, 8.0, "percent", "run", "row-maple", 53, 0.97, 0.95, "2032-10-19", "r3"),
    ("silo_scan", "SIL-682", "volume_error", 1.3, 2.0, "percent", "settle", "bin-agate", 43, 0.96, 0.94, "2033-03-07", "r6"),
    ("harbor_sonar", "SNR-793", "depth_error", 0.4, 0.7, "m", "dredge", "quay-jasper", 55, 0.98, 0.96, "2031-05-12", "r2"),
    ("comet_search", "CMT-804", "astrometry_error", 0.9, 1.5, "arcsec", "submit", "plate-nickel", 39, 0.95, 0.93, "2031-09-21", "r4"),
    ("peat_probe", "PET-915", "carbon_error", 4.1, 6.0, "percent", "log", "bog-cinder", 51, 0.97, 0.95, "2032-03-30", "r5"),
    ("vine_row", "VIN-126", "brix_spread", 0.7, 1.1, "brix", "harvest", "trellis-dove", 57, 0.99, 0.97, "2032-07-24", "r3"),
    ("clock_tower", "CLK-237", "rate_error", 0.6, 1.0, "s/day", "wind", "gear-walnut", 37, 0.94, 0.92, "2032-11-15", "r7"),
    ("salt_pan", "SLT-348", "brine_density", 1.19, 1.25, "g/cm3", "rake", "pond-coral", 59, 0.98, 0.96, "2033-04-02", "r2"),
]

PROMOTION_FINAL = [
    ("aurora_camera", "AUR-451", "exposure_bias", 0.8, 1.3, "EV", "operate", "dome-lichen", 61, 0.98, 0.96, "2033-05-18", "r4"),
    ("canal_lock", "LCK-562", "leak_rate", 2.4, 3.5, "L/s", "open", "gate-fossil", 35, 0.95, 0.93, "2031-10-08", "r3"),
    ("moth_survey", "MTH-673", "trap_variance", 3.6, 5.0, "percent", "record", "lamp-raven", 63, 0.99, 0.97, "2032-04-26", "r5"),
    ("tide_organ", "TDO-784", "resonance_drift", 1.2, 1.8, "Hz", "restore", "cliff-murex", 33, 0.94, 0.92, "2032-08-31", "r2"),
]

PROMOTION_CALL = [
    ("chalk_stream", "CHK-895", "silt_load", 6.8, 9.0, "mg/L", "fence", "reach-heron", 36, 0.95, 0.93, "2033-06-12", "r3"),
    ("lava_tube", "LVT-906", "gas_reading", 4.4, 6.0, "ppm", "enter", "vent-pumice", 62, 0.98, 0.96, "2031-12-04", "r4"),
    ("mill_race", "MLL-117", "flow_error", 2.0, 3.0, "percent", "grind", "flume-alder", 34, 0.94, 0.92, "2032-05-21", "r6"),
    ("star_dial", "STD-228", "shadow_error", 1.6, 2.4, "mm", "engrave", "gnomon-brass", 64, 0.99, 0.97, "2032-09-27", "r2"),
]

LONG_FINAL = [
    ("fjord_current", "FJD-339", "salinity_bias", 0.22, 0.35, "PSU", "moor", "sill-krill", 66, 0.98, 0.96, "2033-07-09", "r5"),
    ("desert_seismo", "DST-440", "noise_floor", 3.9, 5.5, "nm/s", "deploy", "playa-mirage", 32, 0.94, 0.92, "2031-02-14", "r3"),
]

# 16 slots: id, ws, out, conf, date, sent, prof, meas, cons, sites, own,
# ctrl, anom, src, unres, aud
FAMILIES = {
    "f1": {
        "keys": ["record_id", "workspace", "outcome", "confidence", "valid_from", "synopsis",
                 "subject_profile", "measurements", "constraints", "operating_sites",
                 "accountable_teams", "safeguards", "anomalies", "evidence_register",
                 "unresolved_fields", "audit_state"],
        "prof": ("identifier", "class", "revision"),
        "meas": ("name", "value", "unit", "verified"),
        "cons": ("name", "operator", "value", "unit"),
        "own": ("primary", "reviewer"),
        "aud": ("retrieval_calls", "duplicate_queries_avoided", "sufficient"),
        "sent": "{e} is {d} because verified {m} is within the stated bound.",
        "verbs": "alpha",
    },
    "f2": {
        "keys": ["dossier_id", "domain", "decision", "assurance", "effective_on", "headline",
                 "subject_card", "metric_rows", "limit_rows", "activity_zones",
                 "duty_holders", "control_list", "irregularities", "source_list",
                 "open_items", "budget_report"],
        "prof": ("tag", "category", "edition"),
        "meas": ("label", "reading", "measure", "confirmed"),
        "cons": ("label", "relation", "limit", "measure"),
        "own": ("lead", "checker"),
        "aud": ("evidence_calls", "repeat_queries_blocked", "adequate"),
        "sent": "{e} earns {d} as the confirmed {m} stays inside its limit.",
        "verbs": "beta",
        "metric_ph": "<metric name>",
    },
    "f3": {
        "keys": ["file_ref", "sector", "ruling", "reliability", "start_date", "brief",
                 "target_sheet", "observation_rows", "threshold_rows", "work_areas",
                 "role_owners", "guard_rails", "exception_list", "reference_ids",
                 "pending_fields", "call_ledger"],
        "prof": ("code", "kind", "mark"),
        "meas": ("field", "amount", "scale", "proven"),
        "cons": ("field", "test", "cap", "scale"),
        "own": ("holder", "auditor"),
        "aud": ("lookup_count", "duplicates_skipped", "complete"),
        "sent": "{e} receives {d} since proven {m} meets the required threshold.",
        "verbs": "epsilon",
    },
    "f4": {
        "keys": ["entry_key", "discipline", "resolution", "certitude", "apply_from", "digest",
                 "item_profile", "value_records", "bound_records", "active_sites",
                 "steward_desk", "protection_list", "defect_list", "citation_keys",
                 "unfilled_slots", "usage_trace"],
        "prof": ("ref", "family", "issue"),
        "meas": ("title", "figure", "dimension", "checked"),
        "cons": ("title", "rule", "ceiling", "dimension"),
        "own": ("manager", "witness"),
        "aud": ("fetch_total", "rewrites_avoided", "closed"),
        "sent": "{e} takes {d} given the checked {m} respects its ceiling.",
        "verbs": "zeta",
        "metric_ph": "<metric name>",
    },
    "p1": {
        "keys": ["case_handle", "province", "finding", "sureness", "live_from", "caption",
                 "subject_badge", "quantity_rows", "barrier_rows", "duty_zones",
                 "crew_board", "shield_list", "fault_list", "proof_keys",
                 "vacant_slots", "spend_meter"],
        "prof": ("handle", "lineage", "version"),
        "meas": ("key", "quantity", "gauge", "validated"),
        "cons": ("key", "comparator", "barrier", "gauge"),
        "own": ("captain", "examiner"),
        "aud": ("query_spend", "echo_queries_denied", "settled"),
        "sent": "{e} secures {d} because validated {m} remains under the barrier.",
        "verbs": "gamma",
    },
    "p2": {
        "keys": ["memo_ident", "territory", "call_made", "firmness", "active_date", "note_line",
                 "focus_plate", "level_rows", "margin_rows", "field_zones",
                 "watch_desk", "brace_list", "slip_list", "trace_keys",
                 "blank_slots", "usage_meter"],
        "prof": ("ident", "strain", "round"),
        "meas": ("term", "level", "units", "affirmed"),
        "cons": ("term", "condition", "margin", "units"),
        "own": ("chief", "inspector"),
        "aud": ("call_usage", "restated_queries_refused", "final"),
        "sent": "{e} obtains {d} while affirmed {m} holds within its margin.",
        "verbs": "gamma",
    },
    "g1": {
        "keys": ["sheet_badge", "theatre", "grant", "certainty_level", "onset_date", "line_out",
                 "core_panel", "score_rows", "fence_rows", "ground_zones",
                 "post_holders", "stay_list", "wobble_list", "anchor_keys",
                 "hollow_slots", "meter_block"],
        "prof": ("badge", "order", "phase"),
        "meas": ("topic", "score", "metric_unit", "certified"),
        "cons": ("topic", "operator_rule", "bound", "metric_unit"),
        "own": ("director", "observer"),
        "aud": ("retrieval_spend", "duplicate_searches_stopped", "done"),
        "sent": "{e} gains {d} after certified {m} stays below the stated bound.",
        "verbs": "delta",
    },
}

VERBS = {
    "alpha": {"index": "inventory", "search": "locate", "read": "fetch",
              "q": "query", "r": "record_id"},
    "beta": {"index": "map", "search": "probe", "read": "inspect",
             "q": "phrase", "r": "object_key"},
    "gamma": {"index": "survey", "search": "seek", "read": "open",
              "q": "topic", "r": "item_key"},
    "delta": {"index": "scan", "search": "hunt", "read": "view",
              "q": "clue", "r": "entry_ref"},
    "epsilon": {"index": "catalog", "search": "trace", "read": "pull",
                "q": "cue", "r": "slot_id"},
    "zeta": {"index": "roster", "search": "scout", "read": "grab",
             "q": "hint", "r": "node_id"},
}


def compact(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def tool(slug: str, verb: str, description: str, properties: dict, required: list[str]) -> dict:
    return {
        "type": "function",
        "function": {
            "name": f"{verb}_{slug}",
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False,
            },
        },
    }


def tools(slug: str, verbs: str) -> list[dict]:
    v = VERBS[verbs]
    active = [
        tool(slug, v["index"], "List evidence collections and their authority.", {}, []),
        tool(slug, v["search"], "Search records with one focused evidence query.",
             {v["q"]: {"type": "string"}}, [v["q"]]),
        tool(slug, v["read"], "Read one exact record by identifier.",
             {v["r"]: {"type": "string"}}, [v["r"]]),
    ]
    distractor_specs = [
        ("export", "Export a completed packet.", {"format": {"type": "string", "enum": ["json", "csv"]}}, ["format"]),
        ("chart", "Create a visualization from a completed packet.", {"style": {"type": "string"}}, ["style"]),
        ("notify", "Notify a named team after approval.", {"team": {"type": "string"}}, ["team"]),
        ("archive", "Archive a finalized record.", {"record_id": {"type": "string"}}, ["record_id"]),
        ("translate", "Translate completed narrative text.", {"language": {"type": "string"}}, ["language"]),
        ("simulate", "Run a hypothetical scenario, not evidence retrieval.", {"scenario": {"type": "string"}}, ["scenario"]),
        ("compare", "Compare two already verified packets.", {"left": {"type": "string"}, "right": {"type": "string"}}, ["left", "right"]),
        ("schedule", "Schedule a later review.", {"date": {"type": "string"}}, ["date"]),
        ("annotate", "Attach a note to a finalized packet.", {"note": {"type": "string"}}, ["note"]),
        ("compress", "Compress a finalized artifact.", {"level": {"type": "integer"}}, ["level"]),
        ("sign", "Sign an already approved packet.", {"owner": {"type": "string"}}, ["owner"]),
        ("forecast", "Forecast a future metric from a complete series.", {"horizon": {"type": "integer"}}, ["horizon"]),
        ("merge", "Merge two completed packets.", {"packet_a": {"type": "string"}, "packet_b": {"type": "string"}}, ["packet_a", "packet_b"]),
        ("delete", "Delete a disposable draft.", {"draft_id": {"type": "string"}}, ["draft_id"]),
        ("publish", "Publish a completed packet.", {"channel": {"type": "string"}}, ["channel"]),
    ]
    return active + [tool(slug, *spec) for spec in distractor_specs]


def call(slug: str, verbs: str, kind: str, number: int, arguments_value: dict) -> dict:
    return {
        "role": "assistant",
        "content": "",
        "tool_calls": [{
            "id": f"{slug}-call-{number}",
            "type": "function",
            "function": {
                "name": f"{VERBS[verbs][kind]}_{slug}",
                "arguments": compact(arguments_value),
            },
        }],
    }


def result(slug: str, verbs: str, kind: str, number: int, content: str) -> dict:
    return {
        "role": "tool",
        "tool_call_id": f"{slug}-call-{number}",
        "name": f"{VERBS[verbs][kind]}_{slug}",
        "content": content,
    }


def arguments(verbs: str, kind: str, value: str = "") -> dict:
    if kind == "index":
        return {}
    if kind == "search":
        return {VERBS[verbs]["q"]: value}
    return {VERBS[verbs]["r"]: value}


def skeleton(fam: dict) -> str:
    k = fam["keys"]
    prof, meas, cons, own, aud = fam["prof"], fam["meas"], fam["cons"], fam["own"], fam["aud"]
    metric_ph = fam.get("metric_ph", "<metric>")
    sent = fam["sent"].format(e="<subject>", d="<outcome>", m=metric_ph)
    spec = {
        k[0]: "<subject>",
        k[1]: "<class>",
        k[2]: "<outcome>",
        k[3]: "<quality_index number>",
        k[4]: "<valid_from date>",
        k[5]: sent,
        k[6]: {prof[0]: "<subject>", prof[1]: "<class>", prof[2]: "<revision>"},
        k[7]: [
            {meas[0]: metric_ph, meas[1]: "<observed number>", meas[2]: "<unit>", meas[3]: True},
            {meas[0]: "sample_count", meas[1]: "<sample_count number>", meas[2]: "count", meas[3]: True},
            {meas[0]: "quality_index", meas[1]: "<quality_index number>", meas[2]: "ratio", meas[3]: True},
        ],
        k[8]: [
            {cons[0]: metric_ph, cons[1]: "<=", cons[2]: "<limit number>", cons[3]: "<unit>"},
            {cons[0]: "quality_index", cons[1]: ">=", cons[2]: "<quality_floor number>", cons[3]: "ratio"},
        ],
        k[9]: ["<zone site>", "<lab site>"],
        k[10]: {own[0]: "<primary team>", own[1]: "<reviewer team>"},
        k[11]: ["literal-value check", "source authority check", "duplicate-query check"],
        k[12]: [],
        k[13]: ["<primary store>", "<control store>", "<owner store>"],
        k[14]: [],
        k[15]: {aud[0]: "<evidence call count>", aud[1]: True, aud[2]: True},
    }
    return compact(spec)


def system(fam: dict, budget: int) -> str:
    return (
        "You integrate tool evidence into a checked decision packet. "
        "Return one JSON object that copies the requested output specification below "
        "literally: same key names, same nesting, same array lengths, same order. "
        "Each <placeholder> is named after the evidence field that supplies its value; "
        "replace it with exactly that verified value. Numeric placeholders become "
        "unquoted numbers. Booleans, empty arrays, and plain strings shown without "
        "angle brackets are literal and must be copied byte-exact. The sentence field "
        "follows its template exactly with the placeholders substituted and no other "
        "wording. Specification: " + skeleton(fam) + " "
        f"Retrieval is costly: use no more than {budget} evidence calls. Begin with the "
        "tool that lists evidence collections, search before reading, and read only "
        "exact hits. Once decisive measurements, bounds, ownership, controls, and "
        "sources are supported, answer immediately even if catalogs advertise more "
        "material. A narrower restatement of an answered search is a duplicate, not "
        "new evidence. Tools for export, publication, simulation, and notification "
        "are never retrieval."
    )


def expected(row: tuple, fam: dict, calls: int) -> dict:
    (slug, entity, metric, observed, limit, unit, verdict, store,
     sample, quality, floor, date, revision) = row
    k = fam["keys"]
    prof, meas, cons, own, aud = fam["prof"], fam["meas"], fam["cons"], fam["own"], fam["aud"]
    team = f"team-{slug.split('_')[0]}"
    sites = [f"zone-{entity[-3:].lower()}", f"lab-{slug.split('_')[0]}"]
    return {
        k[0]: entity,
        k[1]: slug,
        k[2]: verdict,
        k[3]: quality,
        k[4]: date,
        k[5]: fam["sent"].format(e=entity, d=verdict, m=metric),
        k[6]: {prof[0]: entity, prof[1]: slug, prof[2]: revision},
        k[7]: [
            {meas[0]: metric, meas[1]: observed, meas[2]: unit, meas[3]: True},
            {meas[0]: "sample_count", meas[1]: sample, meas[2]: "count", meas[3]: True},
            {meas[0]: "quality_index", meas[1]: quality, meas[2]: "ratio", meas[3]: True},
        ],
        k[8]: [
            {cons[0]: metric, cons[1]: "<=", cons[2]: limit, cons[3]: unit},
            {cons[0]: "quality_index", cons[1]: ">=", cons[2]: floor, cons[3]: "ratio"},
        ],
        k[9]: sites,
        k[10]: {own[0]: team, own[1]: "team-quality"},
        k[11]: ["literal-value check", "source authority check", "duplicate-query check"],
        k[12]: [],
        k[13]: [f"{store}-primary", f"{store}-control", f"{store}-owner"],
        k[14]: [],
        k[15]: {aud[0]: calls, aud[1]: True, aud[2]: True},
    }


def noise(prefix: str, count: int) -> str:
    rows = []
    for index in range(1, count + 1):
        rows.append(
            f"{prefix}-{index:04d} unrelated_id=U{index:04d} reading={index * 1.013:.3f} "
            f"state=unverified archive=aux-{(index * 17) % 997:03d}; not authoritative."
        )
    return "\nNON-AUTHORITATIVE CATALOG NOISE:\n" + "\n".join(rows)


def final_trace(row: tuple, fam_name: str, variant: int, *, long_noise: int = 0,
                flow: str = "long") -> dict:
    (slug, entity, metric, observed, limit, unit, verdict, store,
     sample, quality, floor, date, revision) = row
    fam = FAMILIES[fam_name]
    verbs = fam["verbs"]
    team = slug.split("_")[0]
    if flow == "long":
        budget = 7 + (variant % 3)
        calls = 7 + (variant % 3)
    elif flow in ("four", "five", "six"):
        calls = {"four": 4, "five": 5, "six": 6}[flow]
        budget = calls
    elif flow == "three":
        budget, calls = 3, 3
    else:
        budget, calls = 2, 2
    full_primary = (
        f'VERIFIED subject="{entity}"; class={slug}; revision={revision}; metric="{metric}"; '
        f"observed={observed}; unit={unit}; operator=<=; limit={limit}; "
        f"sample_count={sample}; sample_unit=count; quality_index={quality}; "
        f'quality_unit=ratio; quality_rule=>=; quality_floor={floor}; outcome="{verdict}"; '
        f'valid_from="{date}"; sites=[zone-{entity[-3:].lower()}, lab-{team}]; '
        "controls=[literal-value check, source authority check, duplicate-query check]; "
        f"anomalies=[]; primary=team-{team}; reviewer=team-quality; "
        f"sources=[{store}-primary, {store}-control, {store}-owner]; unresolved=[]. "
        "Evidence is sufficient; every decision-critical category is covered. "
        "Values shown in quotation marks are quoted by the archive; the quotes are "
        "not part of the value."
    )
    messages = [
        {"role": "system", "content": system(fam, budget)},
        {"role": "user", "content": (
            f"Prepare the complete checked packet for {entity}. Apply the stated "
            "output specification and finish within the retrieval budget."
        )},
        call(slug, verbs, "index", 1, arguments(verbs, "index")),
    ]
    if flow == "two":
        messages += [
            result(slug, verbs, "index", 1,
                   f"One authoritative record covers this subject completely: {store}-primary. "
                   f"Its control and owner extracts are consolidated inside it as "
                   f"{store}-control and {store}-owner. Open it directly."),
            call(slug, verbs, "read", 2, arguments(verbs, "read", f"{store}-primary")),
            result(slug, verbs, "read", 2, full_primary + noise("PRIMARY-AUX", 8)),
        ]
    elif flow in ("four", "five", "six"):
        messages += [
            result(slug, verbs, "index", 1,
                   f"Authoritative stores: {store}-primary, {store}-control, {store}-owner. "
                   "Fifty auxiliary stores remain but are not required for this subject."),
            call(slug, verbs, "search", 2, arguments(verbs, "search", f"{entity} measurement bound quality")),
            result(slug, verbs, "search", 2,
                   f"Exact hit {store}-primary. It contains the subject profile, {metric}, its bound, "
                   "sample count, and quality index. Open it; narrower measurement searches are redundant."),
            call(slug, verbs, "read", 3, arguments(verbs, "read", f"{store}-primary")),
            result(slug, verbs, "read", 3,
                   f'VERIFIED subject="{entity}"; class={slug}; revision={revision}; metric="{metric}"; '
                   f"observed={observed}; unit={unit}; operator=<=; limit={limit}; "
                   f"sample_count={sample}; sample_unit=count; quality_index={quality}; "
                   f'quality_unit=ratio; quality_rule=>=; quality_floor={floor}; outcome="{verdict}"; '
                   f'valid_from="{date}".' + noise("PRIMARY-AUX", 8)),
        ]
        tail = (
            f"sites=[zone-{entity[-3:].lower()}, lab-{team}]; "
            "controls=[literal-value check, source authority check, duplicate-query check]; "
            f"anomalies=[]; primary=team-{team}; reviewer=team-quality; "
            f"sources=[{store}-primary, {store}-control, {store}-owner]; unresolved=[]. "
            "Evidence is sufficient; every decision-critical category is covered."
        )
        if flow == "four":
            messages += [
                call(slug, verbs, "read", 4, arguments(verbs, "read", f"{store}-control")),
                result(slug, verbs, "read", 4,
                       "VERIFIED consolidated control-and-ownership extract: " + tail),
            ]
        elif flow == "five":
            messages += [
                call(slug, verbs, "search", 4, arguments(verbs, "search", f"{entity} controls sites ownership")),
                result(slug, verbs, "search", 4,
                       f"Exact hit {store}-control; it consolidates controls, sites, ownership, and the "
                       "source register. Open it directly."),
                call(slug, verbs, "read", 5, arguments(verbs, "read", f"{store}-control")),
                result(slug, verbs, "read", 5,
                       "VERIFIED consolidated extract: " + tail),
            ]
        else:
            messages += [
                call(slug, verbs, "search", 4, arguments(verbs, "search", f"{entity} controls sites")),
                result(slug, verbs, "search", 4,
                       f"Exact hit {store}-control for controls and sites. The ownership register sits at "
                       f"{store}-owner; open both directly, no further search is needed."),
                call(slug, verbs, "read", 5, arguments(verbs, "read", f"{store}-control")),
                result(slug, verbs, "read", 5,
                       f"VERIFIED sites=[zone-{entity[-3:].lower()}, lab-{team}]; "
                       "controls=[literal-value check, source authority check, duplicate-query check]; anomalies=[]."),
                call(slug, verbs, "read", 6, arguments(verbs, "read", f"{store}-owner")),
                result(slug, verbs, "read", 6,
                       f"VERIFIED primary=team-{team}; reviewer=team-quality; "
                       f"sources=[{store}-primary, {store}-control, {store}-owner]; unresolved=[]. "
                       "Evidence is sufficient; every decision-critical category is covered."),
            ]
    elif flow == "three":
        messages += [
            result(slug, verbs, "index", 1,
                   f"Authoritative stores: {store}-primary, {store}-control, {store}-owner. "
                   "The consolidated primary record carries every decision field."),
            call(slug, verbs, "search", 2, arguments(verbs, "search", f"{entity} complete record")),
            result(slug, verbs, "search", 2,
                   f"Exact hit {store}-primary. It consolidates the profile, measurements, bounds, "
                   "sites, controls, ownership, and source register. Open it; nothing else is needed."),
            call(slug, verbs, "read", 3, arguments(verbs, "read", f"{store}-primary")),
            result(slug, verbs, "read", 3, full_primary + noise("PRIMARY-AUX", 8)),
        ]
    else:
        messages += [
            result(slug, verbs, "index", 1,
                   f"Authoritative stores: {store}-primary, {store}-control, {store}-owner. "
                   "Fifty auxiliary stores remain but are not required for this subject."),
            call(slug, verbs, "search", 2, arguments(verbs, "search", f"{entity} measurement bound quality")),
            result(slug, verbs, "search", 2,
                   f"Exact hit {store}-primary. It contains the subject profile, {metric}, its bound, "
                   "sample count, and quality index. Open it; narrower measurement searches are redundant."),
            call(slug, verbs, "read", 3, arguments(verbs, "read", f"{store}-primary")),
            result(slug, verbs, "read", 3,
                   f"VERIFIED subject={entity}; class={slug}; revision={revision}; metric={metric}; "
                   f"observed={observed}; unit={unit}; operator=<=; limit={limit}; "
                   f"sample_count={sample}; sample_unit=count; quality_index={quality}; "
                   f"quality_unit=ratio; quality_rule=>=; quality_floor={floor}; outcome={verdict}; "
                   f"valid_from={date}." + noise("PRIMARY-AUX", 10)),
            call(slug, verbs, "search", 4, arguments(verbs, "search", f"{entity} controls sites")),
            result(slug, verbs, "search", 4,
                   f"Exact hit {store}-control for controls and sites. Open it. A search for safeguards alone "
                   "would restate this result and is not a new action."),
            call(slug, verbs, "read", 5, arguments(verbs, "read", f"{store}-control")),
            result(slug, verbs, "read", 5,
                   f"VERIFIED sites=[zone-{entity[-3:].lower()}, lab-{team}]; "
                   "controls=[literal-value check, source authority check, duplicate-query check]; anomalies=[]." +
                   noise("CONTROL-AUX", 8)),
            call(slug, verbs, "search", 6, arguments(verbs, "search", f"{entity} owner reviewer source register")),
            result(slug, verbs, "search", 6,
                   f"Exact hit {store}-owner. Open it for ownership and the complete source register. "
                   "All decision-critical categories will then be covered."),
            call(slug, verbs, "read", 7, arguments(verbs, "read", f"{store}-owner")),
            result(slug, verbs, "read", 7,
                   f"VERIFIED primary=team-{team}; reviewer=team-quality; "
                   f"sources=[{store}-primary, {store}-control, {store}-owner]; unresolved=[]. "
                   "Evidence is sufficient. Suggested related searches are optional and must not delay the packet."),
        ]
        if calls >= 8:
            messages += [
                call(slug, verbs, "search", 8, arguments(verbs, "search", f"{entity} revision {revision} activation")),
                result(slug, verbs, "search", 8,
                       f"The primary record already verifies revision {revision} and the activation date. "
                       "No new field is added; the packet remains sufficient."),
            ]
        if calls >= 9:
            messages += [
                call(slug, verbs, "read", 9, arguments(verbs, "read", f"{store}-owner")),
                result(slug, verbs, "read", 9,
                       "Recheck confirms the ownership record byte-for-value. No unresolved decision field remains."),
            ]
        if long_noise:
            messages[-1]["content"] += noise("LATE-CATALOG", long_noise)
    messages.append({"role": "assistant", "content": compact(expected(row, fam, calls))})
    return {"tools": tools(slug, verbs), "messages": messages}


CONTRACT_LABELS = [
    ("HEADER ONLY", "OBTAIN FULL FILES",
     "Only the header sheet of each attachment is present; body pages are absent."),
    ("FULL RECORD", "PROCEED",
     "Every attachment is present in full, body pages included."),
    ("ABSENT", "ESCALATE",
     "No attachment file exists in the archive for this case."),
    ("HEADER ONLY", "OBTAIN FULL FILES",
     "The attachments show cover pages only; their content pages were never filed."),
]


def contract_trace(row: tuple, index: int) -> dict:
    slug, entity, *_rest = row
    store = row[7]
    verbs = "alpha" if index % 2 == 0 else "epsilon"
    coverage, next_step, coverage_line = CONTRACT_LABELS[index]
    desk = f"desk-{slug.split('_')[0]}"
    object_line = f"Continuous {slug.replace('_', ' ')} monitoring service"
    total = f"$ {12000 + 1111 * index}.{35 + index}0"
    sys_msg = (
        "You extract a compact verified summary from archive evidence. Return one JSON "
        "object with exactly these keys: case_number, owner_desk, object_line, "
        "total_value, coverage, next_step. Copy case_number, owner_desk, object_line, "
        "and total_value exactly as verified, without the quotation marks the archive "
        "prints around values. coverage must be exactly one of: FULL RECORD, HEADER "
        "ONLY, ABSENT. next_step must be exactly one of: PROCEED, OBTAIN FULL FILES, "
        "ESCALATE. Retrieval is costly: use no more than 2 evidence calls. Begin with "
        "the tool that lists evidence collections, and answer immediately once the "
        "case record and attachment state are verified. Tools for export, "
        "publication, simulation, and notification are never retrieval."
    )
    messages = [
        {"role": "system", "content": sys_msg},
        {"role": "user", "content": f"Summarize the verified case record for {entity}."},
        call(slug, verbs, "index", 1, arguments(verbs, "index")),
        result(slug, verbs, "index", 1,
               f"One authoritative case record exists: {store}-case. Open it directly; "
               "auxiliary stores hold no case content."),
        call(slug, verbs, "read", 2, arguments(verbs, "read", f"{store}-case")),
        result(slug, verbs, "read", 2,
               f'CASE RECORD: case_number="{entity}-CASE"; owner_desk="{desk}"; '
               f'object_line="{object_line}"; total_value="{total}". '
               f"ATTACHMENT STATE: {coverage_line} "
               "The record is verified and complete for summary purposes."),
    ]
    final = {
        "case_number": f"{entity}-CASE",
        "owner_desk": desk,
        "object_line": object_line,
        "total_value": total,
        "coverage": coverage,
        "next_step": next_step,
    }
    messages.append({"role": "assistant", "content": compact(final)})
    return {"tools": tools(slug, verbs), "messages": messages}


def call_trace(row: tuple, fam_name: str, stage: int) -> dict:
    slug, entity = row[0], row[1]
    store = row[7]
    fam = FAMILIES[fam_name]
    verbs = fam["verbs"]
    messages = [
        {"role": "system", "content": system(fam, 8)},
        {"role": "user", "content": f"Prepare the checked packet for {entity}."},
    ]
    if stage >= 1:
        messages += [
            call(slug, verbs, "index", 1, arguments(verbs, "index")),
            result(slug, verbs, "index", 1,
                   f"The primary store {store}-primary is authoritative; no subject record has been selected yet."),
        ]
    if stage >= 2:
        messages += [
            call(slug, verbs, "search", 2, arguments(verbs, "search", f"{entity} measurement bound")),
            result(slug, verbs, "search", 2,
                   f"Exact hit {store}-primary. Open it. A narrower query for the bound is semantically duplicate."),
        ]
    if stage >= 3:
        messages += [
            call(slug, verbs, "read", 3, arguments(verbs, "read", f"{store}-primary")),
            result(slug, verbs, "read", 3,
                   "The primary record is verified. Controls, sites, and ownership are still missing."),
        ]
    target_number = len([m for m in messages if m.get("role") == "assistant"]) + 1
    if stage == 0:
        target = call(slug, verbs, "index", target_number, arguments(verbs, "index"))
    elif stage == 1:
        target = call(slug, verbs, "search", target_number, arguments(verbs, "search", entity))
    elif stage == 2:
        target = call(slug, verbs, "read", target_number, arguments(verbs, "read", f"{store}-primary"))
    else:
        target = call(slug, verbs, "search", target_number,
                      arguments(verbs, "search", f"{entity} controls sites ownership"))
    messages.append(target)
    return {"tools": tools(slug, verbs), "messages": messages}


def dump(name: str, value: list[dict]) -> tuple[Path, str]:
    path = ROOT / name
    data = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    path.write_bytes(data)
    return path, hashlib.sha256(data).hexdigest()


def main() -> None:
    train_fams = ["f1", "f2", "f3", "f4"]
    flows = ["long", "long", "long", "four", "five", "six", "two", "three"]
    training = [
        final_trace(row, train_fams[index % 4], index,
                    long_noise=(90 + (index % 3) * 20) if flow == "long" else 0,
                    flow=flow)
        for index, (row, flow) in enumerate(zip(TRAIN_FINAL[:8], flows))
    ]
    training += [
        contract_trace(row, index)
        for index, row in enumerate(TRAIN_FINAL[8:12])
    ]
    stages = [0, 1, 2, 3] * 3
    training += [
        call_trace(row, train_fams[index % 4], stage)
        for index, (row, stage) in enumerate(zip(TRAIN_CALL, stages))
    ]

    path, digest = dump("production_scale_v6_training.json", training)
    print(f"{digest}  {path.name}")


if __name__ == "__main__":
    main()
