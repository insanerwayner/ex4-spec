# Checksums

For a body `B`, the recorded checksum is:

```text
checksum = (-sum(B)) & 0x7f
```

Equivalently, `(sum(B) + checksum) mod 128 == 0`. The body includes the address and data/length bytes after the command. A frame with an invalid checksum is not silently discarded; it is an invalid observation.
