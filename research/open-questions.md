# Open questions carried forward

These are questions already present in the AEX4 records. They are not a new research plan.

- What do the unexplained SYSTEM bytes mean, and how does the memory extent encode values beyond the observed range (the two-byte nibble width is now observed, F-0021)?
- Which CHAIN nodes represent divider, branch, mix, and S/R in all layouts, and how do utility PLACE bytes interact with initialization?
- Are effect parameters algorithm-dependent beyond the COMPRESSOR evidence, and what are the complete displayed enumerations?
- What are the semantics of nonzero MEMORY MIDI sets 2-4, Bank Select without other messages, and PC OFF?
- What are the boundaries and semantics of the 40-43 GEAR SUITE regions?
- Which operations, if any, persist to stored memory or SYSTEM, and what recovery procedure is safe?
- Are there firmware-specific differences? Existing firmware identifiers are generally unrecorded.

The answers require separate approved research. This repository records them as unknown and does not infer values from raw captures.
