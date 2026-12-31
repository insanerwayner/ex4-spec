#!/usr/bin/env python3
"""Offline validation for the EX-4 specification baseline."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import Any

from common import ROOT, REVISION_PATTERN, address_value, definition_reference_set, definition_rows, evidence_data, finding_data, load_data, normalized_definitions, spec_files, walk

try:
    from jsonschema import Draft202012Validator
except ImportError:  # optional offline dependency
    Draft202012Validator = None

HEX_ADDRESS = re.compile(r"^[0-9A-Fa-f]{2}(?: [0-9A-Fa-f]{2}){0,3}$")
LINK = re.compile(r"\[[^]]+\]\(([^)]+)\)")
STATUSES = {"confirmed", "assumed", "unknown", "documented", "upstream-derived", "observed", "supported", "known-unknown", "independently documented", "observed; supported but not fully verified"}
CLASSIFICATIONS = {"unknown", "hypothesis", "inferred", "documented", "observed", "replicated", "disputed"}
INTERPRETATIONS = {"source_only", "supported", "observed", "correlated", "inferred", "contradicted", "disputed", "unknown"}
EVIDENCE_STATUSES = {"not_tested", "documented", "observed", "correlated", "supported", "inferred", "verified", "contradicted", "disputed", "replicated", "unknown"}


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
    try:
        address_value(value)
    except ValueError as exc:
        fail(errors, f"{location}: {exc}")


def validate_offset(value: Any, location: str, errors: list[str]) -> None:
    """Validate scalar offsets and the explicit repeated-address form."""
    if isinstance(value, str):
        validate_address(value, location, errors)
        return
    if isinstance(value, int) and not isinstance(value, bool):
        if value < 0:
            fail(errors, f"{location}: relative offset must not be negative")
        return
    if not isinstance(value, dict):
        fail(errors, f"{location}: offset must be a string, integer, or repeated-address object")
        return
    required = ("addressing", "start", "count", "stride", "end")
    for key in required:
        if key not in value:
            fail(errors, f"{location}: repeated address missing {key}")
    if value.get("addressing") != "base128":
        fail(errors, f"{location}.addressing: expected 'base128'")
    for key in ("start", "stride", "end"):
        if key in value:
            validate_address(value[key], f"{location}.{key}", errors)
    count = value.get("count")
    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        fail(errors, f"{location}.count: expected a positive integer")
    if all(key in value and isinstance(value[key], str) for key in ("start", "stride", "end")) and isinstance(count, int) and count >= 1:
        try:
            expected_end = address_value(value["start"]) + address_value(value["stride"]) * (count - 1)
            if expected_end != address_value(value["end"]):
                fail(errors, f"{location}: end does not equal start + stride * (count - 1)")
        except ValueError:
            pass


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
        patterns = [(re.compile(pattern), child) for pattern, child in schema.get("patternProperties", {}).items()]
        for key, child in value.items():
            if key in properties:
                validate_against_schema(child, properties[key], f"{path}.{key}", errors)
            else:
                matched = False
                for pattern, pattern_schema in patterns:
                    if pattern.search(key):
                        matched = True
                        validate_against_schema(child, pattern_schema, f"{path}.{key}", errors)
                if not matched and schema.get("additionalProperties") is False:
                    fail(errors, f"{path}: unexpected property {key}")
    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        for index, child in enumerate(value):
            validate_against_schema(child, schema["items"], f"{path}[{index}]", errors)


def validate_draft_schema(value: Any, schema: dict[str, Any], path: str, errors: list[str]) -> bool:
    if Draft202012Validator is None:
        return False
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    for error in sorted(validator.iter_errors(value), key=lambda item: list(item.path)):
        location = ".".join(str(part) for part in error.path)
        fail(errors, f"{path}{'.' + location if location else ''}: {error.message}")
    return True


def validate_definitions(modules: dict[str, Any], errors: list[str]) -> None:
    rows = definition_rows(modules)
    finding_ids = {item.get("id") for item in finding_data().get("findings", [])}
    unknown_ids = {item.get("id") for item in load_data(ROOT / "research" / "unknowns.yaml").get("items", [])}
    for row in rows:
        status = row.get("source_status")
        if status not in STATUSES:
            fail(errors, f"{row['domain']}:{row['family']}:{row['field']}: invalid source_status {status!r}")
        if "offset" in row:
            validate_offset(row["offset"], f"{row['domain']}:{row['field']}.offset", errors)
        interpretation = row.get("interpretation_status", "source_only")
        if interpretation not in INTERPRETATIONS:
            fail(errors, f"{row['domain']}:{row['family']}:{row['field']}: invalid interpretation_status {interpretation!r}")
        if interpretation == "contradicted" and row.get("authoritative", False):
            fail(errors, f"{row['domain']}:{row['family']}:{row['field']}: contradicted definition cannot be authoritative")
        for reference in row.get("evidence_refs", []):
            if reference not in finding_ids and reference not in unknown_ids:
                fail(errors, f"{row['domain']}:{row['family']}:{row['field']}: unknown evidence reference {reference}")
        encoding = row.get("encoding", "")
        ui = row.get("ui") if isinstance(row.get("ui"), dict) else {}
        if isinstance(encoding, str):
            nib = re.search(r"\bnib([234])\b", encoding)
            if nib and ui.get("nibbles") is not None and int(nib.group(1)) != ui["nibbles"]:
                fail(errors, f"{row['domain']}:{row['field']}: encoding/UI nibble width mismatch")
        if isinstance(ui.get("min"), (int, float)) and isinstance(ui.get("max"), (int, float)) and ui["min"] > ui["max"]:
            fail(errors, f"{row['domain']}:{row['field']}: minimum exceeds maximum")
        limits = row.get("range")
        if isinstance(limits, list) and len(limits) == 2 and all(isinstance(item, (int, float)) for item in limits) and limits[0] > limits[1]:
            fail(errors, f"{row['domain']}:{row['field']}: range minimum exceeds maximum")
        values = row.get("values")
        if values is not None:
            if isinstance(values, list) and len(values) != len(set(map(str, values))):
                fail(errors, f"{row['domain']}:{row['field']}: enumeration is not a unique list")
            elif isinstance(values, dict) and len(values) != len(set(values)):
                fail(errors, f"{row['domain']}:{row['field']}: enumeration keys are not unique")
        if "only_for" in row and (not isinstance(row["only_for"], list) or not row["only_for"]):
            fail(errors, f"{row['domain']}:{row['field']}: conditional only_for must be a non-empty list")
    effects = modules.get("effects", {}).get("fx_params", {})
    for family, fields in effects.items():
        if family == "_documentation":
            continue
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
    for item in normalized_definitions(modules):
        nibbles, width = item["encoding"]["nibbles"], item["address"]["width_bytes"]
        if nibbles and nibbles != width:
            fail(errors, f"{item['id']}: {nibbles} nibbles take {nibbles} bytes, not {width}")
    grouped: dict[tuple[str, str], list[tuple[int, int, dict[str, Any]]]] = {}
    for row in rows:
        if not isinstance(row.get("offset"), int):
            continue
        width = row.get("length", 1)
        if not isinstance(width, int) or width < 1:
            fail(errors, f"{row['domain']}:{row['field']}: width must be a positive integer")
            continue
        grouped.setdefault((row["domain"], row["family"]), []).append((row["offset"], row["offset"] + width, row))
    for (domain, family), spans in grouped.items():
        for index, (start, end, left) in enumerate(spans):
            for other_start, other_end, right in spans[index + 1:]:
                if max(start, other_start) >= min(end, other_end):
                    continue
                # A contradicted, non-authoritative row keeps its source offset for traceability and may overlap its replacement.
                if any(item.get("interpretation_status") == "contradicted" or item.get("authoritative") is False for item in (left, right)):
                    continue
                left_conditions = set(left.get("only_for", []))
                right_conditions = set(right.get("only_for", []))
                if left_conditions and right_conditions and left_conditions.isdisjoint(right_conditions):
                    continue
                fail(errors, f"{domain}:{family}: context-overlapping fields {left['field']} and {right['field']}")


def validate_answers(errors: list[str]) -> None:
    """Questions that were answered later name existing, later findings, and are not listed as open any more."""
    findings = {item.get("id"): item for item in finding_data().get("findings", [])}
    for key, item in findings.items():
        for answer in item.get("answered_later", []):
            by = answer.get("answered_by", [])
            if not by or any(ref not in findings or ref <= key for ref in by):
                fail(errors, f"{key}: answered_later needs findings that exist and are later, not {by}")
            if answer.get("question") in item.get("remaining_unknowns", []):
                fail(errors, f"{key}: {answer['question']!r} is both open and answered")
    unknowns = load_data(ROOT / "research" / "unknowns.yaml")
    for item in unknowns.get("items", []):
        settled = item.get("settled")
        if "needs_vocabulary" in unknowns and (not all(item.get(key) for key in ("question", "known")) or item.get("needs") not in unknowns["needs_vocabulary"]
                                               or not settled and not item.get("next") or any(ref not in findings for ref in item.get("related_findings", []))):
            fail(errors, f"{item.get('id')}: needs a question, what is known, what it takes, a next step, and existing findings")
        if settled is not None and (not settled.get("answer") or not settled.get("by") or any(ref not in findings for ref in settled["by"])):
            fail(errors, f"{item.get('id')}: settled needs an answer and existing findings")


def validate_evidence(modules: dict[str, Any], errors: list[str]) -> None:
    evidence = evidence_data()
    known_findings = {item.get("id") for item in finding_data().get("findings", [])}
    refs = definition_reference_set(modules)
    entries = evidence.get("entries", [])
    if len({entry.get("field") for entry in entries}) != len(entries):
        fail(errors, "evidence overlay: duplicate public field identifiers")
    for entry in entries:
        ref = entry.get("definition_ref")
        if ref not in refs:
            fail(errors, f"evidence overlay: unknown definition reference {ref!r}")
        if entry.get("finding") not in known_findings:
            fail(errors, f"evidence overlay: unknown finding {entry.get('finding')}")
        for axis in evidence.get("axes", []):
            allowed = STATUSES if axis == "source_status" else EVIDENCE_STATUSES
            if entry.get(axis) not in allowed:
                fail(errors, f"evidence overlay: {entry.get('field')} has invalid {axis} status")
        if entry.get("host_temporary_write") == "verified" and entry.get("host_read") not in {"verified", "replicated"}:
            fail(errors, f"evidence overlay: host write without host read for {entry.get('field')}")
        condition = entry.get("condition")
        if condition is not None and (not isinstance(condition, dict) or not isinstance(condition.get("slot", 1), int) or not 1 <= condition.get("slot", 1) <= 4):
            fail(errors, f"evidence overlay: invalid conditional context for {entry.get('field')}")
        if entry.get("front_panel_observation") == "observed" and entry.get("host_temporary_write") == "not_tested":
            continue
    for item in normalized_definitions(modules):
        window = item["encoding"]["raw_range"]
        for raw in item["encoding"]["special_values"] or {}:
            if window is not None and window[0] <= int(raw) <= window[1]:
                fail(errors, f"{item['id']}: special value {raw} lies inside the declared raw range")
    if len(normalized_definitions(modules)) != len(definition_rows(modules)):
        fail(errors, "normalized definitions: source/template join lost definitions")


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
    for path in project_files():
        if path.suffix != ".md":
            continue
        for target in LINK.findall(path.read_text(encoding="utf-8")):
            target = target.split("#", 1)[0]
            if not target or target.startswith(("http:", "https:", "mailto:")):
                continue
            candidate = (path.parent / target).resolve()
            if not candidate.exists():
                fail(errors, f"{path.relative_to(ROOT)}: broken documentation link {target}")


def project_files() -> list[Path]:
    """Every file of the project. Git's own folder, made files and Python environments, whatever they are called, are not part of it."""
    found = []
    for folder, folders, files in os.walk(ROOT):
        folders[:] = [name for name in folders if name not in (".git", "generated") and not (Path(folder) / name / "pyvenv.cfg").exists()]
        found += [Path(folder) / name for name in files]
    return sorted(found)


def validate_private_material(errors: list[str]) -> None:
    forbidden_suffixes = {".syx", ".mid", ".midi"}
    # Signs of somebody's own computer. The tests hold made-up ones. Names of your own go into .privacy-denylist, which Git ignores.
    forbidden = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+|\bhw:\d")
    denylist_path = ROOT / ".privacy-denylist"
    denylist = []
    if denylist_path.exists():
        denylist = [line.strip() for line in denylist_path.read_text(encoding="utf-8").splitlines() if line.strip() and not line.lstrip().startswith("#")]
    for path in project_files():
        if path.name == ".git" or path == denylist_path:
            continue
        if path.suffix.lower() in forbidden_suffixes:
            fail(errors, f"private material suffix present: {path.relative_to(ROOT)}")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        found = forbidden.search(text) if "tests" not in path.parts else None
        if found:
            fail(errors, f"private-material marker {found.group()!r} in {path.relative_to(ROOT)}")
        for marker in denylist:
            try:
                matched = re.search(marker, text)
            except re.error:
                matched = marker in text
            if matched:
                fail(errors, f"local privacy deny-list marker {marker!r} in {path.relative_to(ROOT)}")


def validate_origins(modules: dict[str, Any], errors: list[str]) -> None:
    """Every setting names who first mapped it, and the exceptions name settings that exist."""
    origins = modules.get("provenance", {}).get("field_origins")
    if not isinstance(origins, dict) or not origins.get("default"):
        fail(errors, "provenance.field_origins: missing")
        return
    known = {":".join(filter(None, (row["domain"], row["family"], row["field"]))) for row in definition_rows(modules)}
    for name in origins.get("exceptions", {}):
        if name not in known:
            fail(errors, f"provenance.field_origins: unknown definition {name}")


def validate_target_list(modules: dict[str, Any], errors: list[str]) -> None:
    """The TARGET list covers every position once and names only existing definitions."""
    area = modules.get("assignments", {}).get("assignments", {})
    listed = area.get("target_list")
    if not isinstance(listed, dict):
        fail(errors, "assignments.target_list: missing")
        return
    parts = [listed.get(key, []) for key in ("function", "fx", "after_fx")]
    total = len(parts[0]) + 4 * len(parts[1]) + len(parts[2])
    if len(parts[0]) != listed.get("fx_first") or len(parts[1]) != listed.get("fx_stride") or total != 1380:
        fail(errors, f"assignments.target_list: {total} positions do not match fx_first, fx_stride and 1380 entries")
    known = {":".join(filter(None, (row["domain"], row["family"], row["field"]))) for row in definition_rows(modules)}
    for entry in (item for part in parts for item in part):
        if entry.get("definition_ref") is not None and entry["definition_ref"] not in known:
            fail(errors, f"assignments.target_list: unknown definition {entry['definition_ref']}")
    presets = area.get("preset_records", {})
    fixed, varying = presets.get("records", []), presets.get("by_effect", [])
    if {r["preset"] for r in fixed} & {r["preset"] for r in varying}:
        fail(errors, "assignments.preset_records: a preset is listed both as fixed and by effect")
    effects = {entry["name"] for key, entry in modules.get("effects", {}).get("fx_types", {}).items() if key.startswith("0x")}
    for record in varying:
        if record["effect"] not in effects:
            fail(errors, f"assignments.preset_records: unknown effect {record['effect']}")
    rule = presets.get("trigger_rule")
    if rule:
        place = {entry["label"]: number for number, entry in enumerate(listed["fx"])}
        cases = {case["effect"]: case for case in rule["effects"]}
        for case in (*rule["effects"], rule["otherwise"]):
            if case["target_label"] not in place or case.get("effect", "S-BEND") not in effects:
                fail(errors, f"assignments.preset_records.trigger_rule: {case} names an unknown effect or target")
                return
        for record in varying:
            case = cases.get(record["effect"], rule["otherwise"])
            expected = listed["fx_first"] + (record["preset"] - 10) * listed["fx_stride"] + place[case["target_label"]]
            if (record["target"], record["mode"]) != (expected, case["mode"]):
                fail(errors, f"assignments.preset_records: preset {record['preset']} with {record['effect']} does not follow trigger_rule")
    labels = {(entry["label"], entry.get("definition_ref")) for part in parts for entry in part}
    for entry in listed.get("set_ranges", {}).get("exceptions", []):
        if (entry["label"], entry["definition_ref"]) not in labels or entry["min"] > entry["max"]:
            fail(errors, f"assignments.target_list.set_ranges: {entry['label']} is not an entry of the list")
    names = {f"{row['domain']}:{row['family']}:{row['field']}" if row["family"] else f"{row['domain']}:{row['field']}": row for row in definition_rows(modules)}
    tables = modules["enumerations"]["tables"]
    for entry in listed.get("panel_values", {}).get("entries", []):
        row = names.get(entry["definition_ref"])
        if row is None or (entry["label"], entry["definition_ref"]) not in labels:
            fail(errors, f"assignments.target_list.panel_values: {entry['label']} is not an entry of the list")
            continue
        listing = row.get("values") or tables.get((row.get("ui") or {}).get("table"), {}).get("values")
        for value, name in entry["values"].items():
            if listing and (int(value) >= len(listing) or (listing[int(value)] == name) == (value in entry.get("differs", []))):
                fail(errors, f"assignments.target_list.panel_values: {entry['label']} {value} = {name!r} does not fit the source's name")
    for record in (*fixed, *varying):
        if not 0 <= record["target"] < total or record["min"] > record["max"]:
            fail(errors, f"assignments.preset_records: preset {record['preset']} is outside the TARGET list")


def main(argv: list[str] | None = None) -> int:
    arguments = set(sys.argv[1:] if argv is None else argv)
    allow_fallback = "--allow-fallback" in arguments
    if Draft202012Validator is None and not allow_fallback:
        print("ERROR: jsonschema with Draft202012Validator is required; use --allow-fallback only for explicitly non-release diagnostics")
        return 2
    errors: list[str] = []
    modules: dict[str, Any] = {}
    generic_schema = load_data(ROOT / "schema" / "spec.schema.json")
    normalized_schema = load_data(ROOT / "schema" / "normalized.schema.json")
    findings_schema = load_data(ROOT / "schema" / "findings.schema.json")
    evidence_schema = load_data(ROOT / "schema" / "evidence.schema.json")
    if generic_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(errors, "schema/spec.schema.json: not JSON Schema Draft 2020-12")
    if findings_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(errors, "schema/findings.schema.json: not JSON Schema Draft 2020-12")
    if evidence_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(errors, "schema/evidence.schema.json: not JSON Schema Draft 2020-12")
    if normalized_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(errors, "schema/normalized.schema.json: not JSON Schema Draft 2020-12")
    intake_schema = load_data(ROOT / "maintainers" / "schema" / "intake.schema.json")
    if intake_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(errors, "maintainers/schema/intake.schema.json: not JSON Schema Draft 2020-12")
    intake_example = load_data(ROOT / "maintainers" / "examples" / "finding-submission.json")
    if not validate_draft_schema(intake_example, intake_schema, "maintainers/examples/finding-submission.json", errors):
        validate_against_schema(intake_example, intake_schema, "maintainers/examples/finding-submission.json", errors)
    transport_schema = load_data(ROOT / "maintainers" / "schema" / "transport-intake.schema.json")
    if transport_schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        fail(errors, "maintainers/schema/transport-intake.schema.json: not JSON Schema Draft 2020-12")
    transport_example = load_data(ROOT / "maintainers" / "examples" / "transport-submission.json")
    if not validate_draft_schema(transport_example, transport_schema, "maintainers/examples/transport-submission.json", errors):
        validate_against_schema(transport_example, transport_schema, "maintainers/examples/transport-submission.json", errors)
    sys.path.insert(0, str(ROOT / "maintainers"))
    from intake import ledger_errors
    ledger_schema = load_data(ROOT / "maintainers" / "schema" / "intake-ledger.schema.json")
    ledger_value = load_data(ROOT / "maintainers" / "ledger.yaml")
    if not validate_draft_schema(ledger_value, ledger_schema, "maintainers/ledger.yaml", errors):
        validate_against_schema(ledger_value, ledger_schema, "maintainers/ledger.yaml", errors)
    if not errors:
        errors.extend(ledger_errors(schema_check=False))
    for path in spec_files():
        try:
            data = load_data(path)
        except Exception as exc:  # duplicate keys and malformed JSON/YAML subset
            fail(errors, f"{path.relative_to(ROOT)}: parse error: {exc}")
            continue
        validate_schema_shape(data, path.relative_to(ROOT), errors)
        if not validate_draft_schema(data, generic_schema, str(path.relative_to(ROOT)), errors):
            validate_against_schema(data, generic_schema, str(path.relative_to(ROOT)), errors)
        for location, value in walk(data):
            if location and location[-1] in {"offset", "temporary_base", "first_stored_base", "stored_last_base", "base", "end"} and isinstance(value, str):
                validate_address(value, f"{path.relative_to(ROOT)}:{'.'.join(location)}", errors)
        modules[data.get("kind", path.stem.replace("-", "_"))] = data
    for path in (ROOT / "findings" / "index.yaml", ROOT / "findings" / "evidence.yaml", ROOT / "research" / "unknowns.yaml"):
        try:
            data = load_data(path)
            if path.name == "index.yaml":
                if not validate_draft_schema(data, findings_schema, str(path.relative_to(ROOT)), errors):
                    validate_against_schema(data, findings_schema, str(path.relative_to(ROOT)), errors)
            elif path.name == "evidence.yaml":
                if not validate_draft_schema(data, evidence_schema, str(path.relative_to(ROOT)), errors):
                    validate_against_schema(data, evidence_schema, str(path.relative_to(ROOT)), errors)
        except Exception as exc:
            fail(errors, f"{path.relative_to(ROOT)}: parse error: {exc}")
    if not (ROOT / "REVISION").exists() or not REVISION_PATTERN.match((ROOT / "REVISION").read_text(encoding="utf-8").strip()):
        fail(errors, "REVISION: missing or not YYYY-MM-DD.N")
    validate_definitions(modules, errors)
    validate_target_list(modules, errors)
    validate_origins(modules, errors)
    from generate import export_mapping
    generated = export_mapping(modules)
    if not validate_draft_schema(generated, normalized_schema, "generated canonical export", errors):
        validate_against_schema(generated, normalized_schema, "generated canonical export", errors)
    validate_ids(errors)
    validate_answers(errors)
    validate_evidence(modules, errors)
    validate_links(errors)
    validate_private_material(errors)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    mode = "full Draft 2020-12 validation (jsonschema Draft202012Validator)" if Draft202012Validator is not None else "fallback structural validation (explicitly allowed; full Draft 2020-12 validation not claimed)"
    print(f"validated {len(spec_files())} spec modules, {len(definition_rows(modules))} mapped definitions, {len(finding_data().get('findings', []))} findings; {mode}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
