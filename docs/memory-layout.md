# Memory layout

The sparse preset layout contains name, chain/topology metadata, utility blocks, four effect headers and four 355-byte effect parameter regions, master settings, MEMORY MIDI records, and assignments. The authoritative block list is in `spec/addresses.yaml`; field definitions retain source labels in `spec/memory.yaml`.

The mapping does not justify treating the total 1,731 bytes as one contiguous read. Unknown gaps and unexplained regions remain visible as unknown rather than being assigned meanings.
