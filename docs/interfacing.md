# Write a program for the EX-4: where to start

For anybody who writes an editor, a controller or a test tool. This page says what to read in which order. It does not choose a MIDI library, waiting times or rules for writing; those are yours.

## Read in this order

1. **[Common tasks](tasks.md)** has complete messages for the usual things, and what to look out for. It may be all you need.
2. **[Protocol](protocol.md)** explains a message, with one request and its answer in full, and [addressing](addressing.md) how addresses count.
3. **The export,** `canonical/ex4-spec.json`, for the data. Keep a copy with your program and note its `revision`, so that you know what your program was built on. Its `metadata` explains the words it uses. [use_spec.py](../examples/use_spec.py) looks up a setting in it, from the name to the address and the meaning of its bytes; start from that.
4. **[Timing](timing.md),** before you decide how long to wait.
5. **What may be sent.** Nothing here promises that a write is safe. `protocol.semantics` in the export marks writes to stored memories, system settings and routing as blocked, which means: not cleared for everybody. Common tasks shows the ones that worked, how, and how to go back. Whether your program sends them is your decision, and that of its user. [Never replay a dump](bulk.md).

## What is where in the export

| Question | Where |
| --- | --- |
| Where is a setting, and how wide is it? | `definitions[].address`; the FX starts are in `memory.memory.fx_blocks` |
| How is it stored? | `definitions[].encoding`. A value outside `raw_range` can still be right: look in `special_values` |
| When does it apply? | `definitions[].condition` |
| How sure is it? | `definitions[].interpretation` is how this reference reads it, `evidence_refs` what was seen, `source_claim` what the source says. A source that says "confirmed" is not evidence. Do not use a setting whose `authoritative` is false |
| What exactly was seen? | `findings.findings`, by number: `scope`, `limitations` and `verification` |
| Lists of names | `enumerations.tables`, `effects.fx_types`, `assignments.assignments.target_list` |
| Messages and the connection | `protocol` |

What nobody knows yet is not in the export; it is in [`research/unknowns.yaml`](../research/unknowns.yaml).

## When the answer is not here

Look in the [open questions](../research/open-questions.md); it may be known to be unknown. If not, open an issue, or find out and send it ([CONTRIBUTING](../CONTRIBUTING.md)). A program can hand in its results as a file ([intake](../maintainers/intake.md)). Another project's notes, or how another BOSS model does it, say where to look, but not how the EX-4 is.
