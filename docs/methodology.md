# Methodology and evidence model

The repository began on 2026-12-18 from existing records of the AEX4 project. Since then it takes findings from programs that read and write a pedal, AEX4 and a verification workbench. It never touches a device itself.

For each field, keep these questions separate:

| Axis | Values used in this baseline |
| --- | --- |
| Address | known, unknown, or disputed |
| Read behavior | unknown, observed, replicated |
| Encoding | unknown, inferred, documented, observed |
| Display correlation | unknown, observed, replicated, disputed |
| Numeric boundaries | unknown, documented, observed |
| Temporary write | unknown, observed, replicated |
| Restoration | unknown, observed, replicated |
| Persistent write | unknown, observed |
| Audio behavior | unknown, observed |

The evidence overlay additionally separates source status, semantic confidence, front-panel observation, host-issued read verification, host-issued temporary-write verification, restoration verification, persistent-write verification, audio verification, and independent replication. A front-panel observation is never represented as a host-issued write.

The finding index records the applicable values. A claim can be `documented` in a source record and still be `unknown` for independent behavior. Direct demonstrations are scoped to the preset, slot, firmware, and operation recorded by AEX4; generalizations from a codec class or corpus are labeled as such.

## Publication hygiene

Sanitized summaries may mention addresses, block sizes, finding IDs, counts, and generic slot labels. They must not include raw SysEx streams, personal names, preset/song names, serial numbers, private paths, qualification ledgers, correspondence, credentials, or proprietary manuals.
