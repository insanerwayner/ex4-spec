# Validation contract

The committed schemas declare JSON Schema Draft 2020-12 and now describe field-level offsets, widths, encodings, conditions, provenance, interpretation status, evidence references, and findings axes. `tools/validate.py` uses the locally installed `jsonschema` package and `Draft202012Validator` when available.

This checkout does not have `jsonschema` installed. The validator therefore runs its explicit standard-library fallback: duplicate-key rejection, envelope checks, field shape checks, base-128 arithmetic, width/range checks, conditional overlap checks, reference joins, contradicted-definition checks, evidence consistency, links, and privacy scans. The fallback is not a complete implementation of JSON Schema Draft 2020-12, and the command reports that limitation. No full-compliance claim is made.

The fallback is deliberately tested with both valid and invalid examples. Installing a locally approved `jsonschema` dependency in a future environment activates genuine Draft 2020-12 validation without changing the specification data.
