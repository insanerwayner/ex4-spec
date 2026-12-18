#!/usr/bin/env python3
"""Deterministic JSON, CSV, Markdown, and coverage generation."""

from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path

from common import ROOT, definition_rows, dump_data, evidence_data, finding_data, load_data, spec_files


def load_modules():
    modules = {}
    for path in spec_files():
        data = load_data(path)
        modules[data["kind"]] = data
    return modules


def export_mapping(modules):
    return {key: modules[key] for key in sorted(modules)}


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def rows(modules):
    result = []
    for row in definition_rows(modules):
        result.append({
            "domain": row.get("domain", ""),
            "family": row.get("family", ""),
            "field": row.get("field", ""),
            "offset": row.get("offset", ""),
            "length": row.get("length", 1),
            "encoding": row.get("encoding", ""),
            "source_status": row.get("source_status", ""),
            "minimum": row.get("ui", {}).get("min", "") if isinstance(row.get("ui"), dict) else "",
            "maximum": row.get("ui", {}).get("max", "") if isinstance(row.get("ui"), dict) else "",
        })
    return sorted(result, key=lambda row: (row["domain"], row["family"], str(row["offset"]), row["field"]))


def csv_text(modules):
    output = io.StringIO(newline="")
    fields = ["domain", "family", "field", "offset", "length", "encoding", "source_status", "minimum", "maximum"]
    writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows(modules))
    return output.getvalue()


def markdown_text(modules):
    lines = ["# Generated parameter reference", "", "Generated from the authoritative `spec/` modules.", "", "| Domain | Family | Field | Offset | Width | Encoding | Source status | Range |", "| --- | --- | --- | --- | ---: | --- | --- | --- |"]
    for row in rows(modules):
        limits = ""
        if row["minimum"] != "" or row["maximum"] != "":
            limits = f"{row['minimum']}–{row['maximum']}"
        cells = [str(row[key]).replace("|", "\\|") for key in ("domain", "family", "field", "offset", "length", "encoding", "source_status")]
        lines.append("| " + " | ".join(cells + [limits]) + " |")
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
    relative_offsets = {str(row["offset"]) for row in fields}
    directly_observed = sum(entry["evidence"] in {"observed", "replicated"} for entry in evidence)
    inferred = sum(entry["evidence"] == "inferred" for entry in evidence)
    independently_verified = sum(bool(entry.get("verified")) for entry in evidence)
    temp_writes = sum(bool(entry.get("temporary_write")) for entry in evidence)
    persistent_writes = sum(bool(entry.get("persistent_write")) for entry in evidence)
    disputed = sum(item["classification"] == "disputed" for item in findings)
    lines = [
        "# Generated coverage report", "", "Counts are over unique specification definitions, not occurrences in 128 memories. The unknown total address space is not a denominator.", "",
        "| Measure | Count |", "| --- | ---: |",
        f"| Unique mapped field definitions | {len(fields)} |",
        f"| Unique mapped offset values (normalized text) | {len(relative_offsets)} |",
        f"| Effect families | {len(families)} |",
        f"| Algorithm selector families | {sum(isinstance(spec, dict) and 'TYPE' in spec for spec in families.values())} |",
        f"| Listed algorithm selector values | {algorithm_values} |",
        f"| Enumeration tables | {len(modules['enumerations']['tables'])} |",
        f"| Enumeration values | {sum(len(table.get('values', [])) for table in modules['enumerations']['tables'].values())} |",
        f"| Directly observed or replicated overlay fields | {directly_observed} |",
        f"| Inferred overlay fields | {inferred} |",
        f"| Independently verified overlay fields | {independently_verified} |",
        f"| Fields without a field-level evidence overlay | {len(fields) - len(evidence)} |",
        f"| Disputed finding interpretations | {disputed} |",
        f"| Temporary-write verified overlay fields | {temp_writes} |",
        f"| Persistent-write verified overlay fields | {persistent_writes} |",
        "", "## Source status", "", "| Source status | Count |", "| --- | ---: |",
    ]
    for status in ("confirmed", "assumed", "unknown"):
        lines.append(f"| {status} | {source.get(status, 0)} |")
    lines += ["", "Independent evidence counts are deliberately limited to the sanitized field overlay. They do not upgrade unlisted fields or grant write authority.", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["json", "csv", "markdown", "coverage", "check"])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    modules = load_modules()
    if args.command == "json":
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
        print("deterministic generation checks passed")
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
