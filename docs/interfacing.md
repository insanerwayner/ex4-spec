# Interfacing with the hardware: where to start

This repository is the authority for how the EX-4 speaks. A client that talks to the pedal, such as an application or a verification tool, starts here and follows the order below. This page routes; it does not restate the specification, and it does not choose a transport, timeouts or write policy for any client.

## Read in this order

1. **The pinned export.** Load `canonical/ex4-spec.json` and record its `revision` and SHA-256. Everything below is read from that artifact, so a client always knows which specification it followed.
2. **Framing and exchange.** The export's `protocol` section holds framing, `rq1`, `dt1`, `checksum`, `transport`, `semantics` and `bulk`. The prose is in [protocol.md](protocol.md), [sysex.md](sysex.md) and [checksums.md](checksums.md). Start with the complete worked RQ1 and DT1 exchange in `protocol.md`.
3. **Addresses.** Four base-128 digits, not hexadecimal arithmetic: [addressing.md](addressing.md). Where a field lives, how wide it is and how repeated records are laid out are in `definitions[].address` and [memory-layout.md](memory-layout.md).
4. **A field.** For any field, `definitions[]` gives the source claim, the specification's interpretation and the evidence references as three separate things. Do not read the source label as verification.
5. **How well it is known.** Look up the field's findings in `findings/index.yaml` (scope, limitations, verification axes) and its unknowns in `research/unknowns.yaml`. A known unknown is an answer; it means the specification cannot tell you yet.
6. **What may be sent.** The specification authorizes no write. `protocol.semantics` states that stored-memory, SYSTEM, routing and bulk-load writes are blocked, and [bulk-dump.md](bulk-dump.md) and [bulk-load.md](bulk-load.md) say never to replay a dump. Whether a client may write a temporary field is that client's policy, bound to its own evidence.

## Which question goes where

| Question | Where |
| --- | --- |
| What does a frame look like, and how is it checked? | `protocol` in the export; [protocol.md](protocol.md), [sysex.md](sysex.md) |
| How do I address a byte or a repeated record? | [addressing.md](addressing.md), [memory-layout.md](memory-layout.md), `definitions[].address` |
| What does a field mean and how is it encoded? | `definitions[]`, `enumerations`, `encodings` |
| Is that verified, and how far? | `findings`, `evidence`, [methodology.md](methodology.md) |
| What does the pedal do over time on the wire? | [timing.md](timing.md), `protocol.transport`, unknown `U-PROTO-001` |
| Does the answer depend on firmware? | [firmware.md](firmware.md); most findings record it as unrecorded |
| What can I publish about what I saw? | [privacy.md](privacy.md) |

## What the specification does not decide

Transport choice, receive timeouts and quiet intervals, request budgets and rate, device locking, retry policy, and write authorization belong to each client. The specification records what has been observed about them, with its scope, and nothing more. A client that sets such a value cites the evidence it rests on and treats the value as its own policy, not as a property of the device.

## Observed by clients, not yet stated here

These facts are relied on by the existing clients but are not yet specification text. Until a finding states them, treat them as client observations, not as guarantees.

| Observation | Observed by | Status |
| --- | --- | --- |
| The protocol has no transaction ids, so a late reply can look like the answer to a later identical request; clients end the exchange on any ambiguity. | AEX4 transport records | Not yet in `protocol` |
| Exclusive access to the pedal is needed for the same reason: two hosts reading at once cannot tell their replies apart. | AEX4, verification workbench | Not yet in `protocol` |
| Read windows must start on a parameter-unit boundary and cover whole units; a window that starts inside a multi-byte unit gets no reply. | Verification workbench ([F-0021](../findings/index.yaml), F-0025) | Observed for the fields tested |
| Reply latency, chunking inside a reply and the quiet interval after a reply, measured over 284 exchanges in one session. | AEX4 stage-one benchmark | Queued for intake; [timing.md](timing.md) is session-scoped until then |
| On at least one host the USB controller dropped for several seconds, and the numeric ALSA card index changed across re-enumeration. | Verification workbench | Queued for intake |

## When the answer is not here

1. Check [`research/unknowns.yaml`](../research/unknowns.yaml). It may already be a recorded unknown.
2. If it is a protocol or device fact, ask for it to be established: raise it as a question for the maintainer, or have the client that observed it submit a finding under the [intake agreement](workbench-intake.md). New protocol discoveries originate here.
3. Do not adopt another project's private notes as authority. A discovery made by a client, including a measured constant, reaches the specification as a finding with its scope and limitations, and only then is cited as specification.
