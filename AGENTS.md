# boss-ex4-spec responsibilities

This repository is the authoritative source of EX-4 protocol knowledge. Its
responsibilities are:

- device discovery and research;
- address and parameter definitions;
- encodings and enumerations;
- evidence, provenance, contradictions and unknowns; and
- deterministic generation of the canonical specification export.

New protocol discoveries originate here. Keep the specification
implementation-independent: do not add AEX4-specific legacy mapping shapes,
application APIs or operational write policy. Preserve the distinction between
upstream source status, authoritative interpretation and independent hardware
evidence.

## Normal development workflow

From this repository, edit the modular YAML and evidence files, then run:

```sh
cd ~/Projects/boss-ex4-spec
python tools/validate.py
python tools/generate.py canonical --output canonical/ex4-spec.json
python tools/generate.py docs
python tools/generate.py check
python -m unittest discover -s tests -v
```

The canonical JSON is a versioned, deterministic, implementation-independent
consumer artifact. A local AEX4 checkout consumes it with:

```sh
cd ~/Projects/aex4
PYTHONPATH=src python -m aex4 spec status
PYTHONPATH=src python -m aex4 spec validate
PYTHONPATH=src python -m aex4 spec diff
PYTHONPATH=src python -m unittest discover -s tests
```

The sibling checkout is discovered automatically for local development; no
personal filesystem path is committed. AEX4 acceptance tools can select the
artifact explicitly with `--spec ../boss-ex4-spec/canonical/ex4-spec.json`.
Before activation, validate the export and run the AEX4 compatibility and
simulated acceptance suites. Keep a bundled validated snapshot for standalone
operation. Do not execute code from a specification directory, access real
hardware, publish private evidence, or redistribute unresolved third-party
material.
