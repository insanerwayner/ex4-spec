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
