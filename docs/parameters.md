<!-- Made by tools/generate.py docs. Change the data, not this page. -->
# Parameters

Every setting of the EX-4 that is mapped: where it is, what the screen shows and what is stored. [Common tasks](tasks.md) shows how to use it, and `canonical/ex4-spec.json` has the same for programs.

- **Addresses** are four base-128 digits; add them with a carry at 128 ([addressing](addressing.md)). Those of a preset are given for the **current sound** at `30 00 00 00`. For memory U*n*, add *n* × `00 04 00 00`: U001 starts at `30 04 00 00`.
- **More than one byte** is a number in half-bytes, the highest first: 120 is `07 08`. Always read or write all bytes of a setting.
- **Known** says what the reading rests on. **compared**: read from a pedal, and it matched the screen or what the pedal sent, often at one or two values. **inferred**: follows from other evidence. **source**: from the mapping this began with, not compared here. **unknown**: what the byte does is not known. **wrong**: kept so that nobody uses it by mistake. Findings are in [index.yaml](../findings/index.yaml).

Contents: [Preset](#preset) · [Memory MIDI](#memory-midi) · [Assignments](#assignments) · [System](#system) · [Effect types](#effect-types) · [Effects](#effects) · [Value lists](#value-lists)

## Preset

The effect blocks are under [Effects](#effects).

| Address | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 30 00 00 00 | 16 | name | 16 characters | ASCII, spaces at the end | source (F-0010) |
| 30 00 10 00 | 16 | CHAIN | the order of the blocks | [routing](routing.md) | inferred (F-0016) |
| 30 01 20 00 | 1 | FV POSITION | 0 to 100 | as shown | source |
| 30 01 20 01 | 1 | FV MIN | 0 to 100 | as shown | compared (F-0033, F-0039) |
| 30 01 20 02 | 1 | FV MAX | 0 to 100 | as shown | compared (F-0033, F-0039) |
| 30 01 20 03 | 1 | FV CURVE | 0 = SLOW1; 1 = SLOW2; 2 = NORMAL; 3 = FAST | the number | compared (F-0039) |
| 30 01 30 00 | 1 | NS1 SW | OFF, ON | 0, 1 | source (F-0018) |
| 30 01 30 01 | 1 | NS1 THRESHOLD | 0 to 100 | as shown | compared (F-0033, F-0039) |
| 30 01 30 02 | 1 | NS1 RELEASE | 0 to 100 | as shown | compared (F-0033, F-0039) |
| 30 01 30 03 | 1 | NS1 DETECT | 0 = INPUT; 1 = NS INPUT | the number | source |
| 30 01 40 00 | 1 | NS2 SW | OFF, ON | 0, 1 | source |
| 30 01 40 01 | 1 | NS2 THRESHOLD | 0 to 100 | as shown | compared (F-0033, F-0039) |
| 30 01 40 02 | 1 | NS2 RELEASE | 0 to 100 | as shown | compared (F-0033, F-0039) |
| 30 01 40 03 | 1 | NS2 DETECT | 0 = INPUT; 1 = NS INPUT | the number | source |
| 30 01 50 00 | 1 | 01 50 00 |  | u8 | unknown |
| 30 01 50 03 | 1 | ROUTING DIVIDER CODE |  | second byte of the [layout code](routing.md) | compared (F-0015) |
| 30 01 60 00 | 1 | MIXER MODE |  | third byte of the [layout code](routing.md) | source (F-0015) |
| 30 01 60 01 | 1 | MIXER A LEVEL | 0 to 100 | as shown | source (F-0033) |
| 30 01 60 02 | 1 | MIXER B LEVEL | 0 to 100 | as shown | source (F-0033) |
| 30 01 60 03 | 1 | MIXER A/B BALANCE | 100:0 to 0:100 | 0 to 100, 50 = 100:100; below that A stays at 100 and B is twice the number, above it B stays at 100 | compared (F-0022, F-0075) |
| 30 01 60 04 | 2 | MIXER SPREAD | 100:0 to 0:100 | 0 to 200, 100 = 0:0; between 0 and 100 not compared | compared (F-0023, F-0075) |
| 30 01 70 00 | 1 | S/R SW | OFF, ON | 0, 1 | source |
| 30 01 70 01 | 1 | S/R MODE | 0 = NORMAL; 1 = DIRECT MIX | the number | source |
| 30 01 70 02 | 2 | S/R SEND LEVEL | 0 to 200 | as shown | source (F-0033, F-0038) |
| 30 01 70 04 | 2 | S/R RETURN LEVEL | 0 to 200 | as shown | source (F-0033, F-0038) |
| 30 01 70 06 | 1 | S/R ADJUST | 102 names, see below | the number | source |
| 30 01 70 07 | 1 | S/R INVERT | OFF, ON | 0, 1 | source |
| 30 02 00 00 | 1 | STRUCTURE |  | first byte of the [layout code](routing.md), not a choice of five | **wrong** |
| 30 02 00 01 | 1 | NS1 PLACE | 10 names, see below | the number | compared (F-0018, F-0070) |
| 30 02 00 02 | 1 | NS2 PLACE | 10 names, see below | the number | compared (F-0018) |
| 30 02 00 03 | 1 | FV PLACE | 10 names, see below | the number | compared (F-0018) |
| 30 02 00 04 | 2 | MASTER MEM LEVEL | 1 to 200 | as shown | compared (F-0033, F-0039) |
| 30 02 00 06 | 2 | MASTER BPM | 40 to 250 | as shown | compared (F-0010, F-0023, F-0039) |
| 30 02 00 08 | 1 | MASTER KEY | 12 names, see below | the number | compared (F-0033, F-0039, F-0075) |
| 30 02 00 09 | 1 | MASTER CARRYOVER | OFF, ON | 0, 1 | source (F-0033) |
| 30 02 00 0A | 1 | MASTER TEMPO HOLD | OFF, ON | 0, 1 | source (F-0033) |
| 30 02 00 0B | 1 | MASTER SEAM LEVEL | 0 to 100 | as shown | compared (F-0033, F-0039) |
| 30 02 00 0C | 1 | MASTER ALL BYPASS | OFF, ON | 0, 1 | compared (F-0059) |

**S/R ADJUST:** 0 OFF, 1 0, 2 1, 3 2, 4 3, 5 4, 6 5, 7 6, 8 7, 9 8, 10 9, 11 10, 12 11, 13 12, 14 13, 15 14, 16 15, 17 16, 18 17, 19 18, 20 19, 21 20, 22 21, 23 22, 24 23, 25 24, 26 25, 27 26, 28 27, 29 28, 30 29, 31 30, 32 31, 33 32, 34 33, 35 34, 36 35, 37 36, 38 37, 39 38, 40 39, 41 40, 42 41, 43 42, 44 43, 45 44, 46 45, 47 46, 48 47, 49 48, 50 49, 51 50, 52 51, 53 52, 54 53, 55 54, 56 55, 57 56, 58 57, 59 58, 60 59, 61 60, 62 61, 63 62, 64 63, 65 64, 66 65, 67 66, 68 67, 69 68, 70 69, 71 70, 72 71, 73 72, 74 73, 75 74, 76 75, 77 76, 78 77, 79 78, 80 79, 81 80, 82 81, 83 82, 84 83, 85 84, 86 85, 87 86, 88 87, 89 88, 90 89, 91 90, 92 91, 93 92, 94 93, 95 94, 96 95, 97 96, 98 97, 99 98, 100 99, 101 100

**NS1 PLACE:** 0 INPUT, 1 FX1, 2 FX2, 3 FX3, 4 FX4, 5 SEND/RETURN, 6 DIV(A), 7 DIV(B), 8 MIX, 9 OUTPUT

**NS2 PLACE:** 0 INPUT, 1 FX1, 2 FX2, 3 FX3, 4 FX4, 5 SEND/RETURN, 6 DIV(A), 7 DIV(B), 8 MIX, 9 OUTPUT

**FV PLACE:** 0 INPUT, 1 FX1, 2 FX2, 3 FX3, 4 FX4, 5 SEND/RETURN, 6 DIV(A), 7 DIV(B), 8 MIX, 9 OUTPUT

**MASTER KEY:** 0 C (Am), 1 Db (Bbm), 2 D (Bm), 3 Eb (Cm), 4 E (C#m), 5 F (Dm), 6 F# (D#m), 7 G (Em), 8 Ab (Fm), 9 A (F#m), 10 Bb (Gm), 11 B (G#m)

## Memory MIDI

Four sets of 13 bytes. Set 1 starts at `30 02 10 00`, set *n* at + 13 × (*n* - 1). A stored Bank, PC or CC number is one more than the pedal sends (F-0042).

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 0 | 1 | CH | 17 names, see below | the number | compared (F-0042) |
| 1 | 2 | BANK MSB | 1 to 127 | as shown; 0 = OFF | compared (F-0042) |
| 3 | 2 | BANK LSB | 1 to 127 | as shown; 0 = OFF | compared (F-0042) |
| 5 | 2 | PC# | 1 to 128 | as shown; 0 = OFF | compared (F-0042) |
| 7 | 2 | CC1# | 0 to 127 | shown + 1; 0 = OFF | compared (F-0042) |
| 9 | 1 | CC1 VALUE | 0 to 127 | as shown | compared (F-0042) |
| 10 | 2 | CC2# | 0 to 127 | shown + 1; 0 = OFF | compared (F-0042) |
| 12 | 1 | CC2 VALUE | 0 to 127 | as shown | compared (F-0042) |

**CH:** 0 OFF, 1 CH1, 2 CH2, 3 CH3, 4 CH4, 5 CH5, 6 CH6, 7 CH7, 8 CH8, 9 CH9, 10 CH10, 11 CH11, 12 CH12, 13 CH13, 14 CH14, 15 CH15, 16 CH16

## Assignments

Eight records of 22 bytes. Assignment 1 starts at `30 02 20 00`, the next ones `00 00 10 00` apart. The same record, with one byte for PREF before it, is in [System](#system). The 1380 places of TARGET are in `assignments.target_list` of the export.

| Byte | Bytes | Setting | On the screen | Stored | Only with | Known |
| --- | ---: | --- | --- | --- | --- | --- |
| 0 | 1 | SW | OFF, ON | 0, 1 |  | compared (F-0039) |
| 1 | 1 | ASSIGN MODE | 0 = PRESET; 1 = MANUAL | the number |  | compared (F-0026, F-0039, F-0076) |
| 2 | 1 | PRESET | 26 names, see below | the number |  | compared (F-0034, F-0054) |
| 3 | 1 | SOURCE | 70 names, see below | the number |  | compared (F-0034, F-0039) |
| 4 | 1 | MODE | 0 = TOGGLE; 1 = MOMENT | the number |  | compared (F-0026, F-0039, F-0054, F-0076) |
| 5 | 1 | PREF? |  | part of TARGET |  | **wrong** (F-0025) |
| 5 | 4 | TARGET | the setting it moves | its place in the TARGET list, 0 to 1379 |  | compared (F-0025, F-0027, F-0039, F-0055, F-0057, F-0061) |
| 9 | 4 | MIN | as the target shows its value | as the target stores it |  | compared (F-0039, F-0056, F-0058, F-0060) |
| 13 | 4 | MAX | as the target shows its value | as the target stores it |  | compared (F-0039, F-0056, F-0058, F-0060) |
| 17 | 3 | 17-19 |  | unknown |  | unknown |
| 20 | 1 | WAVE FORM | 0 = SAW; 1 = TRI; 2 = SINE | the number |  | compared (F-0039) |
| 21 | 1 | WAVE RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) |  | compared (F-0039) |

**PRESET:** 0 ALL BYPASS, 1 MEMORY ▼, 2 MEMORY ▲, 3 MEMORY/MANUAL, 4 TAP TEMPO, 5 FX1 OFF/ON, 6 FX2 OFF/ON, 7 FX3 OFF/ON, 8 FX4 OFF/ON, 9 SND/RTN OFF/ON, 10 FX1 TRIGGER, 11 FX2 TRIGGER, 12 FX3 TRIGGER, 13 FX4 TRIGGER, 14 NS1 OFF/ON, 15 NS2 OFF/ON, 16 MIX AB BALANCE, 17 FV PDL POSITION, 18 FX1 WAH, 19 FX2 WAH, 20 FX3 WAH, 21 FX4 WAH, 22 FX1 PEDALBEND, 23 FX2 PEDALBEND, 24 FX3 PEDALBEND, 25 FX4 PEDALBEND

**SOURCE:** 0 PDL1, 1 PDL2, 2 CTL1(3), 3 CTL2(4), 4 EXP, 5 INT PEDAL, 6 WAVE PEDAL, 7 CC#1, 8 CC#2, 9 CC#3, 10 CC#4, 11 CC#5, 12 CC#6, 13 CC#7, 14 CC#8, 15 CC#9, 16 CC#10, 17 CC#11, 18 CC#12, 19 CC#13, 20 CC#14, 21 CC#15, 22 CC#16, 23 CC#17, 24 CC#18, 25 CC#19, 26 CC#20, 27 CC#21, 28 CC#22, 29 CC#23, 30 CC#24, 31 CC#25, 32 CC#26, 33 CC#27, 34 CC#28, 35 CC#29, 36 CC#30, 37 CC#31, 38 CC#64, 39 CC#65, 40 CC#66, 41 CC#67, 42 CC#68, 43 CC#69, 44 CC#70, 45 CC#71, 46 CC#72, 47 CC#73, 48 CC#74, 49 CC#75, 50 CC#76, 51 CC#77, 52 CC#78, 53 CC#79, 54 CC#80, 55 CC#81, 56 CC#82, 57 CC#83, 58 CC#84, 59 CC#85, 60 CC#86, 61 CC#87, 62 CC#88, 63 CC#89, 64 CC#90, 65 CC#91, 66 CC#92, 67 CC#93, 68 CC#94, 69 CC#95

## System

For all memories. The pedal keeps a change at once.

| Address | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 10 00 00 00 | 2 | MEM EXTENT MIN | U001 to P128 | 0 = U001, 127 = U128, 128 = P001 | compared (F-0014, F-0021, F-0064) |
| 10 00 00 02 | 2 | MEM EXTENT MAX | U001 to P128 | 0 = U001, 127 = U128, 128 = P001, 255 = P128 | compared (F-0014, F-0021, F-0064, F-0069) |
| 10 00 00 04 | 1 | FOOTSW setting (on/off) | ▼&▲ SW: OFF, MEM/MAN | 0, 1 | compared (F-0077) |
| 10 00 00 05 | 1 | S/R MODE | 0 = STEREO I/O; 1 = SEND/RETURN | the number | compared (F-0077) |
| 10 00 00 06 | 1 | EXP HOLD | OFF, ON | 0, 1 | compared (F-0077) |
| 10 00 00 07 | 1 | LOCK | OFF, ON | 0, 1 | compared (F-0077) |
| 10 00 00 08 | 1 | COLOR | 11 names, see below | the number | compared (F-0077) |
| 10 00 00 09 | 2 | OUT LEVEL | 1 to 200 | as shown | compared (F-0036, F-0077) |
| 10 00 10 00 | 21 | INPUT SETTING SET1-10 |  | byte 0 = INPUT SET (0 = SET1); bytes 1-10 = GAIN SET1-10 (10 = 0 dB, -10..+10); bytes 11-20 = TYPE SET1-10 (0 = GUITAR, 1 = BASS) | compared (F-0077) |
| 10 00 20 00 | 1 | GLOBAL EQ SELECT |  | u8: 0 = OFF, 1-3 = SET1-SET3 | compared (F-0077) |
| 10 00 30 00, 10 00 40 00, 10 00 50 00 | 8 | GLOBAL EQ SET1/2/3 |  | 8 bytes: LOW GAIN (+20 dB), HIGH GAIN (+20), MID FREQ (FREQ_20_12k5), MID Q (EQ_Q), MID GAIN (+20), LOW CUT (FLAT_FREQ_20_12k5), HIGH CUT (FREQ_20_12k5_FLAT), LEVEL (+20) | compared (F-0077) |
| 10 00 60 00 | 1 | RX CH | 16 names, see below | the number | compared |
| 10 00 60 01 | 1 | TX CH | 16 names, see below | the number | compared |
| 10 00 60 02 | 1 | SYNC | 0 = AUTO; 1 = INTERNAL; 2 = MIDI (AUTO); 3 = USB (AUTO) | the number | inferred |
| 10 00 60 03 | 1 | MIDI CLOCK OUT | OFF, ON | 0, 1 | source |
| 10 00 60 04 | 1 | MIDI IN THRU | 0 = OFF; 1 = MIDI OUT; 2 = USB OUT; 3 = MIDI&USB | the number | compared (F-0067) |
| 10 00 60 05 | 1 | USB IN THRU | 0 = OFF; 1 = MIDI OUT; 2 = USB OUT; 3 = MIDI&USB | the number | compared (F-0067) |
| 10 00 60 06 | 1 | PDL1 CC |  | u8, value = CC# (assumed) | source |
| 10 00 60 07 | 1 | PDL2 CC |  | u8, 0 = OFF; the stored form of CC#1-31 and CC#64-95 is unknown | inferred |
| 10 00 60 08 | 1 | CTL1(3) CC |  | u8, 0 = OFF; the stored form of CC#1-31 and CC#64-95 is unknown | inferred |
| 10 00 60 09 | 1 | CTL2(4) CC |  | u8, 0 = OFF; the stored form of CC#1-31 and CC#64-95 is unknown | inferred |
| 10 00 60 0A | 1 | EXP CC |  | u8, 0 = OFF; the stored form of CC#1-31 and CC#64-95 is unknown | inferred |
| 10 00 70 00 and 7 more, 00 10 00 apart | 23 | SYSTEM-ASSIGN 1-8 | eight assignments | PREF (0 MEMORY, 1 SYSTEM), then the 22 bytes of an [assignment](#assignments) | compared (F-0024, F-0076) |

**COLOR:** 0 FULL, 1 RED, 2 BLUE, 3 GREEN, 4 YELLOW, 5 ORANGE, 6 PINK, 7 PURPLE, 8 LIGHT BLUE, 9 CYAN, 10 WHITE

**RX CH:** 0 CH1, 1 CH2, 2 CH3, 3 CH4, 4 CH5, 5 CH6, 6 CH7, 7 CH8, 8 CH9, 9 CH10, 10 CH11, 11 CH12, 12 CH13, 13 CH14, 14 CH15, 15 CH16

**TX CH:** 0 CH1, 1 CH2, 2 CH3, 3 CH4, 4 CH5, 5 CH6, 6 CH7, 7 CH8, 8 CH9, 9 CH10, 10 CH11, 11 CH12, 12 CH13, 13 CH14, 14 CH15, 15 CH16

## Effect types

Each FX has two header bytes, the switch and the type, and a block of 355 bytes for the settings. The block has room for the settings of every effect, so they stay when the type changes. It is read in two parts, 243 and 112 bytes.

| | Switch | Type | Settings |
| --- | --- | --- | --- |
| FX1 | `30 00 20 00` | `30 00 20 01` | `30 00 30 00` |
| FX2 | `30 00 40 00` | `30 00 40 01` | `30 00 50 00` |
| FX3 | `30 00 60 00` | `30 00 60 01` | `30 00 70 00` |
| FX4 | `30 01 00 00` | `30 01 00 01` | `30 01 10 00` |

Type codes: `00` [COMPRESSOR](#compressor), `01` [LIMITER](#limiter), `02` [ENHANCER](#enhancer), `03` [TOUCH WAH](#touch-wah), `04` [BASS TOUCH WAH](#bass-touch-wah), `05` [AUTO WAH](#auto-wah), `06` [WAH](#wah), `07` [DEFRETTER](#defretter), `08` [BASS DEFRETTER](#bass-defretter), `09` [ENV FILTER](#env-filter), `0A` [GUITAR SYNTH](#guitar-synth), `0B` [BASS SYNTH](#bass-synth), `0C` [SLOW GEAR](#slow-gear), `0D` [BASS SLOW GEAR](#bass-slow-gear), `0E` [AC. GTR SIM](#ac-gtr-sim), `0F` [AC BASS](#ac-bass), `10` [AC RESO](#ac-reso), `11` [SITAR SIM](#sitar-sim), `12` [FEEDBACKER](#feedbacker), `13` [OD/DS](#odds), `14` [PARA EQ](#para-eq), `15` [GEQ](#geq), `16` [CHORUS](#chorus), `17` [FLANGER](#flanger), `18` [BASS FLANGER](#bass-flanger), `19` [PHASER](#phaser), `1A` [BASS PHASER](#bass-phaser), `1B` [SCRIPT PH](#script-ph), `1C` [CLASSIC-VIBE](#classic-vibe), `1D` [ROTARY](#rotary), `1E` [VIBRATO](#vibrato), `1F` [TREMOLO](#tremolo), `20` [SLICER](#slicer), `21` [PAN](#pan), `22` [RING MOD](#ring-mod), `23` [HUMANIZER](#humanizer), `24` [PITCH SHIFT](#pitch-shift), `25` [HARMONIST](#harmonist), `26` [OCTAVE](#octave), `27` [BASS OCTAVE](#bass-octave), `28` [HEAVY OCT](#heavy-oct), `29` [S-BEND](#s-bend), `2A` [PEDAL BEND](#pedal-bend), `2B` [TUNE DOWN](#tune-down), `2C` [DELAY](#delay), `2D` [REVERB](#reverb)

## Effects

**Byte** counts from the start of the FX's settings: byte 147 of FX1 is `30 00 30 00` + 147 = `30 00 31 13`.

### AC BASS

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 93 | 1 | LOW | 0 to 100 | as shown | compared (F-0039) |
| 94 | 1 | HIGH | 0 to 100 | as shown | compared (F-0039) |
| 95 | 1 | LEVEL | 0 to 100 | as shown | compared (F-0039) |

### AC RESO

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 96 | 1 | TYPE | 0 = NATURAL; 1 = WIDE; 2 = BRIGHT | the number | source |
| 97 | 1 | RESO | 0 to 100 | as shown | source |
| 98 | 1 | TONE | -50 to 50 | shown + 50 | source |
| 99 | 1 | LEVEL | 0 to 100 | as shown | source |

### AC. GTR SIM

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 89 | 1 | HIGH | -50 to 50 | shown + 50 | source |
| 90 | 1 | BODY | 0 to 100 | as shown | source |
| 91 | 1 | LOW | -50 to 50 | shown + 50 | source |
| 92 | 1 | LEVEL | 0 to 100 | as shown | source |

### AUTO WAH

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 36 | 1 | FILTER | 0 = LPF; 1 = BPF; 2 = HPF | the number | source |
| 37 | 1 | FREQ | 0 to 100 | as shown | source |
| 38 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 39 | 1 | DEPTH | 0 to 100 | as shown | source |
| 40 | 1 | RESO | 0 to 100 | as shown | source |
| 41 | 1 | LEVEL | 0 to 100 | as shown | source |
| 42 | 1 | WAVEFORM | 0 = TRI; 1 = SINE | the number | source |
| 43 | 1 | DIRECT | 0 to 100 | as shown | source |

### BASS DEFRETTER

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 57 | 1 | SENS | 0 to 100 | as shown | source |
| 58 | 1 | ATTACK | 0 to 100 | as shown | source |
| 59 | 1 | TONE | -50 to 50 | shown + 50 | source |
| 60 | 1 | LEVEL | 0 to 100 | as shown | source |
| 61 | 1 | DIRECT | 0 to 100 | as shown | source |

### BASS FLANGER

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 164 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 165 | 1 | DEPTH | 0 to 100 | as shown | source |
| 166 | 1 | RESO | 0 to 100 | as shown | source |
| 167 | 1 | MANUAL | 0 to 100 | as shown | source |
| 168 | 1 | LOW CUT | [FLAT_FREQ_20_12k5](#flat_freq_20_12k5) | the number | source |
| 169 | 1 | STEP RATE | 0 to 100 | shown + 1; 0 = OFF; 102 to 119 = [note lengths](#bpm_notes) | source |
| 170 | 1 | LEVEL | 0 to 100 | as shown | source |
| 171 | 1 | DIRECT | 0 to 100 | as shown | source |

### BASS OCTAVE

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 281 | 1 | -1 OCT | 0 to 100 | as shown | source |
| 282 | 1 | -2 OCT | 0 to 100 | as shown | source |
| 283 | 1 | DIRECT | 0 to 100 | as shown | source |

### BASS PHASER

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 180 | 1 | STAGE | 0 = 4 STAGE; 1 = 8 STAGE; 2 = 12 STAGE | the number | source |
| 181 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 182 | 1 | DEPTH | 0 to 100 | as shown | source |
| 183 | 1 | RESO | 0 to 100 | as shown | source |
| 184 | 1 | MANUAL | 0 to 100 | as shown | source |
| 185 | 1 | STEP RATE | 0 to 100 | shown + 1; 0 = OFF; 102 to 119 = [note lengths](#bpm_notes) | source |
| 186 | 1 | LEVEL | 0 to 100 | as shown | source |
| 187 | 1 | DIRECT | 0 to 100 | as shown | source |

### BASS SLOW GEAR

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 86 | 1 | SENS | 0 to 100 | as shown | compared (F-0039) |
| 87 | 1 | RISE TIME | 0 to 100 | as shown | compared (F-0039) |
| 88 | 1 | LEVEL | 0 to 100 | as shown | compared (F-0039) |

### BASS SYNTH

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 75 | 1 | TYPE | 0 = SAW; 1 = SQUARE | the number | compared (F-0039) |
| 76 | 1 | FREQ | 0 to 100 | as shown | compared (F-0039) |
| 77 | 1 | RESO | 0 to 100 | as shown | compared (F-0039) |
| 78 | 1 | FILTER SENS | 0 to 100 | as shown | compared (F-0039) |
| 79 | 1 | FILTER DECAY | 0 to 100 | as shown | compared (F-0039) |
| 80 | 1 | FILTER DEPTH | 0 to 100 | as shown | compared (F-0039) |
| 81 | 1 | LEVEL | 0 to 100 | as shown | compared (F-0039) |
| 82 | 1 | DIRECT | 0 to 100 | as shown | compared (F-0039) |

### BASS TOUCH WAH

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 28 | 1 | FILTER | 0 = LPF; 1 = BPF | the number | source |
| 29 | 1 | POLARITY | 0 = DOWN; 1 = UP | the number | source |
| 30 | 1 | SENS | 0 to 100 | as shown | source |
| 31 | 1 | FREQ | 0 to 100 | as shown | source |
| 32 | 1 | RESO | 0 to 100 | as shown | source |
| 33 | 1 | DECAY | 0 to 100 | as shown | source |
| 34 | 1 | LEVEL | 0 to 100 | as shown | source |
| 35 | 1 | DIRECT | 0 to 100 | as shown | source |

### CHORUS

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 146 | 1 | TYPE | 0 = MONO; 1 = DIR/EFX; 2 = STEREO | the number | source |
| 147 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | compared (F-0020) |
| 148 | 1 | DEPTH | 0 to 100 | as shown | source |
| 149 | 1 | LEVEL | 0 to 100 | as shown | source |
| 150 | 1 | PRE-DELAY | 0 to 40 ms | shown × 2 | source |
| 151 | 1 | WAVEFORM | 0 = TRI; 1 = SINE | the number | source |
| 152 | 1 | LOW CUT | [FLAT_FREQ_20_12k5](#flat_freq_20_12k5) | the number | source |
| 153 | 1 | HIGH CUT | [FREQ_20_12k5_FLAT](#freq_20_12k5_flat) | the number | source |
| 154 | 1 | ?154 | 0 to 1 | as shown | unknown |
| 155 | 1 | DIRECT | 0 to 100 | as shown | source |

### CLASSIC-VIBE

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 192 | 1 | MODE | 0 = CHORUS; 1 = VIBRATO | the number | source |
| 193 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 194 | 1 | DEPTH | 0 to 100 | as shown | source |
| 195 | 1 | LEVEL | 0 to 100 | as shown | source |

### COMPRESSOR

| Byte | Bytes | Setting | On the screen | Stored | Only with | Known |
| --- | ---: | --- | --- | --- | --- | --- |
| 0 | 1 | TYPE | 0 = BOSS COMP; 1 = D-COMP; 2 = ORANGE; 3 = X-COMP; 4 = STEREO; 5 = X-BASS | the number |  | source |
| 1 | 1 | SUSTAIN | 0 to 100 | as shown | BOSS COMP, D-COMP, ORANGE, X-COMP, STEREO | source |
| 2 | 1 | THRESHOLD | 0 to 100 | as shown | X-BASS | source |
| 3 | 1 | ATTACK | 0 to 100 | as shown |  | source |
| 4 | 1 | LEVEL | 0 to 100 | as shown |  | source |
| 5 | 1 | TONE | -50 to 50 | shown + 50 |  | source |
| 6 | 1 | RATIO | [RATIO](#ratio) | the number |  | compared (F-0068) |
| 7 | 1 | DIRECT | 0 to 100 | as shown |  | source |

### DEFRETTER

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 50 | 1 | SENS | 0 to 100 | as shown | source |
| 51 | 1 | ATTACK | 0 to 100 | as shown | source |
| 52 | 1 | DEPTH | 0 to 100 | as shown | source |
| 53 | 1 | RESO | 0 to 100 | as shown | source |
| 54 | 1 | TONE | -50 to 50 | shown + 50 | source |
| 55 | 1 | LEVEL | 0 to 100 | as shown | source |
| 56 | 1 | DIRECT | 0 to 100 | as shown | source |

### DELAY

| Byte | Bytes | Setting | On the screen | Stored | Only with | Known |
| --- | ---: | --- | --- | --- | --- | --- |
| 297 | 1 | TYPE | 13 names, see below | the number |  | source |
| 298 | 4 | TIME | 1 to 2000 ms | as shown; 2001 to 2018 = [note lengths](#bpm_notes), short to long | STANDARD, PAN, REVERSE, SPACE ECHO, BIN ECHO, GIGA DELAY, VINT.DIGITAL, SLOW ATTACK, SHIMMER, WARP | compared (F-0039) |
| 302 | 1 | FEEDBACK | 0 to 100 | as shown | STANDARD, PAN, REVERSE, ANALOG, SPACE ECHO, BIN ECHO, GIGA DELAY, VINT.DIGITAL, SLOW ATTACK, SHIMMER | compared (F-0039) |
| 303 | 1 | LEVEL | 1 to 120 | as shown | STANDARD, PAN, REVERSE, ANALOG, SPACE ECHO, BIN ECHO, GIGA DELAY, VINT.DIGITAL, SLOW ATTACK, SHIMMER | compared (F-0039) |
| 304 | 1 | DIRECT | 0 to 100 | as shown | STANDARD, PAN, REVERSE, ANALOG, SPACE ECHO, BIN ECHO, GIGA DELAY, VINT.DIGITAL, SLOW ATTACK, SHIMMER | compared (F-0039) |
| 305 | 1 | HIGH CUT | [FREQ_20_12k5_FLAT](#freq_20_12k5_flat) | the number | STANDARD, PAN, REVERSE, ANALOG, SPACE ECHO, BIN ECHO, VINT.DIGITAL, SLOW ATTACK, SHIMMER | compared (F-0039) |
| 306 | 1 | MOD RATE | 0 to 100 | as shown | STANDARD, ANALOG | source |
| 307 | 1 | MOD DEPTH | 0 to 100 | as shown | STANDARD, ANALOG | source |
| 308 | 1 | TAP TIME | 0 to 100 % | as shown | PAN | source |
| 309 | 1 | REVERSE TRIGGER | OFF, ON | 0, 1 | REVERSE | source |
| 310 | 4 | ANALOG TIME | 12 to 1200 ms | as shown; 1201 to 1218 = [note lengths](#bpm_notes), short to long | ANALOG | source |
| 314 | 1 | HEAD | 0 = 1; 1 = 1+2; 2 = 1+3; 3 = 2+3; 4 = 1+2+3 | the number | SPACE ECHO | source |
| 315 | 1 | WOW&FLUT | 0 to 100 | as shown | SPACE ECHO, BIN ECHO | compared (F-0039) |
| 316 | 1 | PITCH | -24 to 24 | shown + 24 | SHIMMER | source |
| 317 | 1 | BALANCE | 0 to 100 | as shown | SHIMMER | source |
| 318 | 1 | PITCH FB | 0 to 100 | as shown | SHIMMER | source |
| 319 | 1 | TWIST MODE | 0 = RISE>FALL; 1 = RISE>FADE | the number | TWIST | compared (F-0039) |
| 320 | 1 | TRIGGER | OFF, ON | 0, 1 | WARP, TWIST, GLITCH | compared (F-0039) |
| 321 | 1 | TWIST RISE TIME | 0 to 100 | as shown | TWIST | compared (F-0039) |
| 322 | 1 | FALL TIME | 0 to 100 | as shown | only for: TWIST; only when: param = TWIST MODE, values = ['RISE>FALL'] | source |
| 323 | 1 | FADE TIME | 0 to 100 | as shown | only for: TWIST; only when: param = TWIST MODE, values = ['RISE>FADE'] | compared (F-0039) |
| 324 | 1 | TWIST LEVEL | 0 to 100 | as shown | WARP, TWIST | compared (F-0040) |
| 325 | 1 | GLITCH TIME | 0 to 100 | as shown | GLITCH | compared (F-0039) |
| 326 | 1 | GLITCH | 0 to 100 | as shown | GLITCH | compared (F-0039) |
| 327 | 1 | GLITCH BALANCE | 0 to 100 | as shown | GLITCH | compared (F-0039) |
| 328 | 1 | BIN HEAD | 12 names, see below | the number | BIN ECHO | compared (F-0039) |
| 329 | 1 | SELECTOR | 0 = ECHO; 1 = REPEAT; 2 = SWELL | the number | BIN ECHO | compared (F-0039) |
| 330 | 1 | TONE | 0 to 100 | as shown | GIGA DELAY | compared (F-0039) |
| 331 | 1 | TARGET | 0 = EFFECT; 1 = ALL | the number | SLOW ATTACK | compared (F-0039) |
| 332 | 1 | SENS | 0 to 100 | as shown | SLOW ATTACK | compared (F-0039) |
| 333 | 1 | RISE TIME | 0 to 100 | as shown | SLOW ATTACK | compared (F-0039) |
| 334 | 1 | CURVE | -50 to 50 | shown + 50 | SLOW ATTACK | compared (F-0039) |
| 335 | 1 | FILTER | 0 = OFF; 1 = ON | the number | VINT.DIGITAL | compared (F-0039) |
| 336 | 1 | RANGE | 0 = 8 kHz; 1 = 17 kHz | the number | VINT.DIGITAL | compared (F-0039) |
| 337 | 1 | DELAY PHASE | 0 = NORMAL; 1 = INVERT | the number | VINT.DIGITAL | compared (F-0039) |
| 338 | 1 | FB PHASE | 0 = NORMAL; 1 = INVERT | the number | VINT.DIGITAL | compared (F-0039) |

**TYPE:** 0 STANDARD, 1 PAN, 2 REVERSE, 3 ANALOG, 4 SPACE ECHO, 5 BIN ECHO, 6 GIGA DELAY, 7 VINT.DIGITAL, 8 SLOW ATTACK, 9 SHIMMER, 10 WARP, 11 TWIST, 12 GLITCH

**BIN HEAD:** 0 1, 1 2, 2 3, 3 4, 4 1+2, 5 2+3, 6 3+4, 7 1+3, 8 2+4, 9 1+2+3, 10 2+3+4, 11 1+2+3+4

### ENHANCER

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 14 | 1 | SENS | 0 to 100 | as shown | compared (F-0039) |
| 15 | 1 | LOW | 0 to 100 | as shown | compared (F-0039) |
| 16 | 1 | HIGH | 0 to 100 | as shown | compared (F-0039) |
| 17 | 1 | LOW FREQ | [ENH_LOW_FREQ](#enh_low_freq) | the number | compared (F-0039) |
| 18 | 1 | HIGH FREQ | [ENH_HIGH_FREQ](#enh_high_freq) | the number | compared (F-0039) |
| 19 | 1 | LEVEL | 0 to 100 | as shown | compared (F-0039) |

### ENV FILTER

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 62 | 1 | SENS | 0 to 100 | as shown | compared (F-0039) |
| 63 | 1 | TONE | 0 to 100 | as shown | compared (F-0039) |
| 64 | 1 | PEAK | 0 to 100 | as shown | compared (F-0039) |
| 65 | 1 | LEVEL | 0 to 100 | as shown | compared (F-0039) |
| 66 | 1 | DIRECT | 0 to 100 | as shown | compared (F-0039) |

### FEEDBACKER

| Byte | Bytes | Setting | On the screen | Stored | Only with | Known |
| --- | ---: | --- | --- | --- | --- | --- |
| 107 | 1 | MODE | 0 = NORMAL; 1 = OSC | the number |  | compared (F-0039) |
| 108 | 1 | TRIGGER | OFF, ON | 0, 1 |  | compared (F-0039) |
| 109 | 1 | DEPTH | 0 to 100 | as shown | MODE NORMAL | compared (F-0039) |
| 110 | 1 | RISE TIME | 0 to 100 | as shown | MODE OSC | compared (F-0039) |
| 111 | 1 | OCT RISE TM | 0 to 100 | as shown | MODE OSC | compared (F-0039) |
| 112 | 1 | FEEDBACK | 0 to 100 | as shown | MODE OSC | compared (F-0039) |
| 113 | 1 | OCT F-BACK | 0 to 100 | as shown | MODE OSC | compared (F-0039) |
| 114 | 1 | VIB RATE | 0 to 100 | as shown | MODE OSC | compared (F-0039) |
| 115 | 1 | VIB DEPTH | 0 to 100 | as shown | MODE OSC | compared (F-0039) |

### FLANGER

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 156 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 157 | 1 | DEPTH | 0 to 100 | as shown | source |
| 158 | 1 | RESO | 0 to 100 | as shown | source |
| 159 | 1 | MANUAL | 0 to 100 | as shown | source |
| 160 | 1 | LOW CUT | [FLAT_FREQ_20_12k5](#flat_freq_20_12k5) | the number | source |
| 161 | 1 | STEP RATE | 0 to 100 | shown + 1; 0 = OFF; 102 to 119 = [note lengths](#bpm_notes) | source |
| 162 | 1 | LEVEL | 0 to 100 | as shown | source |
| 163 | 1 | DIRECT | 0 to 100 | as shown | source |

### GEQ

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 135 | 1 | 31.5 Hz | -20 to 20 dB | shown + 20 | source |
| 136 | 1 | 63 Hz | -20 to 20 dB | shown + 20 | source |
| 137 | 1 | 125 Hz | -20 to 20 dB | shown + 20 | source |
| 138 | 1 | 250 Hz | -20 to 20 dB | shown + 20 | source |
| 139 | 1 | 500 Hz | -20 to 20 dB | shown + 20 | source |
| 140 | 1 | 1 kHz | -20 to 20 dB | shown + 20 | source |
| 141 | 1 | 2 kHz | -20 to 20 dB | shown + 20 | source |
| 142 | 1 | 4 kHz | -20 to 20 dB | shown + 20 | source |
| 143 | 1 | 8 kHz | -20 to 20 dB | shown + 20 | source |
| 144 | 1 | 16 kHz | -20 to 20 dB | shown + 20 | source |
| 145 | 1 | LEVEL | -20 to 20 dB | shown + 20 | source |

### GUITAR SYNTH

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 67 | 1 | TYPE | 0 = SAW; 1 = SQUARE | the number | compared (F-0039) |
| 68 | 1 | FREQ | 0 to 100 | as shown | compared (F-0039) |
| 69 | 1 | RESO | 0 to 100 | as shown | compared (F-0039) |
| 70 | 1 | FILTER SENS | 0 to 100 | as shown | compared (F-0039) |
| 71 | 1 | FILTER DECAY | 0 to 100 | as shown | compared (F-0039) |
| 72 | 1 | FILTER DEPTH | 0 to 100 | as shown | compared (F-0039) |
| 73 | 1 | LEVEL | 0 to 100 | as shown | compared (F-0039) |
| 74 | 1 | DIRECT | 0 to 100 | as shown | compared (F-0039) |

### HARMONIST

| Byte | Bytes | Setting | On the screen | Stored | Only with | Known |
| --- | ---: | --- | --- | --- | --- | --- |
| 263 | 1 | VOICE | 0 = 1 VOICE; 1 = 2 MONO; 2 = 2 STEREO | the number |  | source |
| 264 | 1 | 1: HARMONY | [HARMONY](#harmony) | the number |  | source |
| 265 | 1 | 1: LEVEL | 0 to 100 | as shown |  | source |
| 266 | 4 | 1: PRE-DELAY | 0 to 300 ms | as shown; 301 to 318 = [note lengths](#bpm_notes), short to long |  | source |
| 270 | 1 | 1: FEEDBACK | 0 to 100 | as shown |  | source |
| 271 | 1 | 2: HARMONY | [HARMONY](#harmony) | the number | VOICE 2 MONO or 2 STEREO | source |
| 272 | 1 | 2: LEVEL | 0 to 100 | as shown | VOICE 2 MONO or 2 STEREO | source |
| 273 | 4 | 2: PRE-DELAY | 0 to 300 ms | as shown; 301 to 318 = [note lengths](#bpm_notes), short to long | VOICE 2 MONO or 2 STEREO | source |
| 277 | 1 | DIRECT | 0 to 100 | as shown |  | source |

### HEAVY OCT

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 284 | 1 | -1 OCT | 0 to 100 | as shown | compared (F-0039) |
| 285 | 1 | -2 OCT | 0 to 100 | as shown | compared (F-0039) |
| 286 | 1 | DIRECT | 0 to 100 | as shown | compared (F-0039) |

### HUMANIZER

| Byte | Bytes | Setting | On the screen | Stored | Only with | Known |
| --- | ---: | --- | --- | --- | --- | --- |
| 236 | 1 | MODE | 0 = PICKING; 1 = AUTO | the number |  | source |
| 237 | 1 | VOWEL1 | 0 = a; 1 = e; 2 = i; 3 = o; 4 = u | the number |  | source |
| 238 | 1 | VOWEL2 | 0 = a; 1 = e; 2 = i; 3 = o; 4 = u | the number |  | source |
| 239 | 1 | SENS | 0 to 100 | as shown | MODE PICKING | source |
| 240 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) |  | source |
| 241 | 1 | DEPTH | 0 to 100 | as shown |  | source |
| 242 | 1 | MANUAL | 0 to 100 | as shown | MODE AUTO | inferred |
| 243 | 1 | LEVEL | 0 to 100 | as shown |  | source |

### LIMITER

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 8 | 1 | TYPE | 0 = BOSS; 1 = RACK 160D; 2 = VTG RACK U | the number | compared (F-0039) |
| 9 | 1 | THRESHOLD | 0 to 100 | as shown | compared (F-0039) |
| 10 | 1 | RATIO | [RATIO](#ratio) | the number | compared (F-0039) |
| 11 | 1 | LEVEL | 0 to 100 | as shown | compared (F-0039) |
| 12 | 1 | ATTACK | 0 to 100 | as shown | compared (F-0039) |
| 13 | 1 | RELEASE | 0 to 100 | as shown | compared (F-0039) |

### OCTAVE

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 278 | 1 | -1 OCT | 0 to 100 | as shown | source |
| 279 | 1 | -2 OCT | 0 to 100 | as shown | source |
| 280 | 1 | DIRECT | 0 to 100 | as shown | source |

### OD/DS

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 116 | 1 | TYPE | 35 names, see below | the number | source |
| 117 | 1 | DRIVE | 1 to 120 | as shown | source |
| 118 | 1 | TONE | -50 to 50 | shown + 50 | source |
| 119 | 1 | LEVEL | 0 to 100 | as shown | source |
| 120 | 1 | BOTTOM | -50 to 50 | shown + 50 | source |
| 121 | 1 | DIRECT | 0 to 100 | as shown | source |
| 122 | 1 | SOLO SW | 0 = OFF; 1 = ON | the number | source |
| 123 | 1 | SOLO LEVEL | 0 to 100 | as shown | source |

**TYPE:** 0 MID BOOST, 1 CLEAN BST, 2 TREBLE BST, 3 NATURAL OD, 4 WARM OD, 5 BLUES OD, 6 OVERDRIVE, 7 CRUNCH, 8 T-SCREAM, 9 TURBO OD, 10 CENTA OD, 11 X-OD, 12 DIST, 13 A-DIST, 14 FAT DS, 15 LEAD DS, 16 RAT, 17 GUV DS, 18 DIST+, 19 X-DIST, 20 METAL DS, 21 METAL ZONE, 22 HVY METAL, 23 METAL CORE, 24 OCT FUZZ, 25 60S FUZZ, 26 MUFF FUZZ, 27 BASS OD, 28 X-BASS OD, 29 BASS DS, 30 BASS DI, 31 SA DI DRIVE, 32 HI BAND DRV, 33 BASS MT, 34 BASS FUZZ

### PAN

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 225 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | compared (F-0020) |
| 226 | 1 | DEPTH | 0 to 100 | as shown | source |
| 227 | 1 | WAVEFORM | 0 to 100 | as shown | source |
| 228 | 1 | LEVEL | 0 to 100 | as shown | source |
| 229 | 1 | DIRECT | 0 to 100 | as shown | source |

### PARA EQ

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 124 | 1 | LOW GAIN | -20 to 20 dB | shown + 20 | source |
| 125 | 1 | HIGH GAIN | -20 to 20 dB | shown + 20 | source |
| 126 | 1 | LEVEL | -20 to 20 dB | shown + 20 | source |
| 127 | 1 | L MID FREQ | [FREQ_20_12k5](#freq_20_12k5) | the number | source |
| 128 | 1 | L MID Q | [EQ_Q](#eq_q) | the number | source |
| 129 | 1 | L MID GAIN | -20 to 20 dB | shown + 20 | source |
| 130 | 1 | H MID FREQ | [FREQ_20_12k5](#freq_20_12k5) | the number | source |
| 131 | 1 | H MID Q | [EQ_Q](#eq_q) | the number | source |
| 132 | 1 | H MID GAIN | -20 to 20 dB | shown + 20 | source |
| 133 | 1 | LOW CUT | [FLAT_FREQ_20_12k5](#flat_freq_20_12k5) | the number | source |
| 134 | 1 | HIGH CUT | [FREQ_20_12k5_FLAT](#freq_20_12k5_flat) | the number | source |

### PEDAL BEND

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 291 | 1 | PITCH MIN | -24 to 24 | shown + 24 | compared (F-0039) |
| 292 | 1 | PITCH MAX | -24 to 24 | shown + 24 | compared (F-0039) |
| 293 | 1 | PDL POS | 0 to 100 | as shown | compared (F-0039) |
| 294 | 1 | LEVEL | 0 to 100 | as shown | compared (F-0039) |
| 295 | 1 | DIRECT | 0 to 100 | as shown | compared (F-0039) |

### PHASER

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 172 | 1 | STAGE | 0 = 4 STAGE; 1 = 8 STAGE; 2 = 12 STAGE | the number | source |
| 173 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 174 | 1 | DEPTH | 0 to 100 | as shown | source |
| 175 | 1 | RESO | 0 to 100 | as shown | source |
| 176 | 1 | MANUAL | 0 to 100 | as shown | source |
| 177 | 1 | STEP RATE | 0 to 100 | shown + 1; 0 = OFF; 102 to 119 = [note lengths](#bpm_notes) | source |
| 178 | 1 | LEVEL | 0 to 100 | as shown | source |
| 179 | 1 | DIRECT | 0 to 100 | as shown | source |

### PITCH SHIFT

| Byte | Bytes | Setting | On the screen | Stored | Only with | Known |
| --- | ---: | --- | --- | --- | --- | --- |
| 244 | 1 | VOICE | 0 = 1 VOICE; 1 = 2 MONO; 2 = 2 STEREO | the number |  | source |
| 245 | 1 | 1: PITCH | -24 to 24 | shown + 24 |  | source |
| 246 | 1 | 1: FINE | -50 to 50 | shown + 50 |  | source |
| 247 | 1 | 1: MODE | 0 = FAST; 1 = MEDIUM; 2 = SLOW; 3 = MONO | the number |  | source |
| 248 | 4 | 1: PRE-DELAY | 0 to 300 ms | as shown; 301 to 318 = [note lengths](#bpm_notes), short to long |  | source |
| 252 | 1 | 1: FEEDBACK | 0 to 100 | as shown |  | source |
| 253 | 1 | 1: LEVEL | 0 to 100 | as shown |  | source |
| 254 | 1 | 2: PITCH | -24 to 24 | shown + 24 | VOICE 2 MONO or 2 STEREO | source |
| 255 | 1 | 2: FINE | -50 to 50 | shown + 50 | VOICE 2 MONO or 2 STEREO | source |
| 256 | 1 | 2: MODE | 0 = FAST; 1 = MEDIUM; 2 = SLOW; 3 = MONO | the number | VOICE 2 MONO or 2 STEREO | source |
| 257 | 4 | 2: PRE-DELAY | 0 to 300 ms | as shown; 301 to 318 = [note lengths](#bpm_notes), short to long | VOICE 2 MONO or 2 STEREO | source |
| 261 | 1 | 2: LEVEL | 0 to 100 | as shown | VOICE 2 MONO or 2 STEREO | source |
| 262 | 1 | DIRECT | 0 to 100 | as shown |  | source |

### REVERB

| Byte | Bytes | Setting | On the screen | Stored | Only with | Known |
| --- | ---: | --- | --- | --- | --- | --- |
| 339 | 1 | TYPE | 8 names, see below | the number |  | source |
| 340 | 1 | TIME | 0.1 to 10 s | shown × 10 |  | source |
| 341 | 1 | TONE | -50 to 50 | shown + 50 |  | source |
| 342 | 1 | DENSITY | 1 to 10 | shown - 1 |  | source |
| 343 | 1 | LEVEL | 0 to 100 | as shown |  | source (F-0011) |
| 344 | 2 | PRE-DELAY | 0 to 200 ms | as shown |  | source |
| 346 | 1 | LOW CUT | [FLAT_FREQ_20_12k5](#flat_freq_20_12k5) | the number |  | source |
| 347 | 1 | HIGH CUT | [FREQ_20_12k5_FLAT](#freq_20_12k5_flat) | the number |  | source |
| 348 | 1 | LOW DAMP | -50 to 50 | shown + 50 |  | source |
| 349 | 1 | HIGH DAMP | -50 to 50 | shown + 50 |  | source |
| 350 | 1 | DIRECT | 0 to 100 | as shown |  | source |
| 351 | 1 | PITCH 1 | -24 to 24 | shown + 24 | SHIMMER | source |
| 352 | 1 | PITCH LVL 1 | 0 to 100 | as shown | SHIMMER | source |
| 353 | 1 | PITCH 2 | -24 to 24 | shown + 24 | SHIMMER | source |
| 354 | 1 | PITCH LVL 2 | 0 to 100 | as shown | SHIMMER | source |

**TYPE:** 0 HALL S, 1 HALL M, 2 PLATE, 3 ROOM S, 4 ROOM L, 5 AMBIENCE, 6 SPRING, 7 SHIMMER

### RING MOD

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 230 | 1 | INTELLIGENT | OFF, ON | 0, 1 | source |
| 231 | 1 | FREQ | 0 to 100 | as shown | source |
| 232 | 1 | MOD RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 233 | 1 | MOD DEPTH | 0 to 100 | as shown | source |
| 234 | 1 | LEVEL | 0 to 100 | as shown | source |
| 235 | 1 | DIRECT | 0 to 100 | as shown | source |

### ROTARY

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 196 | 1 | SPEED SELECT | 0 = SLOW; 1 = FAST | the number | source |
| 197 | 1 | SLOW RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 198 | 1 | FAST RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 199 | 1 | LEVEL | 0 to 100 | as shown | source |
| 200 | 1 | RISE TIME | 0 to 100 | as shown | source |
| 201 | 1 | FALL TIME | 0 to 100 | as shown | source |
| 202 | 1 | MIC DISTANCE | 0 to 100 | as shown | source |
| 203 | 1 | BALANCE | 0 to 100 | as shown | source |
| 204 | 1 | DRIVE | 0 to 100 | as shown | source |
| 205 | 1 | DIRECT | 0 to 100 | as shown | source |

### S-BEND

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 287 | 1 | TRIGGER | OFF, ON | 0, 1 | source |
| 288 | 1 | PITCH | 0 = -3oct; 1 = -2oct; 2 = -1oct; 3 = +1oct; 4 = +2oct; 5 = +3oct; 6 = +4oct | the number | source |
| 289 | 1 | RISE TIME | 0 to 100 | as shown | source |
| 290 | 1 | FALL TIME | 0 to 100 | as shown | source |

### SCRIPT PH

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 188 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 189 | 1 | DEPTH | 0 to 100 | as shown | source |
| 190 | 1 | LEVEL | 0 to 100 | as shown | source |
| 191 | 1 | DIRECT | 0 to 100 | as shown | source |

### SITAR SIM

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 100 | 1 | SENS | 0 to 100 | as shown | source |
| 101 | 1 | DEPTH | 0 to 100 | as shown | source |
| 102 | 1 | TONE | -50 to 50 | shown + 50 | source |
| 103 | 1 | LEVEL | 0 to 100 | as shown | source |
| 104 | 1 | RESO | 0 to 100 | as shown | source |
| 105 | 1 | BUZZ | 0 to 100 | as shown | source |
| 106 | 1 | DIRECT | 0 to 100 | as shown | source |

### SLICER

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 218 | 1 | PATTERN | 20 names, see below | the number | source |
| 219 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | source |
| 220 | 1 | TRIGGER | OFF, ON | 0, 1 | source |
| 221 | 1 | LEVEL | 0 to 100 | as shown | source |
| 222 | 1 | ATTACK | 0 to 100 | as shown | source |
| 223 | 1 | DUTY | 1 to 99 | shown - 1 | source |
| 224 | 1 | DIRECT | 0 to 100 | as shown | source |

**PATTERN:** 0 P01, 1 P02, 2 P03, 3 P04, 4 P05, 5 P06, 6 P07, 7 P08, 8 P09, 9 P10, 10 P11, 11 P12, 12 P13, 13 P14, 14 P15, 15 P16, 16 P17, 17 P18, 18 P19, 19 P20

### SLOW GEAR

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 83 | 1 | SENS | 0 to 100 | as shown | source |
| 84 | 1 | RISE TIME | 0 to 100 | as shown | source |
| 85 | 1 | LEVEL | 0 to 100 | as shown | source |

### TOUCH WAH

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 20 | 1 | FILTER | 0 = LPF; 1 = BPF; 2 = HPF | the number | source |
| 21 | 1 | POLARITY | 0 = DOWN; 1 = UP | the number | source |
| 22 | 1 | SENS | 0 to 100 | as shown | source |
| 23 | 1 | FREQ | 0 to 100 | as shown | source |
| 24 | 1 | RESO | 0 to 100 | as shown | source |
| 25 | 1 | DECAY | 0 to 100 | as shown | source |
| 26 | 1 | LEVEL | 0 to 100 | as shown | source |
| 27 | 1 | DIRECT | 0 to 100 | as shown | source |

### TREMOLO

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 211 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | compared (F-0020) |
| 212 | 1 | DEPTH | 0 to 100 | as shown | source |
| 213 | 1 | WAVEFORM | 0 to 100 | as shown | source |
| 214 | 1 | LEVEL | 0 to 100 | as shown | source |
| 215 | 1 | TRIGGER | OFF, ON | 0, 1 | source |
| 216 | 1 | RISE TIME | 0 to 100 | as shown | source |
| 217 | 1 | DIRECT | 0 to 100 | as shown | source |

### TUNE DOWN

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 296 | 1 | PITCH | -12 to 0 | shown + 12 | compared (F-0039) |

### VIBRATO

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 206 | 1 | RATE | 0 to 100 | as shown; 101 to 118 = [note lengths](#bpm_notes) | compared (F-0020, F-0039) |
| 207 | 1 | DEPTH | 0 to 100 | as shown | compared (F-0039) |
| 208 | 1 | RISE TIME | 0 to 100 | as shown | compared (F-0039) |
| 209 | 1 | TRIGGER | OFF, ON | 0, 1 | compared (F-0039) |
| 210 | 1 | LEVEL | 0 to 100 | as shown | compared (F-0039) |

### WAH

| Byte | Bytes | Setting | On the screen | Stored | Known |
| --- | ---: | --- | --- | --- | --- |
| 44 | 1 | WAH TYPE | 0 = CRY WAH; 1 = VO WAH; 2 = FAT WAH; 3 = LIGHT WAH; 4 = 7STRING WAH; 5 = RESO WAH; 6 = BASS WAH | the number | compared (F-0039) |
| 45 | 1 | LEVEL | 0 to 100 | as shown | compared (F-0039) |
| 46 | 1 | DIRECT | 0 to 100 | as shown | compared (F-0039) |
| 47 | 1 | POSITION | 0 to 100 | as shown | compared (F-0039) |
| 48 | 1 | MIN | 0 to 100 | as shown | compared (F-0039) |
| 49 | 1 | MAX | 0 to 100 | as shown | compared (F-0039) |

## Value lists

### BPM_NOTES

0 2/1, 1 1/1D, 2 1/1, 3 1/2D, 4 1/1T, 5 1/2, 6 1/4D, 7 1/2T, 8 1/4, 9 1/8D, 10 1/4T, 11 1/8, 12 1/16D, 13 1/8T, 14 1/16, 15 1/32D, 16 1/16T, 17 1/32

### ENH_HIGH_FREQ

0 800Hz, 1 1.00kHz, 2 1.25kHz, 3 1.60kHz, 4 2.00kHz, 5 2.50kHz, 6 3.15kHz, 7 4.00kHz, 8 5.00kHz, 9 6.30kHz, 10 8.00kHz

### ENH_LOW_FREQ

0 31.5Hz, 1 40.0Hz, 2 50.0Hz, 3 63.0Hz, 4 80.0Hz, 5 100Hz, 6 125Hz

### EQ_Q

0 0.5, 1 1, 2 2, 3 4, 4 8, 5 16

### FLAT_FREQ_20_12k5

0 FLAT, 1 20.0Hz, 2 25.0Hz, 3 31.5Hz, 4 40.0Hz, 5 50.0Hz, 6 63.0Hz, 7 80.0Hz, 8 100Hz, 9 125Hz, 10 160Hz, 11 200Hz, 12 250Hz, 13 315Hz, 14 400Hz, 15 500Hz, 16 630Hz, 17 800Hz, 18 1.00kHz, 19 1.25kHz, 20 1.60kHz, 21 2.00kHz, 22 2.50kHz, 23 3.15kHz, 24 4.00kHz, 25 5.00kHz, 26 6.30kHz, 27 8.00kHz, 28 10.0kHz, 29 12.5kHz

### FREQ_20_12k5

0 20.0Hz, 1 25.0Hz, 2 31.5Hz, 3 40.0Hz, 4 50.0Hz, 5 63.0Hz, 6 80.0Hz, 7 100Hz, 8 125Hz, 9 160Hz, 10 200Hz, 11 250Hz, 12 315Hz, 13 400Hz, 14 500Hz, 15 630Hz, 16 800Hz, 17 1.00kHz, 18 1.25kHz, 19 1.60kHz, 20 2.00kHz, 21 2.50kHz, 22 3.15kHz, 23 4.00kHz, 24 5.00kHz, 25 6.30kHz, 26 8.00kHz, 27 10.0kHz, 28 12.5kHz

### FREQ_20_12k5_FLAT

0 20.0Hz, 1 25.0Hz, 2 31.5Hz, 3 40.0Hz, 4 50.0Hz, 5 63.0Hz, 6 80.0Hz, 7 100Hz, 8 125Hz, 9 160Hz, 10 200Hz, 11 250Hz, 12 315Hz, 13 400Hz, 14 500Hz, 15 630Hz, 16 800Hz, 17 1.00kHz, 18 1.25kHz, 19 1.60kHz, 20 2.00kHz, 21 2.50kHz, 22 3.15kHz, 23 4.00kHz, 24 5.00kHz, 25 6.30kHz, 26 8.00kHz, 27 10.0kHz, 28 12.5kHz, 29 FLAT

### HARMONY

0 -2oct, 1 -14th, 2 -13th, 3 -12th, 4 -11th, 5 -10th, 6 -9th, 7 -oct, 8 -7th, 9 -6th, 10 -5th, 11 -4th, 12 -3rd, 13 -2nd, 14 UNISON, 15 +2nd, 16 +3rd, 17 +4th, 18 +5th, 19 +6th, 20 +7th, 21 +oct, 22 +9th, 23 +10th, 24 +11th, 25 +12th, 26 +13th, 27 +14th, 28 +2oct

### RATIO

0 1:1, 1 1.2:1, 2 1.4:1, 3 1.6:1, 4 1.8:1, 5 2:1, 6 2.3:1, 7 2.6:1, 8 3:1, 9 3.5:1, 10 4:1, 11 5:1, 12 6:1, 13 8:1, 14 10:1, 15 12:1, 16 20:1, 17 INF:1
