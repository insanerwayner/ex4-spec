# Research

How to find something out about the EX-4 that nobody has written down, or check that your pedal does what this reference says. You need the pedal, a USB cable and an hour. Most [open questions](../research/open-questions.md) can be answered by only looking and reading.

## Is your pedal like ours?

Everything here comes from **one pedal with firmware 1.02 0065**. Even a "yes, the same" from another one is worth more than most new findings. Look up your version on the pedal, close other MIDI programs, and try these. All of them only read:

| On the pedal | Read | Expect | Finding |
| --- | --- | --- | --- |
| The tempo of the current sound at 120 | `30 02 00 06`, 2 bytes | `07 08` | F-0010, F-0023 |
| U005 loaded | `00 00 00 00`, 2 bytes | `00 04` | F-0037 |
| A/B BALANCE turned until it shows 100:98 | `30 01 60 03`, 1 byte | `31` | F-0022 |
| Memory extent from U001 to U005 | `10 00 00 00`, 4 bytes | `00 00 00 04` | F-0064 |
| Assignment 1 at MANUAL instead of PRESET | `30 02 20 01`, 1 byte | `01` instead of `00` | F-0026 |

```sh
cd examples
python first_read.py                          # lists the ports
python read.py PORT "30 02 00 06" 2
```

For the last one, the assignment must belong to the memory: PREF at MEMORY.

## An experiment, from start to end

Which of the two bytes at `10 00 60 04` is MIDI IN THRU, and which is USB IN THRU? The guide lists MIDI IN THRU first, but nobody had checked. On 2026-12-29 it took five minutes:

1. **Write down what you expect,** before you read anything: "MIDI IN THRU is the first byte."
2. **Read the starting point.** Both settings were OFF on the screen.
   ```sh
   python read.py PORT "10 00 60 04" 2 --watch
   ```
   ```text
   10 00 60 04  00 00
   ```
3. **Change one thing.** MIDI IN THRU to MIDI OUT on the pedal, then Enter:
   ```text
   10 00 60 04  byte 0: 00 -> 01  (0 -> 1)
   ```
4. **Change it back** and read again. If the byte does not return, something else changed it.
   ```text
   10 00 60 04  byte 0: 01 -> 00  (1 -> 0)
   ```
5. **Do the same with the other setting.** Only byte 1 moved, and came back.
6. **Ask what else could explain it.** Did you touch anything else? Was another program reading?

That became [F-0067](../findings/index.yaml), and the question was settled. The whole method is: expect, read, change one thing, read, change back, read. If your expectation was wrong, that is a result too, and often the better one.

**Now you.** These are as short, and still open: what the KEY screen calls the key above C (`U-ENC-005`), how far down DRIVE goes on its own screen (`U-ENC-004`), and whether ASSIGN MODE sits in the same place in assignments 2, 3, 5 and 6 (`U-BYTE-002`). The steps are in the [open questions](../research/open-questions.md).

To find where an unknown setting lives, watch a whole block instead, such as the 13 bytes from `30 02 00 00` or the 11 from `10 00 60 00`. [memory-layout.md](memory-layout.md) lists the blocks. Do not read across a gap between two blocks.

## Before you write to the pedal

Stay with reading as long as it can answer the question. If it cannot:

| You write to | What can happen | Before you do |
| --- | --- | --- |
| The current sound, `30 00 00 00` and up | It sounds wrong until you load a memory | Turn your amplifier down |
| A stored memory | It is replaced at once, and stays so | Read all 30 blocks to a file; use a memory you can lose |
| System settings, `10` | They apply to every memory, and stay | Read the setting; know how to set it back on the pedal |
| `7F` or `40` to `43`, anything else | Unknown. On another BOSS model the commands that erase and initialize are in `7F` | Do not |

- Write one thing, read it back, and compare everything around it.
- **Never send a write again because nothing came back.** The pedal does not confirm writes.
- Put it back, and read again to see that it is back.

[Common tasks](tasks.md) has the messages that are known to work.

## Write it down

Copy [finding-template.md](../research/finding-template.md). What makes a finding useful to others:

- **What you did, so that someone can repeat it:** the pedal's firmware, the connection, each step, the bytes, and the words on the screen.
- **What it does not show.** One value on one pedal is one value on one pedal. Say so, and it can be trusted.
- **What you saw apart from what you think it means.** "Byte 4 went from 00 to 01" is seen. "Byte 4 is MIDI IN THRU" follows from it.

Leave out recordings of whole memories, the names of your presets and serial numbers. [CONTRIBUTING](../CONTRIBUTING.md) says where to send it.
