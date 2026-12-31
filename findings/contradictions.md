# Corrected readings

Where the pedal showed something else than the source says, or than an earlier finding. The source's own label stays in the data beside the correction. What is still disputed or open is in [open questions](../research/open-questions.md).

## STRUCTURE

The source had `02 00 00` as the structure, a confirmed list of five values. When PARALLEL1 was chosen on the pedal, that byte stayed as it was and eleven others changed (F-0001). So it is not the structure on its own.

Walking through all five structures showed a code of three bytes: `02 00 00`, `01 50 03` and `01 60 00` (F-0015). ex4-editor came to the same three bytes by itself. That the bytes tell about divider and mixer is likely, but nobody has listened for it.

## CHAIN and the places of NS and FV

The source reads CHAIN as a list in which each block names the next. Stored presets and arrangements tried on the pedal agree. It does not explain the branches by itself; F-0016 found the marks for them. F-0018 shows that the same structure and the same PLACE values can stand beside different orders, so the general rule is still open.

## What the source calls confirmed

The labels of the source, `confirmed`, `assumed` and `unknown`, stay in the data as `source_status`. A finding does not change them, so that it stays visible who said what.

## A/B BALANCE display text (F-0022)

The source mapping describes `memory:MIXER A/B BALANCE` as shown `A:B = (100-value):value`. Eight values read while the screen showed them (stored 0, 25, 26, 49, 50, 51, 76, 100 against panel `100:0`, `100:50`, `100:52`, `100:98`, `100:100`, `98:100`, `48:100`, `0:100`) contradict that text and fit a saturating display, `A = min(100, 2*(100-value))` and `B = min(100, 2*value)`. Four of the eight were predicted before the read. The definition now carries the saturating text with the source text retained as `superseded_claim`; the stored `u8` range 0-100 is not in question, and the source label stays `assumed`. Eight points do not strictly exclude other piecewise forms.

## nib2 worked example (F-0023)

`encodings.display_conversion.nibbles` said that nib2 `07 04` represents decimal 74, while its own rule (most-significant nibble first) gives `0x74` = 116. Hardware pairs on `MASTER BPM` (panel 73 read `04 09`, panel 213 read `0D 05`) agree with the rule, not the example, so the example was corrected to 116. Two-byte `nib2` reads also separate the nibble reading from a seven-bit reading at values above 127.

## Assignment PREF? and TARGET windows (F-0025, F-0027)

The source one-byte read of `assignment:PREF?` (offset 5) and three-byte read of `assignment:TARGET` (offset 6) are unanswered on all eight slots, while a four-byte read at offset 5 answers. With the SYSTEM-ASSIGN record carrying PREF at its own byte 0 (F-0024), `PREF?` is a mis-split of a four-byte unit. F-0027 then paired that unit with panel TARGET labels: its value equals the position in the Parameter Guide's TARGET list at 18 distinct positions, thirteen predicted before the read. `assignment:TARGET` is now the four-nibble unit at offset 5 and `assignment:PREF?` is `contradicted`, non-authoritative and superseded by it, with the source offsets and encodings kept as `superseded_claim` and the source labels unchanged. The four-nibble width is a specification decision, not a measurement: no entry of the 1380-entry list can set the leading byte, so a zero byte followed by a three-nibble value reads identically, and only the whole four-byte unit is answered.

## Assignment ASSIGN MODE and MODE offsets (F-0026)

The source mapping places `assignment:ASSIGN MODE` at record offset 4 and `assignment:MODE` at offset 1. On slots A1, A4, A7 and A8, changing ASSIGN MODE from PRESET to MANUAL moved only offset 1, and changing MODE from TOGGLE to MOMENT moved only offset 4; each returned to baseline when the panel was restored, and the A7 predictions were fixed before the reads. The offsets are swapped, with the source offsets kept as `superseded_claim` and the source labels unchanged. The swap was first observed on these four slots and applied to the shared record layout; A2, A3, A5 and A6 then showed the same (F-0076), so it holds for all eight. The SYSTEM-ASSIGN record shows the same alignment (byte 2 and byte 5), by inference. The MODE byte is populated in PRESET records too, so "only with ASSIGN MODE = MANUAL" describes what the panel exposes, not the stored byte.

## Not settled by agreement alone

- A CHAIN that reads well as a list of successors does not establish what every node is, or how the routing sounds.
- Where NS and FV stand in stored presets fits a rule, which does not make it the rule of the firmware.
- That RATE works the same on another BOSS model is not evidence for the EX-4.
