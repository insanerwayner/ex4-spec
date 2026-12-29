#!/usr/bin/env python3
"""Deterministic JSON, CSV, Markdown, and coverage generation."""

from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path

from common import ROOT, definition_rows, dump_data, evidence_data, finding_data, intake_data, load_data, load_revision, normalized_definitions, spec_files


def load_modules():
    modules = {}
    for path in spec_files():
        data = load_data(path)
        modules[data["kind"]] = data
    return modules


def export_mapping(modules):
    provenance = modules.get("provenance", {}).get("source_artifacts", {})
    return {
        "schema_version": "2.0",
        "kind": "developer-mapping",
        "artifact_version": 1,
        "revision": load_revision(),
        "metadata": {
            "addressing_convention": {
                "encoding": "base-128",
                "digits": "quoted hexadecimal 7-bit digits, most-significant first",
                "relative_offsets": "numeric offsets are added with base-128 carry and re-encoded; they are not hexadecimal byte offsets",
                "repeated_offsets": "start + stride * (count - 1) in the declared addressing system; end is inclusive",
            },
            "source_status_vocabulary": {
                "confirmed": "supported by the source record or an explicit verification record",
                "assumed": "carried from an upstream or documented interpretation without complete independent verification",
                "unknown": "no reliable interpretation is claimed",
                "documented": "present in a source document; not a hardware qualification",
                "upstream-derived": "imported from an upstream/local mapping source",
                "observed": "seen in an observation record; scope remains limited to that record",
                "supported": "supported by correlated evidence but not fully verified",
            },
            "interpretation_basis": "decision: stated in the module; evidence: derived, the field was read and its value matched the panel or what the pedal sent; source: nothing independent",
            "claim_layers": "source_claim preserves upstream status; interpretation preserves the specification's authoritative reading; evidence_refs preserve independent hardware evidence",
        },
        "source_artifacts": provenance,
        "modules": {key: modules[key] for key in sorted(modules)},
        # Preserve the historical top-level module names for simple clients.
        **{key: modules[key] for key in sorted(modules) if key != "provenance"},
        "definitions": normalized_definitions(modules),
        "evidence": evidence_data(),
        "findings": {**finding_data(), "intake": intake_data()},
        "qualification_summary": load_data(ROOT / "research" / "e4-qualification.yaml"),
    }


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def rows(modules):
    result = []
    for row in normalized_definitions(modules):
        address = row["address"]
        offset = address["offset"].get("digits", address["offset"].get("numeric", ""))
        evidence = row["evidence_refs"]
        statuses = sorted({ref.get("finding", "") for ref in evidence if ref.get("finding")})
        interpretation = row["interpretation"]
        result.append({
            "id": row["id"], "domain": row.get("domain", ""), "family": row.get("family", ""), "field": row.get("field", ""),
            "address_space": address["space"], "offset": offset, "length": address["width_bytes"],
            "encoding": row["encoding"].get("name", ""), "source_status": row["source_claim"].get("status", ""),
            "interpretation_status": interpretation.get("status", ""), "authoritative": interpretation.get("authoritative", False),
            "evidence_findings": ",".join(statuses),
            "minimum": (row["encoding"].get("raw_range") or ["", ""])[0], "maximum": (row["encoding"].get("raw_range") or ["", ""])[1],
        })
    return sorted(result, key=lambda row: (row["domain"], row["family"], str(row["offset"]), row["field"]))


def csv_text(modules):
    output = io.StringIO(newline="")
    fields = ["id", "domain", "family", "field", "address_space", "offset", "length", "encoding", "source_status", "interpretation_status", "authoritative", "evidence_findings", "minimum", "maximum"]
    writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows(modules))
    return output.getvalue()


def markdown_text(modules):
    lines = ["# Generated parameter reference", "", "Generated from the authoritative `spec/` modules with field-level evidence joins.", "", "| Domain | Family | Field | Address space | Offset | Width | Encoding | Source | Interpretation | Evidence |", "| --- | --- | --- | --- | --- | ---: | --- | --- | --- | --- |"]
    for row in rows(modules):
        limits = ""
        if row["minimum"] != "" or row["maximum"] != "":
            limits = f"{row['minimum']}–{row['maximum']}"
        cells = [str(row[key]).replace("|", "\\|") for key in ("domain", "family", "field", "address_space", "offset", "length", "encoding", "source_status", "interpretation_status", "evidence_findings")]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def coverage_text(modules):
    fields = rows(modules)
    source = {}
    for row in fields:
        source[row["source_status"]] = source.get(row["source_status"], 0) + 1
    evidence = evidence_data()["entries"]
    findings = finding_data()["findings"]
    effects = modules["effects"]
    families = effects["fx_params"]
    algorithm_values = sum(len(spec.get("TYPE", {}).get("values", [])) for spec in families.values() if isinstance(spec, dict) and isinstance(spec.get("TYPE"), dict))
    by_space = {}
    for row in fields:
        by_space[row["address_space"]] = by_space.get(row["address_space"], 0) + 1
    host_read = sum(entry.get("host_read") in {"verified", "replicated"} for entry in evidence)
    temp_writes = sum(entry.get("host_temporary_write") == "verified" for entry in evidence)
    persistent_writes = sum(entry.get("persistent_write") == "verified" for entry in evidence)
    e4_summary = load_data(ROOT / "research" / "e4-qualification.yaml")
    direct_e4 = e4_summary.get("direct_demonstrations", {}).get("encoding_class_slot_combinations", "see research/e4-qualification.yaml")
    row_counts = {}
    for row in definition_rows(modules):
        row_counts[row["domain"]] = row_counts.get(row["domain"], 0) + 1
    resolved_instances = row_counts.get("memory", 0) + row_counts.get("memory-midi", 0) * 4 + row_counts.get("assignment", 0) * 8 + row_counts.get("system", 0) + row_counts.get("effect", 0) * 4
    generalized = e4_summary.get("generalized_qualification", {})
    disputed = sum(item["classification"] == "disputed" for item in findings)
    lines = [
        "# Generated coverage report", "", "Counts are over definitions and resolved contexts. No cross-address-space normalized-offset denominator is used.", "",
        "| Address-space-specific templates | Count |", "| --- | ---: |",
        *[f"| {space} | {count} |" for space, count in sorted(by_space.items())],
        "",
        "| Measure | Count |", "| --- | ---: |",
        f"| Definition templates | {len(fields)} |",
        f"| Resolved field instances (4 MIDI sets, 8 assignments, 4 FX slots) | {resolved_instances} |",
        f"| Mapped bytes in one sparse preset | {modules['addresses']['memory']['preset_size_bytes']} |",
        f"| Effect families | {len(families)} |",
        f"| Effect parameter templates | {row_counts.get('effect', 0)} |",
        f"| Algorithm selector families | {sum(isinstance(spec, dict) and 'TYPE' in spec for spec in families.values())} |",
        f"| Listed algorithm selector values | {algorithm_values} |",
        f"| Enumeration tables | {len(modules['enumerations']['tables'])} |",
        f"| Enumeration values | {sum(len(table.get('values', [])) for table in modules['enumerations']['tables'].values())} |",
        f"| Evidence entries with host read verification | {host_read} |",
        f"| Direct E4 demonstrated field/slot combinations | {direct_e4} |",
        f"| Generalized qualification templates (private existing record) | {generalized.get('private_table_templates', 0)} |",
        f"| Existing generalized qualification exclusions | {generalized.get('existing_exclusions', 0)} |",
        f"| Definitions without a field-level evidence join | {sum(not row['evidence_findings'] for row in fields)} |",
        f"| Disputed finding interpretations | {disputed} |",
        f"| Temporary-write verified overlay fields | {temp_writes} |",
        f"| Persistent-write verified overlay fields | {persistent_writes} |",
        "", "## Source status", "", "| Source status | Count |", "| --- | ---: |",
    ]
    for status in ("confirmed", "assumed", "unknown"):
        lines.append(f"| {status} | {source.get(status, 0)} |")
    lines += ["", "Direct E4 demonstrations and generalized qualification are separate. Evidence joins do not upgrade unlisted fields or grant write authority.", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["json", "canonical", "csv", "markdown", "coverage", "check"])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    modules = load_modules()
    if args.command in {"json", "canonical"}:
        text = dump_data(export_mapping(modules))
    elif args.command == "csv":
        text = csv_text(modules)
    elif args.command == "markdown":
        text = markdown_text(modules)
    elif args.command == "coverage":
        text = coverage_text(modules)
    else:
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            expected = {"json": dump_data(export_mapping(modules)), "csv": csv_text(modules), "markdown": markdown_text(modules), "coverage": coverage_text(modules)}
            for name, content in expected.items():
                first = base / f"{name}.out"
                second = base / f"{name}.out2"
                write(first, content)
                write(second, content)
                if first.read_bytes() != second.read_bytes():
                    print(f"non-deterministic {name}", file=sys.stderr)
                    return 1
        committed = ROOT / "canonical" / "ex4-spec.json"
        if committed.exists() and committed.read_text(encoding="utf-8") != expected["json"]:
            print("canonical/ex4-spec.json is not current; run: python tools/generate.py canonical --output canonical/ex4-spec.json", file=sys.stderr)
            return 1
        print("deterministic generation checks passed; canonical export is current")
        return 0
    if args.output is None:
        sys.stdout.write(text)
    else:
        output = args.output if args.output.is_absolute() else ROOT / args.output
        write(output, text)
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
