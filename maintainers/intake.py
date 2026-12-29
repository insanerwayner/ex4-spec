#!/usr/bin/env python3
"""Check a client's field or transport submission against its intake contract, and the intake ledger.

``intake.py check <file>`` reads the one submission it is given and the committed
canonical export, prints a review summary and a scaffold, and applies no edit.
``intake.py ledger`` checks ``maintainers/ledger.yaml`` against the specification.

Exit status of ``check``: 0 valid and current, 1 invalid, 2 valid but at least one
proposed change is stale against the current export.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from common import ROOT, load_data  # noqa: E402

try:
    from jsonschema import Draft202012Validator
except ImportError:  # the repository declares the dependency; validate.py enforces it
    Draft202012Validator = None  # type: ignore[assignment]

EXPORT = ROOT / "canonical" / "ex4-spec.json"
TRANSPORT_KIND = "ex4-transport-submission"


def _dig(value: Any, path: str) -> Any:
    for part in path.split("."):
        value = value.get(part) if isinstance(value, dict) else None
    return value


def _schema_errors(value: Any, schema: dict[str, Any]) -> list[str]:
    if Draft202012Validator is None:
        return ["jsonschema with Draft202012Validator is required"]
    validator = Draft202012Validator(schema)
    out = []
    for error in sorted(validator.iter_errors(value), key=lambda item: list(item.path)):
        where = ".".join(str(part) for part in error.path)
        out.append(f"{where + ': ' if where else ''}{error.message}")
    return out


def _load_export() -> tuple[dict[str, Any], str]:
    raw = EXPORT.read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def cross_reference_errors(sub: dict[str, Any]) -> list[str]:
    """Id cross-references the JSON schema cannot express."""
    errors: list[str] = []

    def ids(key: str) -> list[str]:
        return [item["id"] for item in sub.get(key, [])]

    for key in ("observations", "statements", "proposed_changes", "decisions_requested"):
        seen = ids(key)
        for dup in sorted({i for i in seen if seen.count(i) > 1}):
            errors.append(f"{key}: duplicate id {dup}")
    observations, statements = set(ids("observations")), set(ids("statements"))
    for statement in sub.get("statements", []):
        for ref in statement.get("observations", []):
            if ref not in observations:
                errors.append(f"statement {statement['id']}: unknown observation {ref}")
    for change in sub.get("proposed_changes", []):
        for ref in change.get("supports", []):
            if ref not in statements:
                errors.append(f"change {change['id']}: supports unknown statement {ref}")
    for request in sub.get("decisions_requested", []):
        options = {option.get("id") for option in request.get("options", [])}
        if request.get("recommendation") not in options:
            errors.append(f"decision {request['id']}: recommendation names unknown option {request.get('recommendation')}")
    return errors


def staleness(sub: dict[str, Any], export: dict[str, Any]) -> list[dict[str, Any]]:
    """Each proposed change's ``from`` against the current export, one result per change."""
    definitions = {item["id"]: item for item in export["definitions"]}
    results = []
    for change in sub.get("proposed_changes", []):
        definition = definitions.get(change["definition_ref"])
        if definition is None:
            results.append({"id": change["id"], "state": "unknown_definition", "ref": change["definition_ref"]})
            continue
        current = _dig(definition, change["path"])
        if current == change["to"]:
            state = "already_applied"
        elif current == change["from"]:
            state = "current"
        else:
            state = "stale"
        results.append({"id": change["id"], "state": state, "ref": change["definition_ref"], "path": change["path"], "from": change["from"], "to": change["to"], "now": current})
    return results


def transport_errors(sub: dict[str, Any], export: dict[str, Any]) -> list[str]:
    """What the transport schema cannot express: id references, ordered statistics, and names the export must hold."""
    errors: list[str] = []
    ids = {key: [item["id"] for item in sub.get(key, [])] for key in ("runs", "measurements", "statements")}
    for key, seen in ids.items():
        errors += [f"{key}: duplicate id {dup}" for dup in sorted({i for i in seen if seen.count(i) > 1})]
    for item in sub.get("measurements", []):
        errors += [f"measurement {item['id']}: unknown run {ref}" for ref in item["runs"] if ref not in ids["runs"]]
        ordered = [item["stats"][key] for key in ("min", "median", "p95", "max") if key in item["stats"]]
        if ordered != sorted(ordered):
            errors.append(f"measurement {item['id']}: min, median, p95 and max are out of order")
    for item in sub.get("statements", []):
        errors += [f"statement {item['id']}: unknown measurement {ref}" for ref in item.get("measurements", []) if ref not in ids["measurements"]]
    findings = {item["id"] for item in export["findings"]["findings"]}
    errors += [f"extends unknown finding {ref}" for ref in sub.get("extends", []) if ref not in findings]
    unknowns = {item["id"] for item in load_data(ROOT / "research" / "unknowns.yaml").get("items", [])}
    errors += [f"related unknown {ref} does not exist" for ref in sub.get("related_unknowns", []) if ref not in unknowns]
    errors += [f"concerns {path}, which is not in the current export" for path in sub.get("concerns", []) if _dig(export, path) is None]
    return errors


def check_transport(path: Path, sub: dict[str, Any]) -> tuple[int, list[str]]:
    errors = _schema_errors(sub, load_data(ROOT / "maintainers" / "schema" / "transport-intake.schema.json"))
    export, digest = _load_export()
    if not errors and sub["status"] != "withdrawn":
        errors = transport_errors(sub, export)
    if errors:
        return 1, [f"INVALID {path.name}"] + [f"  - {e}" for e in errors]
    pin = sub["spec"]
    state = "the current export" if pin["sha256"] == digest else f"not the current export {export['revision']} {digest[:12]}"
    out = [f"{sub['submission_id']}: {sub['title']}", f"  pin      {pin['revision']} {pin['sha256'][:12]}  ({state})"]
    if sub["status"] == "withdrawn":
        return 0, out + [f"  withdrawn: {sub['withdrawn_reason']}"]
    scope = sub["scope"]
    out.append(f"  scope    {scope['pedals']} pedal(s), {scope['hosts']} host(s), firmware {scope['firmware']}, {scope['clock']} timestamps")
    out.append(f"  contents {len(sub['runs'])} runs, {sum(run['exchanges'] for run in sub['runs'])} exchanges, {len(sub['measurements'])} measurements, {len(sub['statements'])} statements")
    out += [f"  inferred {item['id']}: not excluded: {item['alternatives']}" for item in sub["statements"] if item["layer"] == "inferred"]
    out += [f"  client policy, not specification content: {item}" for item in sub.get("client_policy", [])]
    out.append("  scaffold (for the reviewer; ids and wording are assigned by the specification)")
    out.append(f"    finding: classification suggested {sub.get('suggested_classification')!r}; extends {', '.join(sub.get('extends', [])) or 'nothing'}")
    out += [f"    review text: {name}" for name in sub.get("concerns", []) + sub.get("related_unknowns", [])]
    return 0, out


def check_submission(path: Path) -> tuple[int, list[str]]:
    schema = load_data(ROOT / "maintainers" / "schema" / "intake.schema.json")
    out: list[str] = []
    try:
        sub = load_data(path)
    except Exception as exc:  # malformed JSON or duplicate keys
        return 1, [f"INVALID {path.name}: {exc}"]
    if isinstance(sub, dict) and sub.get("kind") == TRANSPORT_KIND:
        return check_transport(path, sub)
    errors = _schema_errors(sub, schema)
    if not errors and sub.get("status") != "withdrawn":
        errors += cross_reference_errors(sub)
    export, digest = _load_export()
    if errors:
        return 1, [f"INVALID {path.name}"] + [f"  - {e}" for e in errors]

    pin = sub["spec"]
    current_pin = pin.get("sha256") == digest
    out.append(f"{sub['submission_id']}: {sub['title']}")
    out.append(f"  pin      {pin['revision']} {pin['sha256'][:12]}  ({'the current export' if current_pin else 'not the current export ' + export['revision'] + ' ' + digest[:12]})")
    if sub["status"] == "withdrawn":
        out.append(f"  withdrawn: {sub.get('withdrawn_reason', '')}")
        return 0, out
    out.append(f"  contents {len(sub['observations'])} observations, {len(sub['statements'])} statements, {len(sub.get('proposed_changes', []))} proposed changes, {len(sub.get('decisions_requested', []))} decisions requested")
    results = staleness(sub, export)
    for item in results:
        if item["state"] == "unknown_definition":
            errors.append(f"change {item['id']}: definition {item['ref']} is not in the current export")
            continue
        out.append(f"  change {item['id']:<4} {item['ref']} {item['path']}: {item['state']} (from {item['from']!r}, to {item['to']!r}, now {item['now']!r})")
    for axis in sub.get("evidence_axes", []):
        if axis["definition_ref"] not in {d["id"] for d in export["definitions"]}:
            errors.append(f"evidence axes: definition {axis['definition_ref']} is not in the current export")
    if errors:
        return 1, [f"INVALID {path.name}"] + [f"  - {e}" for e in errors]
    out.append("  scaffold (for the reviewer; ids and interpretation are assigned by the specification)")
    out.append(f"    finding: classification suggested {sub.get('suggested_classification')!r}; extends {', '.join(sub.get('extends', [])) or 'nothing'}")
    refs = sorted({c["definition_ref"] for c in sub.get("proposed_changes", [])} | {a["definition_ref"] for a in sub.get("evidence_axes", [])})
    for ref in refs:
        out.append(f"    evidence entry: {ref}")
    stale = [item for item in results if item["state"] == "stale"]
    if stale:
        out.append(f"  STALE: {', '.join(item['id'] for item in stale)} no longer match the current export; return for resubmission")
        return 2, out
    return 0, out


def ledger_errors(*, schema_check: bool = True) -> list[str]:
    """Check maintainers/ledger.yaml against the schema and the rest of the specification."""
    from common import finding_data, definition_reference_set
    errors: list[str] = []
    ledger = load_data(ROOT / "maintainers" / "ledger.yaml")
    if schema_check:
        errors += [f"maintainers/ledger.yaml: {e}" for e in _schema_errors(ledger, load_data(ROOT / "maintainers" / "schema" / "intake-ledger.schema.json"))]
        if errors:
            return errors
    modules = {}
    from common import spec_files
    for spec_path in spec_files():
        data = load_data(spec_path)
        modules[data["kind"]] = data
    refs = definition_reference_set(modules)
    finding_ids = {item["id"] for item in finding_data()["findings"]}
    unknown_ids = {item["id"] for item in load_data(ROOT / "research" / "unknowns.yaml").get("items", [])}
    seen: set[str] = set()
    for entry in ledger["entries"]:
        label = f"maintainers/ledger.yaml: {entry['submission_id']}"
        if entry["submission_id"] in seen:
            errors.append(f"{label}: duplicate submission id")
        seen.add(entry["submission_id"])
        if entry["disposition"] not in ledger["disposition_vocabulary"]:
            errors.append(f"{label}: disposition {entry['disposition']!r} is not in the vocabulary")
        if entry["origin"] not in ledger["origin_vocabulary"]:
            errors.append(f"{label}: origin {entry['origin']!r} is not in the vocabulary")
        for finding in entry["findings"]:
            if finding not in finding_ids:
                errors.append(f"{label}: finding {finding} does not exist")
        for ref in entry["definition_refs"]:
            if ref not in refs:
                errors.append(f"{label}: definition {ref} does not exist")
        for unknown in entry.get("unknowns", []):
            if unknown not in unknown_ids:
                errors.append(f"{label}: unknown {unknown} does not exist")
        if entry["disposition"] in {"deferred", "stale"} and not entry.get("needs"):
            errors.append(f"{label}: a {entry['disposition']} entry must say what is needed")
        if entry["disposition"] in {"accepted", "accepted_modified"} and not (entry["findings"] or entry["definition_refs"] or entry.get("unknowns")):
            errors.append(f"{label}: an applied entry must name what it changed")
        if entry["disposition"] == "accepted_modified" and not entry["reason"].strip():
            errors.append(f"{label}: accepted_modified needs the reason for the change")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="check one submission file; applies no edit")
    check.add_argument("file", type=Path)
    sub.add_parser("ledger", help="check maintainers/ledger.yaml")
    args = parser.parse_args(argv)
    if args.command == "check":
        status, lines = check_submission(args.file)
        print("\n".join(lines))
        return status
    errors = ledger_errors()
    for error in errors:
        print("ERROR:", error)
    if not errors:
        print("intake ledger ok")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
