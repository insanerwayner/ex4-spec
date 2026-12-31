# Protocol

The EX-4 speaks Roland's SysEx format. This page is about the messages, not about how to open a MIDI port. [Common tasks](tasks.md) has complete messages to copy.

## A message

```text
F0 41 <device ID> 01 06 14 <command> <address> <length or data> <checksum> F7
```

| Part | Value |
| --- | --- |
| `41` | Roland |
| Device ID | `10` by default |
| `01 06 14` | the model, EX-4 |
| Command | `11` asks (RQ1), `12` carries data (DT1), in both directions |
| Address | four bytes, see [addressing](addressing.md) |
| Length | RQ1 only: four bytes, counted like an address |
| Data | DT1 only |

Every byte between `F0` and `F7` is below `80`.

## Checksum

Add up everything after the command, the address and the length or data. The checksum makes the last seven bits of the sum zero:

```text
checksum = (-sum(body)) & 0x7F
```

## Ask and answer

The tempo of the current sound, two bytes at `30 02 00 06`:

```text
F0 41 10 01 06 14 11 30 02 00 06 00 00 00 02 46 F7      asked
F0 41 10 01 06 14 12 30 02 00 06 07 04 3D F7            answered: 07 04 = 7 × 16 + 4 = 116
```

- **An answer has command `12`** and the same device ID, model and address, the length you asked for, and a correct checksum. Take nothing else for one.
- **The request may come back first**, exactly as sent, when the pedal passes on what it receives (its THRU settings, F-0030) or when something on the way to it does (F-0079). Accept an answer with or without it.
- **There is no request number.** A late answer looks like the answer to a later, identical request. Let one program at a time talk to the pedal, and ask one thing at a time.
- **A write is not confirmed** (F-0032). Read back what you wrote.

## Receiving

A message can arrive in pieces, so collect bytes until `F7`. Clock and other realtime bytes (`F8`, `FA`, `FB`, `FC`, `FE`, `FF`) can stand in the middle of one; they are not part of it. If something else arrives that you did not expect, stop and look, rather than guess. [Timing](timing.md) says how fast answers come.
