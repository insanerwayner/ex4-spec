# Timing and transport behavior

The local records observed RQ1 echoes followed by DT1 replies. A later RawMIDI study measured a 100 ms quiet interval in one read-only session and reported that the interval dominated wall time. These observations are session-scoped and do not establish a device-wide maximum reply gap or a required timing value.

This reference is transport-independent. It does not recommend opening a port or performing a new timing experiment.

Response fragmentation and interleaved realtime are stream concerns, not timing guarantees. A client should use a bounded receive deadline chosen by its transport policy, retain partial bytes for diagnostics, and never turn a timeout into a write retry. The existing records do not establish a device-wide response gap, maximum frame size, or acknowledgement size.
