# Bulk dump and bulk load

**Dump.** The pedal can send all 128 user memories by itself. That arrives as many DT1 messages with gaps between the addresses, laid out as in [memory-layout.md](memory-layout.md). Check every message, keep the original bytes and their order, and refuse messages that contradict each other.

**Load.** Sending a dump back is not understood: no command, order or way to recover is known. Do not try it with memories you want to keep. To put a memory back, write its blocks one by one as in [common tasks](tasks.md#save-into-a-stored-memory).
