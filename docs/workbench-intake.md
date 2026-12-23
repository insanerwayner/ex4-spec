# Intake agreement: verification workbench and specification

Status: **draft agreement**. The specification side has adopted it. The workbench side has not yet reviewed it or built its exporter.

This document fixes how an independent verification client, today the EX-4 verification workbench, reports findings to this repository, and how this repository answers. It replaces the earlier practice of hand-written handoff notes. It does not change what counts as evidence, and it does not move authority between the projects.

## Parties and authority

| | Workbench | Specification |
| --- | --- | --- |
| Decides | What was observed, under what scope and prediction discipline | What the specification says: interpretation, classification, source status, finding ids |
| Never decides | Interpretation, source status, finding ids, persistent-write or audio evidence | What was observed on a device |
| Consumes | `canonical/ex4-spec.json` only | A submission file passed to it explicitly |
| Never does | Duplicate authoritative field data; infer write permission | Execute workbench code; reach into the workbench repository; publish private evidence |

A submission is proposed evidence. The maintainer reviews it and edits `spec/`, `findings/` and `research/` by hand. Nothing is applied automatically.

## What exists now

| Item | State |
| --- | --- |
| [`schema/intake.schema.json`](../schema/intake.schema.json) | Built, validated by `tools/validate.py` and tests |
| [`examples/finding-submission.json`](../examples/finding-submission.json) | Built, checked against the schema |
| [`schema/transport-intake.schema.json`](../schema/transport-intake.schema.json) and [`examples/transport-submission.json`](../examples/transport-submission.json) | Built, validated by `tools/validate.py` and tests; the workbench does not vendor it yet |
| Intake ledger [`findings/intake.yaml`](../findings/intake.yaml) ([schema](../schema/intake-ledger.schema.json)), exported as `findings.intake` | Built, checked by `tools/validate.py` against findings, definitions and unknowns; seeded with the handoffs received before this format existed |
| `tools/intake.py check <file>` and `tools/intake.py ledger` | Built, tested; `check` reads one file, applies no edit, and exits 0 (valid and current), 1 (invalid) or 2 (valid but stale) |
| Workbench `export-finding` command | The workbench's step; see its `docs/intake-agreement.md` |

## The submission

One file per question, not per session, named `<submission_id>.finding.json` and kept in the workbench repository next to its narrative write-up. The narrative stays for human readers and is never ingested; the JSON is the contract.

A submission carries:

- **Identity.** `submission_id` (date of first observation plus a slug, never reused), `title`, `status` (`submitted` or `withdrawn`), and a relative `narrative` pointer.
- **Pin.** The canonical `revision` and `sha256` that every observation and every `from` value was checked against.
- **Scope.** Device model, firmware (a version or the literal `unrecorded`), memory area, slots, the operations used (`rq1_read`, `operator_panel_change`, `host_temporary_write`), the number of distinct pedals, and the date.
- **Observations.** Each names a definition ref and not an address, since the specification resolves addresses. Each has the read length, whether the pedal answered, the field bytes only, the panel text read at the same moment, and whether the expected value was fixed before the read. An optional journal digest lets the owner audit later without publishing the journal.
- **Statements.** Each is `demonstrated` (must cite observations), `inferred` (must say what it rests on) or `unknown`. This keeps the three layers apart, as the findings index does.
- **Proposed changes.** Definition ref, a dotted path into the normalized definition, the `from` value in the pinned export, the `to` value, the basis, and an optional suggested interpretation status.
- **Evidence axes.** Only the axes a verification client measures: `front_panel_observation`, `host_read`, `host_temporary_write`, `restoration`, `independent_replication`. Source status, semantic confidence, persistent write and audio verification are the specification's and are rejected by the schema.
- **Decisions requested.** For a point that reads cannot settle: the question, at least two options with their consequences, a statement of what the reads cannot distinguish, and the workbench's recommendation. The recommendation is not a decision.
- **Remaining unknowns**, each with the observation that would settle it; **limitations**; and **extends**, the existing finding ids the submission adds to.
- **Privacy attestation.** Raw captures, local paths and serial numbers are declared absent. Payloads are minimal field bytes, never whole frames or journals.

A `suggested_classification` may be included. It is a suggestion.

Free text may not contain absolute paths or raw-MIDI port names; the schema rejects both. Interface and device names that cannot be detected mechanically must still be left out.

### Transport submissions

A fact about the connection between a host and the pedal names no definition, so it has its own contract, `kind: ex4-transport-submission`, in a file named `<submission_id>.transport.json`. Any client may send one. Use it for reply timing, echoes, unanswered or unexpected replies, disconnects and similar.

It shares the identity, pin, privacy attestation, `extends` and withdrawal rules above, and replaces observations of fields with:

- **Runs.** Connection, operations, number of exchanges, the client's quiet interval, and the pedal settings that can change traffic, each with who stated it.
- **Measurements.** A named quantity over one or more runs, with its unit, count and statistics. Summaries only: no frames, captures or journals.
- **Statements.** `demonstrated` cites measurements. `inferred` must also say, in `alternatives`, what else could explain it. Causes are the usual mistake here: a change of host, router or setting is easily read as a property of the pedal.
- **Concerns.** The `protocol` entries and unknowns it bears on. It proposes no text, so it cannot go stale; the specification writes the wording.
- **Client policy.** Timeouts, quiet intervals and budgets the client chose, listed so that they stay out of the specification.

A fact about a field, including how it reacts to a write, uses the field submission. A session that shows both sends one of each. Anything that fits neither is still a handoff.

### Withdrawal

A submission can be withdrawn with a reason, for example when a panel reading was paired with the wrong record. A withdrawn submission needs no observations. The specification records the withdrawal and removes any claim that rested only on it.

## Staleness

The pin is required, but the whole-export SHA is not the staleness test. The specification checks each proposed change's `from` against the current export. A mismatch marks that change `stale` and returns it without judging the finding, so an unrelated edit elsewhere does not force a resubmission. The workbench already tests the same thing against its own pin.

## What the specification does with a submission

The specification assigns finding ids, classification and interpretation status, edits the definitions, and records one disposition per submission. The planned vocabulary is:

| Disposition | Meaning |
| --- | --- |
| `accepted` | Applied as proposed |
| `accepted_modified` | Applied with changes, with the reason recorded |
| `deferred` | Held, with what is needed |
| `stale` | A `from` no longer matches; resubmit against the current export |
| `rejected` | Not applied, with the reason |

Each ledger entry records the submission id, disposition, reason, finding ids and definition refs touched, any decision made with its rationale, and the revision label of the export that carries it. The digest is not stored, because an export cannot contain its own SHA-256; a consumer computes it from the artifact it pinned. No submission is dropped silently.

The ledger is exported under `findings.intake` in the canonical artifact. The workbench then learns outcomes from the export it already pins, and the list of items awaiting review is derived from submissions it holds that the pinned export does not yet answer. The hand-kept review list is retired.

## Intake tool

`tools/intake.py check <file>` reads `kind` to choose the contract. For a field submission it validates the schema, the pin, the `from` values, id cross-references (statement to observation, change to statement, recommendation to option) and the repository's privacy checks. It prints a review summary and a scaffold of the finding and evidence entries, and reports each change as `current`, `already_applied` or `stale`. For a transport submission it validates the schema, the id references, the order of the statistics and that the findings, unknowns and protocol entries named exist, and prints each inference with what was not excluded. It reads the file it is given and nothing else, takes the path as an argument, and applies no edit.

## Versioning

`intake_version` is 1 and `transport_version` is 1; the two contracts are versioned separately. Each schema rejects unknown keys, so any change to the contract is a new version, announced in the changelog. The workbench vendors the schema with a checksum and fails its tests if the sibling copy drifts.

## Revision label

From 2026-12-20 the export's `revision` is `YYYY-MM-DD.N`: an ISO date and a counter that restarts each day, such as `2026-12-20.1`. It is stored in the repository's `REVISION` file and bumped by the maintainer whenever the exported content changes; it is never read from a clock, so generation stays deterministic. Tests refuse an export that differs from the committed one but keeps its revision, or lowers it, and `python tools/generate.py check` refuses a `canonical/ex4-spec.json` that is out of date. A label therefore names one export, and the SHA-256 still pins its exact bytes. Submissions made before this date pin the old label `s3`, which several different exports shared; those pins are identified by their SHA-256.

## Not settled

- **Earlier transport handoffs.** F-0028 to F-0031 arrived as prose and are not replayed as transport submissions; reconstructing their measurements would add nothing. The new contract has been used by AEX4 once and has not been reviewed by the workbench.
- **Build order (done on this side).** Suggested: ledger and `check` tool on the specification side, then the exporter on the workbench side, then replay the existing findings as submissions to test both.
