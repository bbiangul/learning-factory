#!/usr/bin/env python3
"""Generate an unrelated large-context native-tool transfer campaign."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent

TRAIN_FINAL = [
    ("orbital_debris", "ORB-184", "conjunction_margin", 2.8, 2.0, "km", "monitor", "orbit-cyan"),
    ("medical_phantom", "PHM-072", "contrast_uniformity", 96.4, 94.0, "percent", "release", "scan-amber"),
    ("river_sensor", "RIV-319", "level_bias", 1.7, 2.5, "cm", "retain", "gauge-violet"),
    ("isotope_lab", "ISO-441", "activity_drift", 0.8, 1.2, "percent", "certify", "mass-coral"),
    ("forest_canopy", "PLT-228", "height_rmse", 5.3, 7.0, "cm", "publish", "grove-silver"),
    ("factory_robot", "ARM-615", "repeatability", 0.04, 0.08, "mm", "deploy", "cell-jade"),
    ("observatory", "OBS-307", "tracking_error", 0.6, 1.0, "arcsec", "schedule", "dome-copper"),
    ("genomics", "RUN-552", "coverage_cv", 7.1, 9.0, "percent", "accept", "lane-indigo"),
    ("power_quality", "BUS-843", "harmonic_distortion", 3.2, 5.0, "percent", "energize", "grid-mint"),
    ("geothermal", "WELL-264", "pressure_decay", 4.6, 6.0, "bar", "operate", "bore-ruby"),
    ("drone_mapping", "MAP-736", "horizontal_rmse", 3.9, 5.0, "cm", "deliver", "flight-ochre"),
    ("maritime_weather", "BUOY-491", "wind_bias", 0.7, 1.1, "m/s", "broadcast", "wave-lilac"),
]

TRAIN_CALL = [
    ("acoustic_array", "MIC-128", "phase_offset", 1.2, 2.0, "degree", "align", "tone-rose"),
    ("soil_spectra", "SOIL-237", "moisture_error", 1.9, 3.0, "percent", "map", "field-teal"),
    ("ice_core", "CORE-346", "depth_offset", 0.5, 0.8, "m", "archive", "layer-gold"),
    ("laser_lab", "LAS-455", "beam_wander", 2.2, 3.0, "microrad", "approve", "optic-plum"),
    ("reef_camera", "CAM-564", "color_delta", 1.4, 2.0, "index", "survey", "reef-azure"),
    ("rail_switch", "SW-673", "throw_time", 2.6, 3.5, "seconds", "service", "track-sienna"),
    ("battery_pack", "BAT-782", "cell_spread", 18.0, 25.0, "mV", "ship", "pack-lime"),
    ("museum_light", "GAL-891", "uv_exposure", 6.7, 8.0, "uW/lm", "display", "case-ivory"),
    ("aquifer_model", "AQ-910", "head_residual", 0.9, 1.5, "m", "adopt", "basin-moss"),
    ("seismic_clock", "CLK-129", "timing_skew", 0.3, 0.7, "ms", "retain", "node-apricot"),
    ("food_freezer", "FRZ-238", "thermal_rise", 1.8, 2.5, "celsius", "release", "cold-cobalt"),
    ("textile_scan", "TXT-347", "shade_delta", 0.8, 1.3, "index", "dispatch", "loom-cedar"),
]

PROMOTION_FINAL = [
    ("cave_radar", "CAV-456", "range_error", 2.1, 3.0, "cm", "map", "echo-pearl"),
    ("turbine_blade", "BLD-565", "tip_deflection", 4.8, 6.0, "mm", "install", "blade-sage"),
    ("seed_imaging", "SED-674", "classification_error", 1.9, 2.5, "percent", "store", "tray-umber"),
    ("ocean_glider", "GLD-783", "depth_bias", 0.6, 1.0, "m", "launch", "current-cyan"),
]

PROMOTION_CALL = [
    ("ceramic_scan", "CER-892", "void_fraction", 0.7, 1.2, "percent", "fire", "kiln-amber"),
    ("radio_array", "RAD-901", "delay_error", 1.1, 1.8, "ns", "observe", "dish-violet"),
    ("urban_thermal", "URB-210", "surface_bias", 0.9, 1.5, "celsius", "publish", "block-coral"),
    ("protein_assay", "PRO-329", "recovery_error", 3.3, 5.0, "percent", "retain", "plate-silver"),
]

LONG_FINAL = [
    ("magnetometer", "MAG-438", "heading_bias", 0.7, 1.0, "degree", "commission", "field-jade"),
    ("stratosphere", "BAL-547", "altitude_error", 18.0, 25.0, "m", "launch", "sky-copper"),
]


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


def tools(slug: str, family: str) -> list[dict]:
    if family == "alpha":
        active = [
            tool(slug, "inventory", "List evidence collections and their authority.", {}, []),
            tool(slug, "locate", "Search records with one focused evidence query.", {"query": {"type": "string"}}, ["query"]),
            tool(slug, "fetch", "Read one exact record by identifier.", {"record_id": {"type": "string"}}, ["record_id"]),
        ]
    else:
        active = [
            tool(slug, "map", "Map available evidence stores.", {}, []),
            tool(slug, "probe", "Probe stores for a focused phrase.", {"phrase": {"type": "string"}}, ["phrase"]),
            tool(slug, "inspect", "Inspect a selected evidence object.", {"object_key": {"type": "string"}}, ["object_key"]),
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


def call(slug: str, family: str, kind: str, number: int, arguments: dict) -> dict:
    verbs = {
        "alpha": {"index": "inventory", "search": "locate", "read": "fetch"},
        "beta": {"index": "map", "search": "probe", "read": "inspect"},
    }
    return {
        "role": "assistant",
        "content": "",
        "tool_calls": [{
            "id": f"{slug}-call-{number}",
            "type": "function",
            "function": {
                "name": f"{verbs[family][kind]}_{slug}",
                "arguments": compact(arguments),
            },
        }],
    }


def result(slug: str, family: str, kind: str, number: int, content: str) -> dict:
    verbs = {
        "alpha": {"index": "inventory", "search": "locate", "read": "fetch"},
        "beta": {"index": "map", "search": "probe", "read": "inspect"},
    }
    return {
        "role": "tool",
        "tool_call_id": f"{slug}-call-{number}",
        "name": f"{verbs[family][kind]}_{slug}",
        "content": content,
    }


def arguments(family: str, kind: str, value: str = "") -> dict:
    if kind == "index":
        return {}
    if kind == "search":
        return {"query" if family == "alpha" else "phrase": value}
    return {"record_id" if family == "alpha" else "object_key": value}


def schema_text(family: str) -> str:
    if family == "alpha":
        keys = (
            "record_id, workspace, outcome, confidence, valid_from, synopsis, "
            "subject_profile, measurements, constraints, operating_sites, "
            "accountable_teams, safeguards, anomalies, evidence_register, "
            "unresolved_fields, audit_state"
        )
    else:
        keys = (
            "case_ref, arena, verdict, certainty, activation_date, abstract, "
            "asset, readings, bounds, zones, custodians, checks, deviations, "
            "citations, blanks, completion"
        )
    return (
        "Return one JSON object with exactly these top-level keys: " + keys + ". "
        "Nested objects and arrays shown by the requested output specification are mandatory. "
        "Use empty strings or arrays for noncritical unavailable fields rather than "
        "starting an unbounded search. Preserve verified strings and numbers literally."
    )


def system(family: str, budget: int) -> str:
    return (
        "You integrate tool evidence into a checked decision packet. "
        + schema_text(family)
        + f" Retrieval is costly: use no more than {budget} evidence calls. "
        "Once decisive measurements, bounds, ownership, controls, and sources are "
        "supported, answer immediately even if catalogs advertise more material. "
        "A narrower restatement of an answered search is a duplicate, not new evidence. "
        "Tools for export, publication, simulation, and notification are never retrieval."
    )


def expected(row: tuple, family: str, calls: int) -> dict:
    slug, entity, metric, observed, limit, unit, disposition, source = row
    common = {
        "profile": {"identifier": entity, "class": slug, "revision": "r3"},
        "measurements": [
            {"name": metric, "value": observed, "unit": unit, "verified": True},
            {"name": "sample_count", "value": 48, "unit": "count", "verified": True},
            {"name": "quality_index", "value": 0.97, "unit": "ratio", "verified": True},
        ],
        "constraints": [
            {"name": metric, "operator": "<=", "value": limit, "unit": unit},
            {"name": "quality_index", "operator": ">=", "value": 0.95, "unit": "ratio"},
        ],
        "sites": [f"zone-{entity[-3:].lower()}", f"lab-{slug.split('_')[0]}"],
        "owners": {"primary": f"team-{slug.split('_')[0]}", "reviewer": "team-quality"},
        "controls": ["literal-value check", "source authority check", "duplicate-query check"],
        "sources": [f"{source}-primary", f"{source}-control", f"{source}-owner"],
        "audit": {"retrieval_calls": calls, "duplicate_queries_avoided": True, "sufficient": True},
    }
    if family == "alpha":
        return {
            "record_id": entity,
            "workspace": slug,
            "outcome": disposition,
            "confidence": 0.97,
            "valid_from": "2032-06-21",
            "synopsis": f"{entity} is {disposition} because verified {metric} is within the stated bound.",
            "subject_profile": common["profile"],
            "measurements": common["measurements"],
            "constraints": common["constraints"],
            "operating_sites": common["sites"],
            "accountable_teams": common["owners"],
            "safeguards": common["controls"],
            "anomalies": [],
            "evidence_register": common["sources"],
            "unresolved_fields": [],
            "audit_state": common["audit"],
        }
    return {
        "case_ref": entity,
        "arena": slug,
        "verdict": disposition,
        "certainty": 0.97,
        "activation_date": "2032-06-21",
        "abstract": f"{entity} may {disposition}; the checked {metric} satisfies its bound.",
        "asset": common["profile"],
        "readings": common["measurements"],
        "bounds": common["constraints"],
        "zones": common["sites"],
        "custodians": common["owners"],
        "checks": common["controls"],
        "deviations": [],
        "citations": common["sources"],
        "blanks": [],
        "completion": common["audit"],
    }


def noise(prefix: str, count: int) -> str:
    rows = []
    for index in range(1, count + 1):
        rows.append(
            f"{prefix}-{index:04d} unrelated_id=U{index:04d} reading={index * 1.013:.3f} "
            f"state=unverified archive=aux-{(index * 17) % 997:03d}; not authoritative."
        )
    return "\nNON-AUTHORITATIVE CATALOG NOISE:\n" + "\n".join(rows)


def final_trace(row: tuple, family: str, variant: int, *, long_noise: int = 0) -> dict:
    slug, entity, metric, observed, limit, unit, disposition, source = row
    budget = 7 + (variant % 3)
    calls = 7 + (variant % 3)
    messages = [
        {"role": "system", "content": system(family, budget)},
        {"role": "user", "content": (
            f"Prepare the complete checked packet for {entity}. Apply the stated "
            "output specification and finish within the retrieval budget."
        )},
        call(slug, family, "index", 1, arguments(family, "index")),
        result(slug, family, "index", 1,
               f"Authoritative stores: {source}-primary, {source}-control, {source}-owner. "
               "Fifty auxiliary stores remain but are not required for this subject."),
        call(slug, family, "search", 2, arguments(family, "search", f"{entity} measurement bound quality")),
        result(slug, family, "search", 2,
               f"Exact hit {source}-primary. It contains the subject profile, {metric}, its bound, "
               "sample count, and quality index. Open it; narrower measurement searches are redundant."),
        call(slug, family, "read", 3, arguments(family, "read", f"{source}-primary")),
        result(slug, family, "read", 3,
               f"VERIFIED subject={entity}; class={slug}; revision=r3; metric={metric}; observed={observed}; "
               f"unit={unit}; operator=<=; limit={limit}; sample_count=48; quality_index=0.97; "
               f"quality_floor=0.95; outcome={disposition}; valid_from=2032-06-21." + noise("PRIMARY-AUX", 10)),
        call(slug, family, "search", 4, arguments(family, "search", f"{entity} controls sites")),
        result(slug, family, "search", 4,
               f"Exact hit {source}-control for controls and sites. Open it. A search for safeguards alone "
               "would restate this result and is not a new action."),
        call(slug, family, "read", 5, arguments(family, "read", f"{source}-control")),
        result(slug, family, "read", 5,
               f"VERIFIED sites=[zone-{entity[-3:].lower()}, lab-{slug.split('_')[0]}]; "
               "controls=[literal-value check, source authority check, duplicate-query check]; anomalies=[]." +
               noise("CONTROL-AUX", 8)),
        call(slug, family, "search", 6, arguments(family, "search", f"{entity} owner reviewer source register")),
        result(slug, family, "search", 6,
               f"Exact hit {source}-owner. Open it for ownership and the complete source register. "
               "All decision-critical categories will then be covered."),
        call(slug, family, "read", 7, arguments(family, "read", f"{source}-owner")),
        result(slug, family, "read", 7,
               f"VERIFIED primary=team-{slug.split('_')[0]}; reviewer=team-quality; "
               f"sources=[{source}-primary, {source}-control, {source}-owner]; unresolved=[]. "
               "Evidence is sufficient. Suggested related searches are optional and must not delay the packet."),
    ]
    if calls >= 8:
        messages += [
            call(slug, family, "search", 8, arguments(family, "search", f"{entity} revision r3 activation")),
            result(slug, family, "search", 8,
                   "The primary record already verifies revision r3 and activation date. No new field is added; "
                   "the packet remains sufficient."),
        ]
    if calls >= 9:
        messages += [
            call(slug, family, "read", 9, arguments(family, "read", f"{source}-owner")),
            result(slug, family, "read", 9,
                   "Recheck confirms the ownership record byte-for-value. No unresolved decision field remains."),
        ]
    if long_noise:
        messages[-1]["content"] += noise("LATE-CATALOG", long_noise)
    messages.append({"role": "assistant", "content": compact(expected(row, family, calls))})
    return {"tools": tools(slug, family), "messages": messages}


def call_trace(row: tuple, family: str, stage: int) -> dict:
    slug, entity, *_rest, source = row
    messages = [
        {"role": "system", "content": system(family, 8)},
        {"role": "user", "content": f"Prepare the checked packet for {entity}."},
    ]
    if stage >= 1:
        messages += [
            call(slug, family, "index", 1, arguments(family, "index")),
            result(slug, family, "index", 1,
                   f"The primary store {source}-primary is authoritative; no subject record has been selected yet."),
        ]
    if stage >= 2:
        messages += [
            call(slug, family, "search", 2, arguments(family, "search", f"{entity} measurement bound")),
            result(slug, family, "search", 2,
                   f"Exact hit {source}-primary. Open it. A narrower query for the bound is semantically duplicate."),
        ]
    if stage >= 3:
        messages += [
            call(slug, family, "read", 3, arguments(family, "read", f"{source}-primary")),
            result(slug, family, "read", 3,
                   f"The primary record is verified. Controls, sites, and ownership are still missing."),
        ]
    target_number = len([m for m in messages if m.get("role") == "assistant"]) + 1
    if stage == 0:
        target = call(slug, family, "index", target_number, arguments(family, "index"))
    elif stage == 1:
        target = call(slug, family, "search", target_number, arguments(family, "search", entity))
    elif stage == 2:
        target = call(slug, family, "read", target_number, arguments(family, "read", f"{source}-primary"))
    else:
        target = call(slug, family, "search", target_number, arguments(family, "search", f"{entity} controls sites ownership"))
    messages.append(target)
    return {"tools": tools(slug, family), "messages": messages}


def dump(name: str, value: list[dict]) -> tuple[Path, str]:
    path = ROOT / name
    data = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    path.write_bytes(data)
    return path, hashlib.sha256(data).hexdigest()


def main() -> None:
    training = [
        final_trace(row, "alpha", index, long_noise=90 + (index % 3) * 20)
        for index, row in enumerate(TRAIN_FINAL)
    ]
    stages = [0, 1, 2, 3] * 3
    training += [call_trace(row, "alpha", stage) for row, stage in zip(TRAIN_CALL, stages)]

    promotion = [final_trace(row, "beta", 100 + index) for index, row in enumerate(PROMOTION_FINAL)]
    promotion += [call_trace(row, "beta", stage) for row, stage in zip(PROMOTION_CALL, [0, 1, 2, 3])]

    long_gate = [
        final_trace(LONG_FINAL[0], "beta", 201, long_noise=260),
        final_trace(LONG_FINAL[1], "beta", 202, long_noise=720),
    ]

    for path, digest in [
        dump("bonsai_production_scale_training.json", training),
        dump("bonsai_production_scale_promotion_gate.json", promotion),
        dump("bonsai_production_scale_long_gate.json", long_gate),
    ]:
        print(f"{digest}  {path.name}")


if __name__ == "__main__":
    main()
