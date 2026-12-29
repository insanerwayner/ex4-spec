# Contributing

This baseline was consolidated from existing local AEX4 records only. Do not add new hardware observations, captures, MIDI traffic, reverse engineering, or inferred parameter meanings without a separately approved research milestone.

For documentation-only changes:

1. Keep source provenance and independent evidence in separate fields.
2. Give every finding a stable identifier and state its scope and limitations.
3. Preserve unknown bytes as unknown; do not call them reserved without evidence.
4. Keep private captures, names, journals, ledgers, paths, and correspondence out of Git.
5. Run `python tools/validate.py` and `python -m unittest discover -s tests -v`.
6. Check that generated output is deterministic and that the committed export is current with `python tools/generate.py check`. `docs/parameters.md`, `docs/memory-layout.md` and `research/open-questions.md` are made from the data with `python tools/generate.py docs`; do not edit them.
7. When the exported content changes, bump `REVISION` (`YYYY-MM-DD.N`; the counter restarts each day) before regenerating `canonical/ex4-spec.json`.

Do not interpret a source `confirmed` label as AEX4 verification, and do not infer write authority from a read, echo, or temporary write finding. Changes to licensing, attribution, redistribution, or publication require an explicit review.
