# Open questions carried forward

These are questions already present in the AEX4 records. They are not a new research plan.

- Which of SYSTEM bytes `10 00 60 04` and `05` is MIDI IN THRU and which is USB IN THRU (F-0049), and what does the pedal do with a memory outside the memory extent, or with MIN above MAX (F-0064)?
- Does the CHAIN screen confirm that node 8 is S/R (F-0052), are divider, branch and mix the same nodes in all layouts, and how do utility PLACE bytes interact with initialization?
- Does the panel hide the parameters that the Parameter Guide limits to a TYPE, VOICE or MODE (F-0051), and what are the complete displayed enumerations?
- What do Bank Select without other messages and PC OFF do? All four MEMORY MIDI sets transmit (F-0042).
- What are the boundaries and semantics of the 40-43 GEAR SUITE regions?
- Do a SYSTEM ASSIGN record (F-0046) and a memory extent (F-0064) written over MIDI survive a power cycle? Stored-memory writes do (F-0038). Other SYSTEM bytes, partial blocks and bulk load are untested.
- Does a stored or SYSTEM record of an FX TRIGGER preset follow the effect, as the temporary one does (F-0057, U-REL-002)?
- How does an assignment start after loading when the stored value is neither MIN nor MAX, or its source is a CC (F-0059, U-REL-003)?
- Does an assignment to FX TYPE switch on an FX that is off (F-0061), and do DRIVE, DELAY LEVEL and MASTER MEM LEVEL accept 0 on their own screens, as they do in an assignment (F-0058, U-ENC-004)?
- Does the pedal answer a universal Identity Request (U-PROTO-003)?
- Are there firmware-specific differences? Existing firmware identifiers are generally unrecorded.

The answers require separate approved research. This repository records them as unknown and does not infer values from raw captures.
