# BOSS EX-4 MIDI and SysEx specification

This repository is an unofficial, developer-oriented reference for the BOSS EX-4. It consolidates only knowledge already recorded in the local AEX4 research project as of 2026-12-18. It is independent of BOSS and Roland, and does not claim vendor approval.

The reference currently documents:

- Roland-style SysEx framing, RQ1 and DT1, checksums, seven-bit bytes, and four-byte base-128 addresses.
- The sparse TEMP and stored-memory layout, source mapping labels, common encodings, value tables, effect families, algorithms, parameter banks, MEMORY MIDI, assignments, and SYSTEM fields.
- Sanitized AEX4 findings F-0001 through F-0020, including the verified temporary-only write cases and the routing/STRUCTURE correction, and read-only verification-workbench findings F-0021 through F-0027 (memory extent width, A/B BALANCE display, nibble order, system assignment, assignment unit layout, assignment mode offsets, assignment TARGET position).
- A separate evidence model for source provenance, independent observation, display correlation, temporary writes, restoration, persistence, and audio behavior.
- Known unknowns, contradictions, blocked operations, and publication gaps.
- A sanitized E4 qualification summary: 44 direct field/slot demonstrations, 44 temporary edits, 44 restorations, and byte-identical final comparisons.

The reference deliberately does not document personal captures, preset or song names, raw hardware journals, private qualification ledgers, credentials, serial numbers, proprietary manuals, or personal filesystem paths. It also does not grant permission to write a device. Routing, SYSTEM, stored-memory, GEAR SUITE, bulk-load, and persistent operations remain blocked or unverified where the research records say so.

## Confidence and provenance

Every structured module has a `provenance` object. Mapping entries retain `source_status` from the AEX4 source mapping (`confirmed`, `assumed`, or `unknown`). Findings use a separate classification vocabulary: `unknown`, `hypothesis`, `inferred`, `documented`, `observed`, `replicated`, and `disputed`.

These axes are intentionally not merged. An upstream `confirmed` label is not independent hardware verification. A field can have a known address but unknown meaning, a documented encoding but no display correlation, or a temporary write verification without persistent-write evidence.

The original imported mapping revision is recorded as `hungryjos/ex4-editor` `804ca6c`; the local AEX4 mapping digest and later audit interpretations are separate records. The generated developer mapping carries normalized addresses, widths, conditions, interpretation status, and joined evidence. Contradicted definitions are retained for provenance but cannot be consumed as authoritative.

## Consume and generate

The versioned consumer artifact is `canonical/ex4-spec.json`. It is implementation-independent and preserves source status, interpretation, evidence and uncertainty layers.

The authoritative specification is modular YAML 1.2 in the JSON-compatible subset. The files use quoted strings for hexadecimal addresses and are parsed with duplicate-key rejection. No YAML package or network connection is required.

```sh
python tools/validate.py
python tools/generate.py canonical --output canonical/ex4-spec.json
python tools/generate.py csv --output generated/parameters.csv
python tools/generate.py markdown --output generated/parameters.md
python tools/generate.py coverage --output generated/coverage.md
python tools/intake.py check path/to/submission.finding.json   # review one client submission; applies no edit
python -m unittest discover -s tests -v
```

`tools/validate.py` requires the declared `jsonschema` dependency and uses its genuine Draft 2020-12 validator for release and integration acceptance. A standard-library structural fallback is available only for explicit diagnostics with `--allow-fallback`; it never counts as full schema validation. See [docs/validation.md](docs/validation.md).

Generated files are deterministic and ignored by Git. Other languages can consume the `.yaml` modules as JSON-compatible YAML or use the generated JSON export.

## Repository map

```text
spec/          authoritative device, protocol, address, encoding, mapping, and evidence data
schema/        JSON Schema Draft 2020-12 documents
docs/          human-readable protocol and methodology reference; a hardware client starts at docs/interfacing.md
findings/      sanitized, stable AEX4 finding records and contradictions
research/      known unknowns, open questions, and coverage policy
examples/      non-private structural examples
tools/         offline validation and deterministic generation
tests/         offline unittest coverage
```

The relationship between claims is:

```mermaid
flowchart LR
  S[Source mapping labels] --> M[Structured modules]
  H[Existing AEX4 findings] --> E[Evidence overlay]
  M --> V[Offline validation]
  E --> V
  V --> G[Deterministic JSON CSV Markdown]
  E --> U[Unknowns and contradictions]
```

## Contributing later

Contributions should add provenance and evidence rather than silently filling gaps. New protocol research, hardware access, experiments, write authorization, or publication of private material is outside this baseline. See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/methodology.md](docs/methodology.md).

This repository is a documentation baseline, not a device-control program. AEX4 remains unchanged and is not a dependency.
