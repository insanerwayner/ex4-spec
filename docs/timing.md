# Timing and transport behavior

How fast the pedal answers, and what the connection does. All of it was measured on one pedal and one computer. None of it is a promise about yours.

- **A short answer is there within milliseconds.** In 284 reads each answer was complete within about 22 ms, and nothing came after it ([F-0028](../findings/index.yaml)). Through a USB MIDI router the same reads gave the same answers, about 2 ms later ([F-0031](../findings/index.yaml)).
- **The request may come back first.** That depends on the pedal's THRU settings; with both off, nothing came back over USB ([F-0030](../findings/index.yaml)). Over a wireless connection with a router it did come back, with both off (F-0079).
- **Answers carry no request number.** They can be matched only by device, command, address and length. A late answer looks like the answer to a later request that is the same, and two programs cannot share the pedal (`exchange_identity` in the export's `protocol.transport`).
- **The USB connection can drop.** On one computer it was gone for seconds at a time ([F-0029](../findings/index.yaml)). After a cable was pulled and put back it returned under the same name in about 8 seconds ([F-0031](../findings/index.yaml)).

## How soon you can ask again

Asking sooner does not always bring the next reply sooner. In 12,774 reads on one pedal and one host, a reply requested soon after another was held back, and the hold grew with the size of the previous reply ([F-0035](../findings/index.yaml)):

| Data bytes in the previous reply | From its end to the start of the next reply, median |
| --- | --- |
| 16 | 30.0 ms |
| 22 | 32.0 ms |
| 52 | 42.2 ms |
| 112 | 61.0 ms |
| 243 | 103.9 ms |

This is close to 21 ms plus 0.32 ms per byte of the previous frame, directly connected. It appeared through a USB MIDI router too. The host was the same throughout, so a host-side cause is not excluded, and the request order was fixed.

## For your program

- Answers arrive in pieces, and clock bytes can stand between and inside them. Collect until `F7` ([protocol](protocol.md#receiving)).
- Wait for an answer only until a fixed moment, also while the pedal keeps sending other things (F-0072). Choose the time yourself; the longest gap the pedal can leave is not known.
- When no answer came, never repeat a write.
