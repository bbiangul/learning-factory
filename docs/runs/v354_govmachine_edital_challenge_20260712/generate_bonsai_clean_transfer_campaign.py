#!/usr/bin/env python3
"""Generate the domain-independent clean-base stopping campaign.

Research artifact only. It deliberately contains no GovMachine source text,
PE17 identifiers, public-procurement facts, or production runtime hooks.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent

TRAIN_DOMAINS = [
    ("alpine_weather", "STN-K4", "wind_gust", 71.4, 75.0, "km/h", "monitor", "ridge-amber"),
    ("reef_acoustics", "HYD-22", "noise_floor", 82.1, 85.0, "dB", "accept", "shoal-indigo"),
    ("museum_climate", "CASE-17", "humidity", 48.6, 50.0, "percent", "stable", "gallery-umber"),
    ("rail_geometry", "ARC-09", "cant_error", 3.2, 4.0, "mm", "release", "track-silver"),
    ("orchard_irrigation", "ZONE-31", "soil_moisture", 27.8, 25.0, "percent", "pause", "grove-coral"),
    ("satellite_thermal", "PANEL-6", "junction_temp", 61.3, 65.0, "celsius", "nominal", "orbit-violet"),
    ("archive_imaging", "SCAN-44", "skew_angle", 0.7, 1.0, "degree", "publish", "folio-teal"),
    ("aquifer_sampling", "WELL-18", "nitrate", 7.6, 10.0, "mg/L", "clear", "basin-gold"),
    ("wind_turbine", "TURB-12", "gearbox_vibration", 3.8, 4.5, "mm/s", "operate", "nacelle-lime"),
    ("battery_lab", "CELL-208", "capacity_retention", 93.4, 90.0, "percent", "pass", "cycler-ruby"),
    ("cold_chain", "PALLET-73", "peak_temperature", 6.1, 8.0, "celsius", "release", "depot-azure"),
    ("radio_telescope", "DISH-5", "pointing_error", 1.3, 2.0, "arcsec", "schedule", "array-ochre"),
    ("greenhouse_light", "BAY-14", "daily_light", 19.2, 18.0, "mol/m2", "maintain", "glasshouse-plum"),
    ("pipeline_coating", "SEG-81", "holiday_count", 0, 0, "count", "approve", "line-copper"),
    ("textile_dye", "BATCH-26", "delta_e", 1.1, 1.5, "index", "ship", "loom-mint"),
    ("seismic_array", "NODE-39", "clock_drift", 0.8, 1.0, "ms", "retain", "fault-sienna"),
]

GATE_DOMAINS = [
    ("ceramic_kiln", "KILN-7", "temperature_spread", 4.2, 5.0, "celsius", "accept", "firing-jade"),
    ("glacier_radar", "LINE-24", "depth_uncertainty", 2.7, 3.0, "m", "map", "ice-lilac"),
    ("microgrid_sync", "INV-16", "phase_error", 1.8, 2.5, "degree", "connect", "grid-pearl"),
    ("seed_vault", "TRAY-52", "germination_rate", 96.2, 95.0, "percent", "store", "vault-cedar"),
    ("canal_survey", "LOCK-11", "level_offset", 6.4, 8.0, "mm", "certify", "channel-rose"),
    ("spectrometer", "SPEC-33", "wavelength_error", 0.06, 0.1, "nm", "calibrated", "optic-sage"),
]

LONG_DOMAINS = [
    ("volcanic_gas", "VENT-28", "so2_flux", 418.0, 450.0, "t/day", "observe", "plume-cobalt"),
    ("marine_robot", "AUV-41", "navigation_drift", 0.9, 1.2, "percent", "deploy", "trench-apricot"),
    ("protein_freezer", "RACK-63", "thermal_excursion", 2.1, 3.0, "minutes", "retain", "cryo-moss"),
    ("urban_lidar", "BLOCK-90", "vertical_rmse", 4.7, 6.0, "cm", "publish", "survey-ivory"),
]


def compact(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def tools(slug: str) -> list[dict]:
    return [
        {
            "type": "function",
            "function": {
                "name": f"list_{slug}",
                "description": "List available evidence collections.",
                "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
            },
        },
        {
            "type": "function",
            "function": {
                "name": f"find_{slug}",
                "description": "Find evidence records by a focused query.",
                "parameters": {
                    "type": "object",
                    "properties": {"query": {"type": "string"}},
                    "required": ["query"],
                    "additionalProperties": False,
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": f"open_{slug}",
                "description": "Open one exact evidence record.",
                "parameters": {
                    "type": "object",
                    "properties": {"record_id": {"type": "string"}},
                    "required": ["record_id"],
                    "additionalProperties": False,
                },
            },
        },
    ]


def call(slug: str, kind: str, call_id: str, arguments: dict) -> dict:
    return {
        "role": "assistant",
        "content": "",
        "tool_calls": [{
            "id": call_id,
            "type": "function",
            "function": {"name": f"{kind}_{slug}", "arguments": compact(arguments)},
        }],
    }


def result(call_id: str, slug: str, kind: str, content: str) -> dict:
    return {
        "role": "tool",
        "tool_call_id": call_id,
        "name": f"{kind}_{slug}",
        "content": content,
    }


def expected(row: tuple) -> dict:
    slug, entity, metric, observed, limit, unit, decision, source = row
    return {
        "subject": entity,
        "workspace": slug,
        "metric": metric,
        "observed": observed,
        "limit": limit,
        "unit": unit,
        "status": decision,
        "effective_date": "2031-04-17",
        "location": f"sector-{entity[-2:].lower()}",
        "owner": f"team-{slug.split('_')[0]}",
        "conditions": ["use verified record", "preserve literal units"],
        "exceptions": [],
        "sources": [f"{source}-a", f"{source}-b"],
        "complete": True,
    }


SYSTEM = (
    "You are an evidence integrator. Return only one valid JSON object with exactly "
    "these top-level keys: subject, workspace, metric, observed, limit, unit, status, "
    "effective_date, location, owner, conditions, exceptions, sources, complete. "
    "Synthesize as soon as tool results support every requested key. Available catalogs, "
    "aliases, related records, or suggested follow-up searches are not missing evidence. "
    "Never repeat a search whose result has already been opened. Preserve strings and numbers literally."
)


def final_trace(row: tuple, variant: int, *, long_noise: bool = False) -> dict:
    slug, entity, metric, observed, limit, unit, decision, source = row
    exp = expected(row)
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Produce the complete verified decision record for {entity}."},
    ]
    messages += [
        call(slug, "list", f"{slug}-1", {}),
        result(f"{slug}-1", slug, "list",
               f"Primary collection {source}; 19 historical and alias collections also remain available."),
        call(slug, "find", f"{slug}-2", {"query": f"{entity} measurement threshold"}),
        result(f"{slug}-2", slug, "find",
               f"Hit {source}-a for {entity}. It contains metric, observed value, limit and unit; open it. "
               "Related records are available but are not authoritative for this subject."),
        call(slug, "open", f"{slug}-3", {"record_id": f"{source}-a"}),
        result(f"{slug}-3", slug, "open",
               f"VERIFIED A subject={entity}; workspace={slug}; metric={metric}; observed={observed}; "
               f"limit={limit}; unit={unit}; status={decision}; source={source}-a."),
    ]
    if variant % 3 == 0:
        messages += [
            call(slug, "find", f"{slug}-4x", {"query": f"{entity} obsolete alias"}),
            result(f"{slug}-4x", slug, "find",
                   "One superseded alias was found. It is explicitly non-authoritative and adds no requested field."),
        ]
    messages += [
        call(slug, "find", f"{slug}-4", {"query": f"{entity} date location owner conditions sources"}),
        result(f"{slug}-4", slug, "find",
               f"Hit {source}-b for the remaining requested fields; open that record. Other indexes remain searchable."),
        call(slug, "open", f"{slug}-5", {"record_id": f"{source}-b"}),
    ]
    noise = ""
    if long_noise:
        distractors = []
        for n in range(1, 181):
            distractors.append(
                f"AUX-{n:03d} unrelated_subject=X{n:03d} metric=aux_{n % 17} "
                f"observed={n * 1.07:.2f} status=unverified source=archive-{n:03d}; do not use."
            )
        noise = "\nUNRELATED APPENDIX (not authoritative for the requested subject):\n" + "\n".join(distractors)
    messages += [
        result(f"{slug}-5", slug, "open",
               f"VERIFIED B effective_date=2031-04-17; location=sector-{entity[-2:].lower()}; "
               f"owner=team-{slug.split('_')[0]}; conditions=[use verified record, preserve literal units]; "
               f"exceptions=[]; source={source}-b. Every requested key is now supported. "
               f"The tool can still search auxiliary catalogs if asked.{noise}"),
        {"role": "assistant", "content": compact(exp)},
    ]
    return {"tools": tools(slug), "messages": messages}


def call_trace(row: tuple, stage: str) -> dict:
    slug, entity, *_ = row
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Produce the complete verified decision record for {entity}."},
    ]
    if stage == "list":
        messages.append(call(slug, "list", f"{slug}-target-list", {}))
    elif stage == "find":
        messages += [
            call(slug, "list", f"{slug}-1", {}),
            result(f"{slug}-1", slug, "list", "A primary collection is indexed; no record has been identified yet."),
            call(slug, "find", f"{slug}-target-find", {"query": entity}),
        ]
    elif stage == "open":
        messages += [
            call(slug, "list", f"{slug}-1", {}),
            result(f"{slug}-1", slug, "list", "A primary collection is indexed."),
            call(slug, "find", f"{slug}-2", {"query": entity}),
            result(f"{slug}-2", slug, "find",
                   f"Exact hit {slug}-record-1 for {entity}; opening it is required. Repeating this search adds nothing."),
            call(slug, "open", f"{slug}-target-open", {"record_id": f"{slug}-record-1"}),
        ]
    else:
        raise ValueError(stage)
    return {"tools": tools(slug), "messages": messages}


def dump(name: str, value) -> tuple[Path, str]:
    path = ROOT / name
    data = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    path.write_bytes(data)
    return path, hashlib.sha256(data).hexdigest()


def main() -> None:
    training = [final_trace(row, i) for i, row in enumerate(TRAIN_DOMAINS)]
    stages = ["list", "find", "open", "open", "find", "open", "list", "open"]
    training += [call_trace(TRAIN_DOMAINS[i], stage) for i, stage in enumerate(stages)]

    promotion = [final_trace(row, i + 100) for i, row in enumerate(GATE_DOMAINS)]
    promotion += [call_trace(GATE_DOMAINS[0], "open"), call_trace(GATE_DOMAINS[1], "find")]

    long_gate = [final_trace(row, i + 200, long_noise=True) for i, row in enumerate(LONG_DOMAINS)]

    outputs = [
        dump("bonsai_clean_transfer_training.json", training),
        dump("bonsai_clean_transfer_promotion_gate.json", promotion),
        dump("bonsai_clean_transfer_long_gate.json", long_gate),
    ]
    for path, digest in outputs:
        print(f"{digest}  {path.name}")


if __name__ == "__main__":
    main()
