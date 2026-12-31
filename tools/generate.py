#!/usr/bin/env python3
"""Deterministic generation of the export, the readable pages, and CSV."""

from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path

from common import ROOT, definition_rows, dump_data, evidence_data, finding_data, intake_data, load_data, load_revision, normalized_definitions, spec_files
from reference import pages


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
        "artifact_version": 2,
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
                "upstream-derived": "taken over from hungryjos/ex4-editor",
                "observed": "seen in an observation record; scope remains limited to that record",
                "supported": "supported by correlated evidence but not fully verified",
            },
            "interpretation_basis": "decision: stated in the module; evidence: derived, the field was read and its value matched the panel or what the pedal sent; source: nothing independent",
            "license": "MIT. Copyright (c) 2026 The ex4-spec contributors, and for the settings, codes and lists from hungryjos/ex4-editor Copyright (c) 2026 The EX-4 editor contributors. Keep LICENSE and LICENSES/MIT.txt of the repository with a copy of this file.",
            "claim_layers": "source_claim preserves upstream status, and its origin says who first mapped the setting; interpretation preserves the specification's authoritative reading; evidence_refs preserve independent hardware evidence",
        },
        "source_artifacts": provenance,
        # One key for each file in spec/, under its kind.
        **{key: modules[key] for key in sorted(modules) if key != "provenance"},
        "definitions": normalized_definitions(modules),
        "evidence": evidence_data(),
        "findings": {**finding_data(), "intake": intake_data()},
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


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["json", "canonical", "csv", "docs", "check"])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    modules = load_modules()
    if args.command in {"json", "canonical"}:
        text = dump_data(export_mapping(modules))
    elif args.command == "csv":
        text = csv_text(modules)
    elif args.command == "docs":
        for name, page in pages(modules).items():
            write(ROOT / name, page)
            print(ROOT / name)
        return 0
    else:
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            expected = {"json": dump_data(export_mapping(modules)), "csv": csv_text(modules)}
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
        for name, page in pages(modules).items():
            if not (ROOT / name).exists() or (ROOT / name).read_text(encoding="utf-8") != page:
                print(f"{name} is not current; run: python tools/generate.py docs", file=sys.stderr)
                return 1
        print("deterministic generation checks passed; canonical export and generated pages are current")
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
