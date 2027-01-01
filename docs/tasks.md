# Common tasks

What to send to an EX-4, and what comes back. [parameters.md](parameters.md) lists every setting with its address; [protocol.md](protocol.md) explains the messages.

All of this was seen on **one pedal with firmware 1.02 0065**. The numbers in brackets are the [findings](../findings/index.yaml) it rests on; each says how far it was tested. The frames use device ID `10`, the default.

## Before you start

- **One program at a time.** A reply carries no request number, so two programs that read at once cannot tell their replies apart. Close other editors.
- **Reading changes nothing.** Begin there.
- **Writing is at your own risk.** This page says what worked, not that it is safe. The pedal does not confirm a write, so read back what you wrote (F-0032).
- **Back up first.** Read a memory completely and keep it in a file before you write to it. A write to a stored memory or to a system setting counts at once, without WRITE on the pedal.
- **A request may come back before its answer**, depending on the pedal's THRU settings (F-0030) or on what is between it and the computer (F-0079). An echo starts with the same bytes but has command `11`; the answer has `12`.

## Read

### The name of the current sound

Ask for 16 bytes at `30 00 00 00`:

```text
F0 41 10 01 06 14 11 30 00 00 00 00 00 00 10 40 F7
```

The answer has command `12`, the same address, and the name in ASCII, filled up with spaces. [first_read.py](../examples/first_read.py) does this.

### One setting

The tempo is two bytes at `30 02 00 06`:

```text
F0 41 10 01 06 14 11 30 02 00 06 00 00 00 02 46 F7
```

`07 08` means 7 × 16 + 8 = 120. Ask for all bytes of a setting, from its first one; part of a setting is not answered (F-0021, F-0025).

### Which memory is loaded

Two half-bytes at `00 00 00 00`: 0 to 127 are U001 to U128, 128 to 255 are P001 to P128 (F-0037).

```text
F0 41 10 01 06 14 11 00 00 00 00 00 00 00 02 7E F7
```

### A whole preset

A preset is 30 blocks, together 1,731 bytes, with gaps between them; [memory-layout.md](memory-layout.md) lists them. Read each block on its own. The blocks have at most 243 bytes.

The current sound starts at `30 00 00 00`. Memory U*n* starts *n* × `00 04 00 00` later, so U005 is at `30 14 00 00`, and U032 at `31 00 00 00`. Its name:

```text
F0 41 10 01 06 14 11 30 14 00 00 00 00 00 10 2C F7
```

The pedal takes about as long to send the next reply as the previous one was long: 30 ms after 16 bytes, 104 ms after 243 (F-0035). All 128 memories take a few minutes.

## Change the current sound

Write to the same addresses with command `12`. The tempo to 120:

```text
F0 41 10 01 06 14 12 30 02 00 06 07 08 39 F7
```

The pedal uses it at once (F-0053). Nothing is saved, and loading any memory discards it. Wait a moment, 100 ms worked, then read the setting back.

- **Another effect:** write its code to the type byte of the FX. The settings of every effect have their own place in the block, so they are kept (F-0009, F-0061). It also worked in an FX that was on (F-0074).
- **Assignments:** a new PRESET also sets MODE, TARGET, MIN and MAX (F-0054). A new TARGET sets MIN and MAX to a range of its own (F-0055), so write TARGET first and the range after it.

## Load a memory

### So that the pedal also sends the memory's MIDI

Three writes, here for U005 (F-0062):

```text
F0 41 10 01 06 14 12 7F 00 00 01 01 7F F7
F0 41 10 01 06 14 12 00 00 00 00 00 04 7C F7
F0 41 10 01 06 14 12 7F 00 01 00 00 04 7C F7
```

1. `7F 00 00 01` = 1 makes the pedal obey the third message.
2. The number of the memory at `00 00 00 00`, from 0. On its own this only changes the number on the screen.
3. The same number at `7F 00 01 00` loads the memory. The pedal sends its Memory MIDI, and then the whole new sound without being asked.

When the pedal has gone quiet, set the byte back. If an assignment such as a WAVE PEDAL keeps moving a setting, the pedal may go on reporting it and never go quiet (F-0072); set the byte back all the same:

```text
F0 41 10 01 06 14 12 7F 00 00 01 00 00 F7
```

Judge the result by the sound you read, not by the number. This was tried with user memories only. **Write to no other address in `7F`:** on another BOSS model the commands to save, initialize, insert and exchange patches stand right beside this one.

### With a Program Change

Send it on the pedal's receive channel. It loads the memory that the pedal's program map gives for that number; Bank Select MSB 1, LSB 0 before it reaches P001 to P128 (F-0037). The pedal then sends no Memory MIDI (F-0042), and it sometimes ignores the message (F-0048), so read which memory is loaded.

## Save into a stored memory

A write to a stored memory replaces it at once and is still there after switching off and on (F-0038). What worked, with two different programs (F-0038, F-0050):

1. Read all 30 blocks of the memory and keep them in a file.
2. Write only the blocks that differ, one message for each **whole block**. Part of a block is untested.
3. Wait about 100 ms and read each block back before you write the next.
4. If one differs or does not come, stop. Do not send it again; read the whole memory and find out what is there.
5. At the end, read all 30 blocks and compare them.

What you hear does not change until the memory is loaded. To undo it, write the blocks from the file in the same way.

**Routing** is the order of the blocks and the structure, several bytes in four places. Only complete copies from another memory, and such copies with the blocks in a consistent new order, were tried (F-0041, F-0045). Do not change one of these bytes on its own; see [routing.md](routing.md).

## Set the memory extent

The first and the last memory that the switches step through, two half-bytes each (F-0064). Read both:

```text
F0 41 10 01 06 14 11 10 00 00 00 00 00 00 04 6C F7
```

U001 to U008 is `00 00` at `10 00 00 00` and `00 07` at `10 00 00 02`:

```text
F0 41 10 01 06 14 12 10 00 00 00 00 00 70 F7
F0 41 10 01 06 14 12 10 00 00 02 00 07 67 F7
```

The pedal uses it at once. Never let the first be above the last, not even between the two writes; what happens then is unknown. It survives switching off (F-0069).

## What not to do

- **Do not send a bulk dump back to the pedal.** Loading one is not understood ([bulk.md](bulk.md)).
- **Do not write to `40` to `43`** (GEAR SUITE). We know of nobody who has tried it.
- **Take care with the other system settings.** Only the memory extent and the eight assignments were written here. HungryJos's [ex4-editor](https://github.com/hungryjos/ex4-editor) also writes S/R MODE, EXP HOLD, LOCK, COLOR, OUT LEVEL, the input settings and the global EQ: one setting in a message, then it reads it back. Its author notes that S/R MODE works and shows on the pedal at once. That was their test, not ours. Such a write counts for all memories, OUT LEVEL can make it loud, and before S/R MODE that editor asks you to unplug INPUT R and OUTPUT R, because of feedback.
- **Do not repeat a write because no answer came.** The pedal never confirms one.
