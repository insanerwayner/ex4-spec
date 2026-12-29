# Corrected readings

Where the pedal showed something else than the source says, or than an earlier finding. The source's own label stays in the data beside the correction. What is still disputed or open is in [open questions](../research/open-questions.md).

## STRUCTURE

The source mapping labeled `02 00 00` as a confirmed five-value `STRUCTURE` selector. Stage 3F showed that selecting PARALLEL1 left this byte unchanged while eleven other bytes changed. The original single-byte interpretation was therefore contradicted and routing writes were blocked.

F-0015 later recorded an existing layout walk in which five displayed layouts correlated with a three-byte code: `02 00 00`, `01 50 03`, and `01 60 00`. The local AEX4 record also notes that an upstream audit independently arrived at the same three-byte code. This is a replication of the code, not a reversal of the earlier evidence: the single-byte selector interpretation remains incorrect, while the broader divider/mixer reading is supported but not audibly verified.

## CHAIN and utility placement

The upstream successor-list reading is consistent with corpus permutations and selected on-pedal arrangements, but a single successor cycle does not by itself explain branches. F-0016 adds observed branch markers; F-0018 shows that identical layout and PLACE values can accompany different CHAIN orders. The general placement rule is not resolved.

## Confidence versus source labels

The source mapping's `confirmed`, `assumed`, and `unknown` labels are preserved as `source_status`. They are not overwritten by `observed`, `replicated`, `disputed`, or `unknown` finding classifications. This prevents a corrected independent interpretation from silently rewriting source provenance.

## A/B BALANCE display text (F-0022)

The source mapping describes `memory:MIXER A/B BALANCE` as shown `A:B = (100-value):value`. Eight panel/read pairs from the verification workbench (stored 0, 25, 26, 49, 50, 51, 76, 100 against panel `100:0`, `100:50`, `100:52`, `100:98`, `100:100`, `98:100`, `48:100`, `0:100`) contradict that text and fit a saturating display, `A = min(100, 2*(100-value))` and `B = min(100, 2*value)`. Four of the eight were predicted before the read. The definition now carries the saturating text with the source text retained as `superseded_claim`; the stored `u8` range 0-100 is not in question, and the source label stays `assumed`. Eight points do not strictly exclude other piecewise forms.

## nib2 worked example (F-0023)

`encodings.display_conversion.nibbles` said that nib2 `07 04` represents decimal 74, while its own rule (most-significant nibble first) gives `0x74` = 116. Hardware pairs on `MASTER BPM` (panel 73 read `04 09`, panel 213 read `0D 05`) agree with the rule, not the example, so the example was corrected to 116. Two-byte `nib2` reads also separate the nibble reading from a seven-bit reading at values above 127.

## Assignment PREF? and TARGET windows (F-0025, F-0027)

The source one-byte read of `assignment:PREF?` (offset 5) and three-byte read of `assignment:TARGET` (offset 6) are unanswered on all eight slots, while a four-byte read at offset 5 answers. With the SYSTEM-ASSIGN record carrying PREF at its own byte 0 (F-0024), `PREF?` is a mis-split of a four-byte unit. F-0027 then paired that unit with panel TARGET labels: its value equals the position in the Parameter Guide's TARGET list at 18 distinct positions, thirteen predicted before the read. `assignment:TARGET` is now the four-nibble unit at offset 5 and `assignment:PREF?` is `contradicted`, non-authoritative and superseded by it, with the source offsets and encodings kept as `superseded_claim` and the source labels unchanged. The four-nibble width is a specification decision, not a measurement: no entry of the 1380-entry list can set the leading byte, so a zero byte followed by a three-nibble value reads identically, and only the whole four-byte unit is answered.

## Assignment ASSIGN MODE and MODE offsets (F-0026)

The source mapping places `assignment:ASSIGN MODE` at record offset 4 and `assignment:MODE` at offset 1. On slots A1, A4, A7 and A8, changing ASSIGN MODE from PRESET to MANUAL moved only offset 1, and changing MODE from TOGGLE to MOMENT moved only offset 4; each returned to baseline when the panel was restored, and the A7 predictions were fixed before the reads. The offsets are swapped, with the source offsets kept as `superseded_claim` and the source labels unchanged. The swap is observed on four of eight slots (A1, A4, A7 and A8) and applied to the shared record layout; slots A2, A3, A5 and A6 are untested. The SYSTEM-ASSIGN record shows the same alignment (byte 2 and byte 5), by inference. The MODE byte is populated in PRESET records too, so "only with ASSIGN MODE = MANUAL" describes what the panel exposes, not the stored byte.

## Not settled by agreement alone

- A CHAIN that reads well as a list of successors does not establish what every node is, or how the routing sounds.
- Where NS and FV stand in stored presets fits a rule, which does not make it the rule of the firmware.
- That RATE works the same on another BOSS model is not evidence for the EX-4.
