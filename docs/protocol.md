# Protocol reference

The recorded EX-4 frame begins with `F0 41`, a seven-bit device ID, model ID `01 06 14`, a command, address/data body, checksum, and `F7`. The default device ID in the local records is `10`; callers must select and validate the device explicitly.

## Commands

| Command | Code | Body | Interpretation |
| --- | --- | --- | --- |
| RQ1 | `11` | four address bytes + four length bytes | request a read |
| DT1 | `12` | four address bytes + payload | data/read reply or write frame |

An echoed RQ1 is not a DT1 readback. A valid reply must match the device, model, command, address, payload length, seven-bit constraints, and checksum. Conflicting or unexpected replies stop the exchange.

## Address and checksum

Addresses use four base-128 digits. The value is `a×128³+b×128²+c×128+d`, not ordinary hexadecimal arithmetic. The checksum is the low seven bits of the two's-complement negative sum of the address-and-data body.

See [sysex.md](sysex.md), [addressing.md](addressing.md), and [checksums.md](checksums.md) for the structured forms.

## Complete synthetic exchange

This is a complete two-byte synthetic read example for `30 02 00 06`:

```text
RQ1 request / exact echo:
F0 41 10 01 06 14 11 30 02 00 06 00 00 00 02 46 F7

DT1 reply carrying payload 07 04:
F0 41 10 01 06 14 12 30 02 00 06 07 04 3D F7
```

For RQ1, the checksum body is `30 02 00 06 00 00 00 02`; `(-sum(body)) & 7F = 46`. For DT1, the body is `30 02 00 06 07 04`; the checksum is `3D`. The independent offline test recomputes both values and rejects altered checksums.

The read-only client sequence is: build RQ1; accept an exact echo as an echo only; continue buffering fragmented input; record interleaved realtime as transport events; accept only a DT1 whose manufacturer, device, model, command, address, payload length, seven-bit body, and checksum match; otherwise stop on ambiguity. Existing response-size observations are one exact echo plus one DT1 for qualified targeted reads, not a universal acknowledgement contract.
