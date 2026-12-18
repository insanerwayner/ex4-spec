# Validation contract

The committed schemas declare JSON Schema Draft 2020-12 and describe field-level offsets, widths, encodings, conditions, provenance, interpretation status, evidence references, and findings axes. `tools/validate.py` requires the installed `jsonschema` package and uses `Draft202012Validator` by default.

Release and integration acceptance must run `python tools/validate.py` with a working `jsonschema` installation and require the output to report `full Draft 2020-12 validation`. If the dependency is unavailable, the command exits nonzero rather than silently accepting the fallback.

The fallback remains deliberately available for offline diagnostics as `python tools/validate.py --allow-fallback`. It performs duplicate-key rejection, envelope checks, field shape checks, base-128 arithmetic, width/range checks, conditional overlap checks, reference joins, contradicted-definition checks, evidence consistency, links, and privacy scans, but it is not a complete implementation of JSON Schema Draft 2020-12 and is explicitly labeled as such.
