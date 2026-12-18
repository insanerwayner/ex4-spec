# Addressing and memory layout

The temporary area begins at `30 00 00 00`. Stored memories begin at `30 04 00 00` and advance by the recorded stride of `+4` on the second address byte with base-128 carry; U128 is `34 00 00 00`. Each preset is sparse: the recorded 30 blocks total 1,731 addressed bytes, but gaps must not be filled as if the memory were contiguous.

All address strings in `spec/` are quoted byte sequences. See `spec/addresses.yaml` for the block list and `spec/memory.yaml` for fields.

For digits `a b c d`, the numeric address is `a×128³+b×128²+c×128+d`. A length uses the same four-digit base-128 representation. Add offsets numerically and carry at 128; ordinary hexadecimal arithmetic is wrong at a seven-bit boundary. Memory and effect addresses are separate contexts: a relative effect offset is not a device address until its slot's parameter-block base is applied.

The structured export exposes both original digits and computed numeric offsets, field width, address space, and conditional context. Composite source ranges remain composite and are not silently made contiguous. Repeated ranges are represented explicitly with `addressing`, `start`, `count`, `stride`, and `end`; the SYSTEM assignment range uses the recorded eight-record base-128 sequence from `00 70 00` through `01 60 00` with stride `00 10 00`.
