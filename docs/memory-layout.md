<!-- Made by tools/generate.py docs. Change the data, not this page. -->
# Memory layout

## The areas

| From | What is there | Known |
| --- | --- | --- |
| `00 00 00 00` | **current memory**: two nibbles, most significant first: the number of the loaded memory, 0-127 = U001-U128 and 128-255 = P001-P128 (F-0037); a write changes the number and what the screen shows of it, and loads nothing (F-0062) | observed |
| `10 00 00 00` | **SYSTEM**: system settings; some meanings and write behavior remain unknown | observed |
| `20 00 00 00` | **program map**: receive program map: 128 nibble pairs here for bank 1 and 128 at 20 00 10 00 for bank 2, each the memory number that program recalls (F-0037); a write is untested | observed |
| `30 00 00 00` | **TEMP**: current temporary sound; may contain unsaved changes | documented |
| `30 04 00 00` | **stored memories**: sparse stored preset slots using the recorded stride | documented |
| `40 00 00 00` to `43 7F 7F 7F` | **GEAR SUITE candidate regions**: existing records identify regions 40-43 but not their identities or semantics | unknown |
| `7F 00 00 01` | **attachment candidate**: one byte, 0 or 1; other BOSS editors call 1 editor mode. At 1 the pedal obeys the memory select command at 7F 00 01 00, and at 0 it did not (F-0062). At 1 it also reports each new value of a setting that is moving, without being asked (F-0072). What else it changes is unknown | observed |
| `7F 00 01 00` | **memory select command**: two bytes, the first 0 and the second the number of a user memory, 0-127 = U001-U128: loads it while 7F 00 00 01 is 1, sends its MEMORY MIDI and then the whole temporary sound as DT1 frames; the number at 00 00 00 00 stays and is written separately (F-0062) | observed |

## A preset

30 blocks, together 1,731 bytes, with gaps between them. The current sound is at `30 00 00 00`, and the user memories follow it with the same layout:

| Memory | Starts at |
| --- | --- |
| Current sound | `30 00 00 00` |
| U001 | `30 04 00 00` |
| U002 | `30 08 00 00` |
| U031 | `30 7C 00 00` |
| U032 | `31 00 00 00` |
| U128 | `34 00 00 00` |

That is *n* × `00 04 00 00` after the current sound, with a carry at 128. The preset memories P001 to P128 were not found at such addresses; only the name of P001 answered, at `34 04 00 00` (F-0037).

Read and write each block on its own. Do not read across a gap, and do not take a gap or an unnamed byte for unused.

| Address in the current sound | Bytes | What it holds |
| --- | ---: | --- |
| `30 00 00 00` | 16 | Name |
| `30 00 10 00` | 16 | [Order of the blocks](routing.md) (CHAIN) |
| `30 00 20 00` | 2 | FX1: switch and type |
| `30 00 30 00` | 243 | FX1: settings, bytes 0 to 242 |
| `30 00 31 73` | 112 | FX1: settings, bytes 243 to 354 |
| `30 00 40 00` | 2 | FX2: switch and type |
| `30 00 50 00` | 243 | FX2: settings, bytes 0 to 242 |
| `30 00 51 73` | 112 | FX2: settings, bytes 243 to 354 |
| `30 00 60 00` | 2 | FX3: switch and type |
| `30 00 70 00` | 243 | FX3: settings, bytes 0 to 242 |
| `30 00 71 73` | 112 | FX3: settings, bytes 243 to 354 |
| `30 01 00 00` | 2 | FX4: switch and type |
| `30 01 10 00` | 243 | FX4: settings, bytes 0 to 242 |
| `30 01 11 73` | 112 | FX4: settings, bytes 243 to 354 |
| `30 01 20 00` | 4 | Foot volume |
| `30 01 30 00` | 4 | NS1 |
| `30 01 40 00` | 4 | NS2 |
| `30 01 50 00` | 4 | Unknown, and the second byte of the [layout code](routing.md) |
| `30 01 60 00` | 6 | Mixer, with the third byte of the layout code |
| `30 01 70 00` | 8 | Send/return |
| `30 02 00 00` | 13 | First byte of the layout code, places of NS1, NS2 and FV, and the master settings |
| `30 02 10 00` | 52 | [Memory MIDI](parameters.md#memory-midi), four sets of 13 bytes |
| `30 02 20 00` | 22 | Assignment 1 |
| `30 02 30 00` | 22 | Assignment 2 |
| `30 02 40 00` | 22 | Assignment 3 |
| `30 02 50 00` | 22 | Assignment 4 |
| `30 02 60 00` | 22 | Assignment 5 |
| `30 02 70 00` | 22 | Assignment 6 |
| `30 03 00 00` | 22 | Assignment 7 |
| `30 03 10 00` | 22 | Assignment 8 |

[parameters.md](parameters.md) has every setting in these blocks.
