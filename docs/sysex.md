# SysEx framing

The specification describes framing only. It does not select a transport or open a MIDI port.

```text
F0 41 <device-id> 01 06 14 <command> <body...> <checksum> F7
```

All bytes between `F0` and `F7` must be seven-bit values. RQ1 uses an address and a length, while DT1 uses an address and data. Transport implementations should preserve raw frames, reject malformed or conflicting data, and treat an RQ1 echo as a separate observation from DT1 data.

Input may be fragmented at any byte boundary, so buffer until `F7`. MIDI realtime bytes (`F8`, `FA`, `FB`, `FC`, `FE`, `FF`) may be interleaved; record them separately without placing them in the SysEx body. Any other unexpected stream byte is a validation error unless the transport policy explicitly documents it.

The synthetic RQ1 and DT1 exchange in [protocol.md](protocol.md) is complete and checksum-tested. It is not a capture and must not be replayed as a write or treated as device acknowledgement.

The AEX4 records describe an ALSA `amidi` transport and a later RawMIDI timing study. Those are observed transport behaviors, not requirements of this language-neutral specification.
