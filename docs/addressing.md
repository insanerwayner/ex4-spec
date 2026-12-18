# Addressing and memory layout

The temporary area begins at `30 00 00 00`. Stored memories begin at `30 04 00 00` and advance by the recorded stride of `+4` on the second address byte with base-128 carry; U128 is `34 00 00 00`. Each preset is sparse: the recorded 30 blocks total 1,731 addressed bytes, but gaps must not be filled as if the memory were contiguous.

All address strings in `spec/` are quoted byte sequences. See `spec/addresses.yaml` for the block list and `spec/memory.yaml` for fields.
