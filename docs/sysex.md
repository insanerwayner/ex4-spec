# SysEx framing

The specification describes framing only. It does not select a transport or open a MIDI port.

```text
F0 41 <device-id> 01 06 14 <command> <body...> <checksum> F7
```

All bytes between `F0` and `F7` must be seven-bit values. RQ1 uses an address and a length, while DT1 uses an address and data. Transport implementations should preserve raw frames, reject malformed or conflicting data, and treat an RQ1 echo as a separate observation from DT1 data.

The AEX4 records describe an ALSA `amidi` transport and a later RawMIDI timing study. Those are observed transport behaviors, not requirements of this language-neutral specification.
