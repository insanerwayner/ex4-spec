# Changelog

## 2026-12-20

- Added workbench finding F-0032 (a one-byte DT1 write to A7's ASSIGN MODE in the temporary sound read back and was restored; no acknowledgement frame, only the THRU echo), intake ledger entry `2026-12-20-first-temporary-write-a7-assign-mode` (`accepted_modified`); the `host_temporary_write` axis of `assignment:ASSIGN MODE` is now `observed`; `protocol.transport` `echo_behavior` and `acknowledgements` extended; U-PROTO-002 extended. Fixed `tools/intake.py check` for a submission with no proposed changes. Revision `2026-12-20.5`. The workbench's write-mode design and confirmation flow are client policy and are not recorded.
- Extended F-0026 with the workbench's A1 and A4 runs (submission `2026-12-20-assignment-modes-a1-a4`, accepted as proposed): the swapped `assignment:ASSIGN MODE` (offset 1) and `assignment:MODE` (offset 4) now stand observed on A1, A4, A7 and A8, with A2, A3, A5 and A6 untested; both definitions' uncertainty text, their evidence-overlay scopes, the `restoration` axis (now observed), the F-0026 limitations and U-BYTE-002 are updated. No definition offset or encoding changes. Revision `2026-12-20.4`.
- Added workbench findings F-0030 (the RQ1 echo follows the pedal's THRU settings: none with both off, one before every reply with USB IN THRU set to USB OUT) and F-0031 (identical replies through a USB MIDI router and directly, card returned under the same name about 8 s after a cable pull, clock bytes between exchanges), from the workbench's read-only hardware sessions; intake ledger entry `2026-12-20-workbench-hardware-handoff`; `protocol.transport` entries `observed`, `echo_behavior`, `timing_observed` and `host_connection` extended; unknown U-PROTO-002 added and U-PROTO-001 extended. Revision `2026-12-20.3`. The workbench's backend default, locking, quiet interval and loss handling are client policy and are not recorded.
- Built the intake ledger (`findings/intake.yaml`, exported as `findings.intake`, with its schema) and `tools/intake.py` (`check` for one submission, `ledger` for the ledger); `tools/validate.py` checks the ledger against the findings, definitions and unknowns. The ledger records the revision label that carries each answer, not a digest.
- Added F-0028 (reply timing in one RawMIDI session, from AEX4) and F-0029 (USB card outages and unstable ALSA index, from the workbench), `protocol.transport` entries `exchange_identity`, `timing_observed` and `host_connection`, and a reworded `U-PROTO-001`. Export revision `2026-12-20.2`.
- Added [docs/interfacing.md](docs/interfacing.md): where a client that talks to the pedal starts, in what order to read the export and docs, what the specification does not decide, and which client-observed transport facts are not yet specification text.
- Added verification-workbench findings F-0026 (assignment mode offsets) and F-0027 (assignment TARGET position) with evidence-overlay entries; extended F-0022 (A/B BALANCE at stored 49 and 51, now eight pairs), F-0024 (SYSTEM assignment parts 5 and 6 paired with the panel, parts 2-4 consistent with the guide) and F-0025 (window behaviour confirmed on all eight slots). Reads only, one pedal, firmware unrecorded.
- `assignment:ASSIGN MODE` moved from record offset 4 to 1 and `assignment:MODE` from offset 1 to 4; interpretation `observed` on slots A7 and A8, A1-A6 untested; source offsets kept as `superseded_claim`.
- `assignment:TARGET` is now a four-nibble unit at record offset 5 (was a three-nibble unit at offset 6), equal to the position in the Parameter Guide's TARGET list; interpretation `correlated`. The width is a specification decision: the leading byte cannot be set by any of the 1380 entries, and the pedal answers only the whole four-byte unit.
- `assignment:PREF?` is `contradicted`, non-authoritative and superseded by `assignment:TARGET`; its source offset moved into `superseded_claim` because it overlaps the TARGET unit. PREF is byte 0 of the SYSTEM-ASSIGN record only.
- `system:SYSTEM-ASSIGN 1-8` interpretation `correlated`; noted PRESET labels `MEMORY É` and `MEMORY Ç` as probable text artefacts, kept as printed.
- `memory:MIXER A/B BALANCE` uncertainty updated: eight pairs, four predicted, including the knee at 49 and 51.
- Added unknowns U-ADDR-003, U-BYTE-002 and U-ENUM-002; reworded U-ADDR-002 and U-ENC-003.
- Added a draft intake agreement for verification-workbench findings ([docs/workbench-intake.md](docs/workbench-intake.md)) with `schema/intake.schema.json`, a sanitized example, and validation and tests. The intake ledger, check tool and workbench exporter are agreed but not built.
- This is a breaking change for consumers that read the assignment record by offset: re-export, re-pin and re-validate downstream. The export revision label changes from `s3` to `2026-12-20.1`.
- The export `revision` is now `YYYY-MM-DD.N`, stored in the new `REVISION` file and bumped on every content change (previously the label `s3` was hard-coded and shared by several different exports). Added tests that refuse a changed export with an unchanged or lower revision, and `generate.py check` now also fails when `canonical/ex4-spec.json` is not current.

## 2026-12-19

- Added verification-workbench findings F-0021 through F-0025 (read-only, one pedal, firmware unrecorded) with evidence-overlay entries and a separate provenance layer.
- `system:MEM EXTENT MIN` and `MAX` now declare `nibbles: 2` (two wire bytes of two nibbles); interpretation `observed`.
- `memory:MIXER A/B BALANCE` display text corrected to the saturating form; the source text is kept as `superseded_claim`; interpretation `correlated`.
- `memory:MIXER SPREAD` interpretation `correlated`; `assignment:PREF?` and `assignment:TARGET` marked `disputed` with offsets and source labels unchanged.
- Corrected the nib2 worked example (`07 04` is 116, not 74).
- Added unknowns U-ENC-002, U-ENC-003 and U-ADDR-002; reworded U-ENC-001.

## 2026-12-18

- Created the standalone EX-4 specification baseline from existing local AEX4 records.
- Added modular JSON-compatible YAML, Draft 2020-12 schema, offline validation, deterministic generators, sanitized findings, unknowns, contradictions, and coverage reporting.
- Excluded private captures, preset names, raw journals, qualification ledgers, proprietary manuals, and AEX4 history.
