# Memory layout

The sparse preset layout contains name, chain/topology metadata, utility blocks, four effect headers and four 355-byte effect parameter regions, master settings, MEMORY MIDI records, and assignments. The authoritative block list is in `spec/addresses.yaml`; field definitions retain source labels in `spec/memory.yaml`.

The mapping does not justify treating the total 1,731 bytes as one contiguous read. Unknown gaps and unexplained regions remain visible as unknown rather than being assigned meanings.

The field model distinguishes definition templates from resolved instances: MEMORY MIDI is repeated for four sets, assignments for eight records, and effect parameters for four slots. `TEMP` is the current unsaved sound. Existing records show recall restoring the tested temporary image; a stored memory can also be replaced over MIDI, and that survives a power cycle (F-0038, F-0050). This specification authorizes no write: stored-memory, SYSTEM, routing, and bulk-load writes remain blocked by it.
