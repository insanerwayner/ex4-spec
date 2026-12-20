# Overview

The EX-4 reference has three claim layers:

| Layer | Meaning | Example |
| --- | --- | --- |
| Source mapping | A label or codec carried by the existing AEX4 mapping | `STRUCTURE` source label at `02 00 00` |
| Independent evidence | What AEX4 records observed, replicated, or contradicted | the three-byte routing code in F-0015 |
| Publication state | Whether this repository may redistribute the material | mapping notice still requires review |

The layers are not a confidence ladder. They are separate properties of a claim.

## Read path

```mermaid
sequenceDiagram
  participant C as Developer client
  participant S as Spec modules
  participant E as Evidence records
  C->>S: Read protocol/address/field definition
  S-->>C: Source label and encoding
  C->>E: Check related finding
  E-->>C: Scope, verification axes, limits
  C->>C: Decide whether a read-only operation is justified
```

No write operation is implied by the data. In particular, routing writes remain blocked even though the current evidence supports a three-byte layout code.

A client that talks to the pedal should start at [interfacing.md](interfacing.md), which gives the reading order and says what this specification does and does not decide.
