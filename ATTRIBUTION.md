# Attribution

Two bodies of work are in this repository. Please credit both.

## From HungryJos and the contributors of ex4-editor

[hungryjos/ex4-editor](https://github.com/hungryjos/ex4-editor), MIT, copyright (c) 2026 The EX-4 editor contributors. From its `mapping.json` and `targets.json`:

- the names, addresses, widths and ranges of nearly all settings,
- the codes of the effects and the order in which the pedal lists them,
- the value lists, such as note lengths and frequencies,
- the list of the 1,380 assignment targets, and
- the reading of CHAIN as a list in which each block names the next.

Revision `804ca6c` is where this repository began. Later changes were taken over from `e609c63` and `102a7e0`. No code was copied.

## From this repository

- The [findings](findings/index.yaml): what was tried on a pedal or worked out from its data, with scope and limits.
- The corrections that followed from them ([corrected readings](findings/contradictions.md)).
- A few settings that the map did not have or did not name: seven of the MIDI settings and both THRU settings, the second byte of the layout code, and HUMANIZER MANUAL.
- What was found out about timing, echoes, loading and saving memories, assignment presets, routing and the memory extent.
- The documents, the examples, the format of the data and the tools.

`source_claim.origin` in the export says for each setting who first mapped it.

## Ideas from other projects

Facts about other BOSS models said where to look on the EX-4. Nothing was copied from them, and they are no evidence for the EX-4.

- [VController](https://github.com/sixeight7/VController_v3): on an SY-1000, `7F 00 01 00` takes the number of a patch as a command. The EX-4 has it too (F-0062).
- [gx10-re](https://github.com/psoetens/gx10-re): the editor of the GX-10 first writes 1 to `7F 00 00 01` (F-0062), and `7F 00 00 02` is its running mode (F-0065).
- [OpenGX100-Editor](https://github.com/lucasbossle/OpenGX100-Editor): what the values at `7F 00 00 02` mean on a GX-100 (U-ADDR-001).

## BOSS and Roland

The project is unofficial and not connected with either. Names of effects and settings, and the lists of values, are used as facts that say which setting is meant. The Parameter Guide was read, and findings say where they rest on it. None of its pages, and no software or artwork, is included.
