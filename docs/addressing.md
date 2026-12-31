# Addressing

An address is four digits, such as `30 02 00 06`. Each digit goes from `00` to `7F`, so it counts in 128s and not in 256s.

## Count with addresses

For the digits `a b c d` the number is `a × 128³ + b × 128² + c × 128 + d`. To add something, turn the address into a number, add, and turn it back:

```text
30 00 50 00  +  212  =  30 00 51 54        212 = 1 × 128 + 84, and 84 is 54 in hexadecimal
30 00 50 7F  +    1  =  30 00 51 00        not 30 00 50 80
```

The length in a request is written in the same way: 243 bytes is `00 00 01 73`.

## Where things start

- The **current sound** starts at `30 00 00 00`.
- **Stored memories** start at `30 04 00 00` for U001, and each next one is `00 04 00 00` later. U128 is at `34 00 00 00`.
- **Inside a preset** there are 30 blocks with gaps between them, 1,731 bytes in all ([memory layout](memory-layout.md)). Read each block on its own; do not fill the gaps.
- **The settings of an effect** are counted from the start of the FX that holds it, so the same setting has another address in FX1 than in FX2.

## In the export

`definitions[].address` has the digits, the same as a number, the width in bytes, and in `space` what the address counts from. A setting that is repeated, such as the eight system assignments, has `start`, `count`, `stride` and `end`. Where the bytes of a setting do not stand together, the parts are listed one by one.
