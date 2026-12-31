"""Small standard-library helpers for the offline specification tools."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


class DuplicateKeyError(ValueError):
    pass


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"duplicate key: {key}")
        result[key] = value
    return result


def load_data(path: Path) -> Any:
    """Load the repository's JSON-compatible YAML subset with duplicate rejection."""
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_pairs)


def dump_data(value: Any) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n"


def spec_files() -> list[Path]:
    return sorted((ROOT / "spec").glob("*.yaml"))


def walk(value: Any, path: tuple[str, ...] = ()):
    yield path, value
    if isinstance(value, dict):
        for key, child in value.items():
            yield from walk(child, path + (str(key),))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk(child, path + (str(index),))


def definition_rows(modules: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    def add_fields(domain: str, fields: Any, family: str = "") -> None:
        if not isinstance(fields, dict):
            return
        for name, value in fields.items():
            if not isinstance(value, dict):
                continue
            row = {"domain": domain, "family": family, "field": name, **value}
            rows.append(row)

    memory = modules.get("memory", {}).get("memory", {})
    add_fields("memory", memory.get("fields"))
    midi = modules.get("memory-midi", modules.get("midi", {})).get("memory_midi", {})
    add_fields("memory-midi", midi.get("fields"))
    assignments = modules.get("assignments", {}).get("assignments", {})
    add_fields("assignment", assignments.get("fields"))
    system = modules.get("system", {}).get("area", {})
    add_fields("system", system.get("fields"))
    effects = modules.get("effects", {}).get("fx_params", {})
    for family, fields in effects.items():
        if family == "_documentation":
            continue
        add_fields("effect", fields, family)
    return rows


REVISION_PATTERN = re.compile(r"^[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])\.[1-9][0-9]*$")


def load_revision() -> str:
    """Return the export revision stored in REVISION: an ISO date and a same-day counter, such as 2026-12-20.1.

    It is stored, not read from a clock, so generation stays deterministic. A maintainer bumps it whenever the
    exported content changes; tests refuse a changed export that keeps the committed revision.
    """
    value = (ROOT / "REVISION").read_text(encoding="utf-8").strip()
    if not REVISION_PATTERN.match(value):
        raise ValueError(f"REVISION {value!r} is not YYYY-MM-DD.N")
    return value


def finding_data() -> dict[str, Any]:
    return load_data(ROOT / "findings" / "index.yaml")


def intake_data() -> dict[str, Any]:
    return load_data(ROOT / "maintainers" / "ledger.yaml")


def evidence_data() -> dict[str, Any]:
    return load_data(ROOT / "findings" / "evidence.yaml")


def address_value(value: str | list[int] | tuple[int, ...]) -> int:
    """Decode a 3- or 4-digit base-128 address/offset."""
    digits = [int(part, 16) for part in value.split()] if isinstance(value, str) else [int(part) for part in value]
    if len(digits) not in (3, 4):
        raise ValueError(f"base-128 value needs 3 or 4 digits: {value!r}")
    if any(not 0 <= digit <= 0x7F for digit in digits):
        raise ValueError(f"base-128 digit outside 7-bit range: {value!r}")
    result = 0
    for digit in digits:
        result = result * 128 + digit
    return result


def format_address(value: int) -> str:
    if not isinstance(value, int) or value < 0 or value >= 128 ** 4:
        raise ValueError(f"address outside four-digit base-128 range: {value!r}")
    digits = []
    for power in (3, 2, 1, 0):
        divisor = 128 ** power
        digits.append((value // divisor) % 128)
    return " ".join(f"{digit:02X}" for digit in digits)


def normalized_offset(raw_offset: Any) -> dict[str, Any]:
    """Normalize a source offset while retaining repeated-address definitions."""
    if isinstance(raw_offset, str):
        if "/" in raw_offset or "…" in raw_offset or "..." in raw_offset:
            parts = [part.strip() for part in re.split(r"\s*/\s*|\s*…\s*|\s*\.\.\.\s*", raw_offset) if part.strip()]
            return {"representation": "composite", "digits": raw_offset, "parts": parts, "width_bytes": None}
        return {"representation": "base128", "digits": raw_offset, "numeric": address_value(raw_offset), "width_bytes": len(raw_offset.split())}
    if isinstance(raw_offset, dict):
        calculated_end = address_value(raw_offset["start"]) + address_value(raw_offset["stride"]) * (raw_offset["count"] - 1)
        width = len(raw_offset["start"].split())
        encoded = format_address(calculated_end).split()
        calculated_end_text = " ".join(encoded[-width:])
        return {
            "representation": "repeated-base128",
            "addressing": raw_offset["addressing"],
            "start": raw_offset["start"],
            "start_numeric": address_value(raw_offset["start"]),
            "count": raw_offset["count"],
            "stride": raw_offset["stride"],
            "stride_numeric": address_value(raw_offset["stride"]),
            "end": raw_offset["end"],
            "end_numeric": address_value(raw_offset["end"]),
            "calculated_end": calculated_end_text,
            "calculated_end_numeric": calculated_end,
            "width_bytes": len(raw_offset["start"].split()),
        }
    return {"representation": "relative-bytes", "numeric": raw_offset, "width_bytes": 1}


def checksum(body: list[int] | tuple[int, ...]) -> int:
    if any(not isinstance(byte, int) or not 0 <= byte <= 0x7F for byte in body):
        raise ValueError("checksum body must contain seven-bit integers")
    return (-sum(body)) & 0x7F


def evidence_index() -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {}
    for entry in evidence_data().get("entries", []):
        result.setdefault(entry.get("definition_ref", ""), []).append(entry)
    return result


def definition_reference_set(modules: dict[str, Any]) -> set[str]:
    refs = {f"{row['domain']}:{row['family']}:{row['field']}" if row["family"] else f"{row['domain']}:{row['field']}" for row in definition_rows(modules)}
    refs.update({f"memory-header:FX{slot}:{field}" for slot in range(1, 5) for field in ("ON/OFF", "TYPE")})
    refs.add("interpretation:routing.layout_code")
    return refs


def special_values(ui: dict[str, Any], tables: dict[str, Any]) -> dict[str, str] | None:
    """Return raw values that carry a label of their own outside the numeric range (OFF, note lengths).

    Derived from the structured ``ui.off`` and ``ui.notes`` source fields, never from encoding prose.
    """
    result: dict[str, str] = {}
    if isinstance(ui.get("off"), int):
        result[str(ui["off"])] = "OFF"
    notes = ui.get("notes")
    if isinstance(notes, dict):
        labels = tables[notes["table"]]["values"]
        for index, label in enumerate(reversed(labels) if notes.get("reverse") else labels):
            result[str(notes["from"] + index)] = label
    return result or None


def interpretation_of(row: dict[str, Any], evidence: list[dict[str, Any]]) -> tuple[str, str]:
    """(status, basis) of the specification's reading of a field.

    A status written in the module is a decision and wins. Otherwise a field is `correlated` when it was read on a pedal and
    its value matched what the panel showed or the pedal sent, which is what the evidence overlay records as semantic
    confidence. Deriving this keeps the label from falling behind the evidence. All else rests on the source alone.
    """
    if "interpretation_status" in row:
        return row["interpretation_status"], "decision"
    if any(e.get("semantic_confidence") == "correlated" and e.get("host_read") in {"verified", "observed", "replicated"} for e in evidence):
        return "correlated", "evidence"
    return "source_only", "source"


def normalized_definitions(modules: dict[str, Any]) -> list[dict[str, Any]]:
    """Return stable field-level records for clients and coverage, with evidence joined by reference."""
    joined = evidence_index()
    origins = modules.get("provenance", {}).get("field_origins", {})
    tables = modules.get("enumerations", {}).get("tables", {})
    result = []
    for row in definition_rows(modules):
        source_id = f"{row['domain']}:{row['family']}:{row['field']}" if row["family"] else f"{row['domain']}:{row['field']}"
        raw_offset = row.get("offset")
        if isinstance(raw_offset, (str, dict)):
            offset = normalized_offset(raw_offset)
            space = "preset-relative" if row["domain"] == "memory" else "system-relative"
        else:
            offset = {"representation": "relative-bytes", "numeric": raw_offset, "width_bytes": 1}
            space = {"memory-midi": "memory-midi-record", "assignment": "assignment-record", "effect": "effect-parameter-block"}.get(row["domain"], row["domain"])
        ui = row.get("ui") if isinstance(row.get("ui"), dict) else {}
        width = row.get("length") or ui.get("nibbles") or 1      # one nibble per byte on the wire
        display_range = ui.get("min"), ui.get("max")
        if display_range == (None, None) and isinstance(row.get("range"), list) and len(row["range"]) == 2:
            display_range = tuple(row["range"])
        raw_range = None
        if display_range != (None, None) and all(isinstance(item, (int, float)) for item in display_range):
            scale = ui.get("scale", 1)
            add = ui.get("add", 0)
            if isinstance(scale, (int, float)) and scale != 0 and isinstance(add, (int, float)):
                raw_range = [display_range[0] / scale + add, display_range[1] / scale + add]
        encoding = {
            "name": row.get("encoding", "unknown"),
            "width_bytes": width,
            "nibbles": ui.get("nibbles"),
            "display_range": list(display_range) if display_range != (None, None) else None,
            "raw_range": raw_range,
            "enumeration": row.get("values"),
            "special_values": special_values(ui, tables),
        }
        interpretation_status, basis = interpretation_of(row, joined.get(source_id, []))
        module_kind = {"memory": "memory", "memory-midi": "memory-midi", "assignment": "assignments", "effect": "effects", "system": "system"}.get(row["domain"], row["domain"])
        item = {
            "id": source_id,
            "domain": row["domain"],
            "family": row["family"],
            "field": row["field"],
            "address": {"space": space, "offset": offset, "width_bytes": width},
            "encoding": encoding,
            "condition": row.get("condition") or ({"only_for": row["only_for"]} if "only_for" in row else None),
            "source_claim": {"status": row.get("source_status"), "source": modules.get(module_kind, {}).get("provenance", {}).get("source"),
                             "origin": origins.get("exceptions", {}).get(source_id, origins.get("default"))},
            "interpretation": {"status": interpretation_status, "basis": basis, "authoritative": row.get("authoritative", interpretation_status != "contradicted"), "superseded_by": row.get("superseded_by"), "uncertainty": row.get("uncertainty")},
            "evidence_refs": [{"finding": e.get("finding"), "field": e.get("field"), "scope": e.get("scope")} for e in joined.get(source_id, [])],
        }
        result.append(item)
    return sorted(result, key=lambda item: item["id"])
