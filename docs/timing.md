# Timing and transport behavior

The local records observed RQ1 echoes followed by DT1 replies; later workbench sessions showed that the echo follows the pedal's THRU settings and is absent with them off ([F-0030](../findings/index.yaml)). A later RawMIDI study measured a 100 ms quiet interval in one read-only session and reported that the interval dominated wall time. These observations are session-scoped and do not establish a device-wide maximum reply gap or a required timing value.

One 284-exchange RawMIDI session then measured replies completing within about 22 ms and no non-realtime byte after any complete reply ([F-0028](../findings/index.yaml)). The quiet interval used there was a tested value; the figures are one pedal, one host, userspace timestamps.

The frame carries no transaction identifier (see `exchange_identity` in the export's `protocol.transport`): replies are matched only by device, command, address and length, so a late reply can look like the answer to a later identical request and two hosts cannot share the pedal. Separately, one host lost the pedal's USB card for seconds at a time ([F-0029](../findings/index.yaml)). A later workbench session measured whole exchanges of about 102 ms directly connected including a 100 ms quiet interval, found identical replies through a USB MIDI router, and saw the card return under the same name about 8 seconds after a cable pull ([F-0031](../findings/index.yaml)); it is one pedal and one host, userspace timing.

Asking sooner does not always bring the next reply sooner. In 12,774 reads on one pedal and one host, a reply requested soon after another was held back, and the hold grew with the size of the previous reply ([F-0035](../findings/index.yaml)):

| Data bytes in the previous reply | From its end to the start of the next reply, median |
| --- | --- |
| 16 | 30.0 ms |
| 22 | 32.0 ms |
| 52 | 42.2 ms |
| 112 | 61.0 ms |
| 243 | 103.9 ms |

This is close to 21 ms plus 0.32 ms per byte of the previous frame, directly connected. It appeared through a USB MIDI router too. The host was the same throughout, so a host-side cause is not excluded, and the request order was fixed.

This reference is transport-independent. It does not recommend opening a port or performing a new timing experiment.

Response fragmentation and interleaved realtime are stream concerns, not timing guarantees. A client should use a bounded receive deadline chosen by its transport policy, retain partial bytes for diagnostics, and never turn a timeout into a write retry. The existing records do not establish a device-wide response gap, maximum frame size, or acknowledgement size.
