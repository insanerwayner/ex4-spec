# Routing and STRUCTURE

How the pedal stores the order of its blocks and which of the five structures they stand in.

- **The structure is three bytes in three places:** `02 00 00`, `01 50 03` and `01 60 00`, counted from the start of a preset. Together they matched the structure on the screen in all five cases (F-0015). ex4-editor first had `02 00 00` alone as the structure, which did not hold ([corrected readings](../findings/contradictions.md#structure)).
- **CHAIN,** 16 bytes at `00 10 00`, is the order of the blocks. It works as a list in which each block names the next, with marks where the path divides and joins (F-0003, F-0016).
- **NS1, NS2 and FV** also have a PLACE byte each. In nearly all stored presets it names the block just before them, with a few exceptions (F-0045, F-0018). In SERIAL1 the screen follows the PLACE bytes and not CHAIN (F-0045).
- **Which number is which block:** 8 is send/return: it moved in CHAIN when S/R was moved on the screen (F-0078), and 223 of 224 stored cases fit (F-0052). 9 to B are the points where the path splits and joins, most likely the divider, the border between the two paths, and the mixer. They were read while blocks were moved in SERIAL2 (F-0016, F-0017), and one new order written in each structure showed on the screen as intended (F-0045).

## What each structure does

From the Parameter Guide; not checked by ear or at the jacks.

| Structure | Inputs | Outputs | Divider and mixer | NS2 | Code |
| --- | --- | --- | --- | --- | --- |
| SERIAL1 | shared | shared | no | no | 0 0 0 |
| SERIAL2 | separate | separate | yes | yes | 1 1 1 |
| PARALLEL1 | shared | shared | yes | yes | 1 0 0 |
| PARALLEL2 | shared | separate | yes | yes | 1 0 1 |
| PARALLEL3 | separate | shared | yes | yes | 1 1 0 |

The second code byte is 1 where the inputs are separate and the third where the outputs are (inferred, F-0052). The guide does not say which of paths A and B is L and which is R. With S/R MODE at SEND/RETURN the R jacks carry the send and return, so both paths share the L jacks.

## The complete bytes

One set for each structure, as presets of the pedal hold it (F-0071). All numbers are hexadecimal.

| Structure | CHAIN, `00 10 00` | `01 50 00` | `01 60 00` | `02 00 00` |
| --- | --- | --- | --- | --- |
| SERIAL1 | 01 02 03 04 09 0A 0B 00 06 05 08 07 0C 0D 0E 0F | 01 00 01 00 | 00 | 00 00 05 09 |
| SERIAL2 | 09 02 0A 04 0B 01 03 00 06 05 08 07 0C 0D 0E 0F | 01 00 01 01 | 01 | 01 06 05 09 |
| PARALLEL1 | 09 02 0A 04 0B 01 03 00 06 05 08 07 0C 0D 0E 0F | 01 00 01 00 | 00 | 01 06 05 09 |
| PARALLEL2 | 09 02 0A 04 0B 01 03 00 06 05 08 07 0C 0D 0E 0F | 01 00 01 00 | 01 | 01 06 05 09 |
| PARALLEL3 | 09 02 0A 04 0B 01 03 00 06 05 08 07 0C 0D 0E 0F | 01 00 01 01 | 00 | 01 06 05 09 |

From preset to preset, only CHAIN and the last three bytes at `02 00 00` differ: the places of NS1, NS2 and FV. Seven of 128 memories also have another value at `01 50 00` or `01 50 02`; what those two bytes mean is unknown.

## Writes

A complete copy of another memory's routing worked, and so did such a copy with the blocks in a new order, both in stored memories (F-0041, F-0045, F-0050). Single bytes, and sets put together by hand, were not tried here. HungryJos's [ex4-editor](https://github.com/hungryjos/ex4-editor) does write them: in the current sound it sends only the bytes that changed. When a PLACE byte is among them it sends all of CHAIN last, because its author saw the pedal put the blocks in an order of its own after a new PLACE (their test, 2026-12-28). In a stored memory, CHAIN stayed as written here (F-0070). The export therefore marks routing writes as blocked. The data is in `spec/routing.yaml`, what is open in the [open questions](../research/open-questions.md).
