#!/usr/bin/env python3
"""Offline validation for the EX-4 specification baseline."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

from common import ROOT, definition_rows, evidence_data, finding_data, load_data, spec_files, walk

HEX_ADDRESS = re.compile(r"^[0-9A-Fa-f]{2}(?: [0-9A-Fa-f]{2}){0,3}$")
LINK = re.compile(r"\[[^]]+\]\(([^)]+)\)")
STATUSES = {"confirmed", "assumed", "unknown"}
CLASSIFICATIONS = {"unknown", "hypothesis", "inferred", "documented", "observed", "replicated", "disputed"}


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def validate_address(value: Any, location: str, errors: list[str]) -> None:
    if not isinstance(value, str):
        fail(errors, f"{location}: address must be a quoted string")
        return
    if "/" in value or "…" in value or "..." in value:
        for part in re.split(r"\s*/\s*|\s*…\s*|\s*\.\.\.\s*", value):
            if part and not HEX_ADDRESS.fullmatch(part.strip()):
                fail(errors, f"{location}: invalid composite address {value!r}")
        return
    if not HEX_ADDRESS.fullmatch(value):
        fail(errors, f"{location}: invalid base-128 address {value!r}")
        return
    if any(int(part, 16) > 0x7F for part in value.split()):
        fail(errors, f"{location}: address digit outside 7-bit range")


def validate_schema_shape(data: Any, path: Path, errors: list[str]) -> None:
    if not isinstance(data, dict):
        fail(errors, f"{path}: top level must be an object")
        return
    for key in ("schema_version", "kind", "provenance"):
        if key not in data:
            fail(errors, f"{path}: missing {key}")
    if not isinstance(data.get("kind"), str) or not data.get("kind"):
        fail(errors, f"{path}: kind must be a non-empty string")
    provenance = data.get("provenance")
    if not isinstance(provenance, dict) or not isinstance(provenance.get("source"), str) or not isinstance(provenance.get("source_status"), str):
        fail(errors, f"{path}: provenance requires source and source_status")


def validate_against_schema(value: Any, schema: dict[str, Any], path: str, errors: list[str]) -> None:
    """Validate the small Draft 2020-12 subset used by the committed schemas."""
    expected = schema.get("type")
    type_ok = {
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
        "null": value is None,
    }
    if expected in type_ok and not type_ok[expected]:
        fail(errors, f"{path}: expected {expected}")
        return
    if "const" in schema and value != schema["const"]:
        fail(errors, f"{path}: expected constant {schema['const']!r}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            fail(errors, f"{path}: string is shorter than minLength")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            fail(errors, f"{path}: string does not match pattern")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                fail(errors, f"{path}: missing required property {key}")
        properties = schema.get("properties", {})
        for key, child in value.items():
            if key in properties:
                validate_against_schema(child, properties[key], f"{path}.{key}", errors)
            elif schema.get("additionalProperties") is False:
                fail(errors, f"{path}: unexpected property {key}")
    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        for index, child in enumerate(value):
            validate_against_schema(child, schema["items"], f"{path}[{index}]", errors)


def validate_definitions(modules: dict[str, Any], errors: list[str]) -> None:
    rows = definition_rows(modules)
    for row in rows:
        status = row.get("source_status")
        if status not in STATUSES:
            fail(errors, f"{row['domain']}:{row['family']}:{row['field']}: invalid source_status {status!r}")
        if "offset" in row and isinstance(row["offset"], str):
            validate_address(row["offset"], f"{row['domain']}:{row['field']}.offset", errors)
        encoding = row.get("encoding", "")
        ui = row.get("ui") if isinstance(row.get("ui"), dict) else {}
        if isinstance(encoding, str):
            nib = re.search(r"\bnib([234])\b", encoding)
            if nib and ui.get("nibbles") is not None and int(nib.group(1)) != ui["nibbles"]:
                fail(errors, f"{row['domain']}:{row['field']}: encoding/UI nibble width mismatch")
        if isinstance(ui.get("min"), (int, float)) and isinstance(ui.get("max"), (int, float)) and ui["min"] > ui["max"]:
            fail(errors, f"{row['domain']}:{row['field']}: minimum exceeds maximum")
        values = row.get("values")
        if values is not None:
            if isinstance(values, list) and len(values) != len(set(map(str, values))):
                fail(errors, f"{row['domain']}:{row['field']}: enumeration is not a unique list")
            elif isinstance(values, dict) and len(values) != len(set(values)):
                fail(errors, f"{row['domain']}:{row['field']}: enumeration keys are not unique")
    effects = modules.get("effects", {}).get("fx_params", {})
    for family, fields in effects.items():
        if not isinstance(fields, dict):
            fail(errors, f"effects:{family}: parameter group must be an object")
            continue
        offsets: dict[int, str] = {}
        for name, spec in fields.items():
            if not isinstance(spec, dict) or not isinstance(spec.get("offset"), int):
                continue
            if spec["offset"] in offsets:
                fail(errors, f"effects:{family}: duplicate offset {spec['offset']} for {offsets[spec['offset']]} and {name}")
            offsets[spec["offset"]] = name
            width = spec.get("length", 1)
            if not isinstance(width, int) or width < 1 or spec["offset"] + width > 355:
                fail(errors, f"effects:{family}:{name}: field exceeds 355-byte parameter block")


def validate_ids(errors: list[str]) -> None:
    findings = finding_data().get("findings", [])
    ids = [item.get("id") for item in findings]
    if len(ids) != len(set(ids)):
        fail(errors, "findings: duplicate identifiers")
    if any(not isinstance(item.get("id"), str) or not re.fullmatch(r"F-[0-9]{4}", item["id"]) for item in findings):
        fail(errors, "findings: invalid identifier")
    known = set(ids)
    for item in findings:
        if item.get("classification") not in CLASSIFICATIONS:
            fail(errors, f"{item.get('id')}: invalid classification")
        for related in item.get("related", []):
            if related not in known:
                fail(errors, f"{item.get('id')}: unknown related finding {related}")
    unknowns = load_data(ROOT / "research" / "unknowns.yaml").get("items", [])
    unknown_ids = [item.get("id") for item in unknowns]
    if len(unknown_ids) != len(set(unknown_ids)):
        fail(errors, "unknowns: duplicate identifiers")
    evidence = evidence_data().get("entries", [])
    if len({entry.get("field") for entry in evidence}) != len(evidence):
        fail(errors, "evidence overlay: duplicate fields")
    for entry in evidence:
        if entry.get("finding") not in known:
            fail(errors, f"evidence overlay: unknown finding {entry.get('finding')}")


def validate_links(errors: list[str]) -> None:
    for path in sorted(ROOT.rglob("*.md")):
        if ".git" in path.parts or "generated" in path.parts:
            continue
        for target in LINK.findall(path.read_text(encoding="utf-8")):
            target = target.split("#", 1)[0]
            if not target or target.startswith(("http:", "https:", "mailto:")):
                continue
            candidate = (path.parent / target).resolve()
            if not candidate.exists():
                fail(errors, f"{path.relative_to(ROOT)}: broken documentation link {target}")


def validate_private_material(errors: list[str]) -> None:
    forbidden_suffixes = {".syx", ".mid", ".midi"}
    forbidden_text = ("/home/wayne/", "hw:2,0,0", "WORTHY", "JOY", "TEMP CHECK", "personal email")
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or "generated" in path.parts:
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        if path.suffix.lower() in forbidden_suffixes:
            fail(errors, f"private material suffix present: {path.relative_to(ROOT)}")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for marker in forbidden_text:
            if marker in text:
                fail(errors, f"private-material marker {marker!r} in {path.relative_to(ROOT)}")


def main() -> int:
    errors: list[str] = []
    modules: dict[str, Any] = {}
    generic_schema = load_data(ROOT / "schema" / "spec.schema.json")
    findings_schema = load_data(ROOT / "schema" / "findings.schema.json")
    if generic_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(errors, "schema/spec.schema.json: not JSON Schema Draft 2020-12")
    if findings_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(errors, "schema/findings.schema.json: not JSON Schema Draft 2020-12")
    for path in spec_files():
        try:
            data = load_data(path)
        except Exception as exc:  # duplicate keys and malformed JSON/YAML subset
            fail(errors, f"{path.relative_to(ROOT)}: parse error: {exc}")
            continue
        validate_schema_shape(data, path.relative_to(ROOT), errors)
        validate_against_schema(data, generic_schema, str(path.relative_to(ROOT)), errors)
        for location, value in walk(data):
            if location and location[-1] in {"offset", "temporary_base", "first_stored_base", "stored_last_base"} and isinstance(value, str):
                validate_address(value, f"{path.relative_to(ROOT)}:{'.'.join(location)}", errors)
        modules[data.get("kind", path.stem.replace("-", "_"))] = data
    for path in (ROOT / "findings" / "index.yaml", ROOT / "findings" / "evidence.yaml", ROOT / "research" / "unknowns.yaml"):
        try:
            data = load_data(path)
            if path.name == "index.yaml":
                validate_against_schema(data, findings_schema, str(path.relative_to(ROOT)), errors)
        except Exception as exc:
            fail(errors, f"{path.relative_to(ROOT)}: parse error: {exc}")
    validate_definitions(modules, errors)
    validate_ids(errors)
    validate_links(errors)
    validate_private_material(errors)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"validated {len(spec_files())} spec modules, {len(definition_rows(modules))} mapped definitions, 20 findings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
