# Contributing

The repository is not public yet. This is how it is meant to work once it is.

What you send in is under the same [MIT license](LICENSE) as the rest. Send only what you may give away like that.

## What helps most

1. **The same reading on another pedal,** above all with another firmware than 1.02 0065. [Research](docs/research.md#is-your-pedal-like-ours) has five to start with. "The same here" is a result.
2. **An answer to an [open question](research/open-questions.md).** They are sorted by what it takes.
3. **A mistake you found** in a table, a message or an explanation.
4. **A sentence you had to read twice.** Say which one.

## Send a finding

Fill in the [template](research/finding-template.md) and open an issue with it, one question for each. You do not need to edit any data. A maintainer asks what is unclear, gives it a number, and changes the data. You are named as you like.

A program that tests a pedal can hand in its results as a file instead; see [intake](maintainers/intake.md).

Do not send:

- dumps or recordings of whole memories, names of presets, serial numbers or file paths,
- pages or tables copied from BOSS manuals. Say what the manual says, and on which page.

## Change the files

- **The data** is in `spec/`, `findings/` and `research/unknowns.yaml`. `docs/parameters.md`, `docs/memory-layout.md` and `research/open-questions.md` are made from it; do not edit those.
- **What the source claims and what was seen** stay apart. A source that says "confirmed" is not a finding.
- **A finding is not rewritten** when a later one corrects it. The later one says so, and the earlier one gets a note under `answered_later`.
- **An unknown byte is called unknown,** not reserved.
- **Seeing a write work is not permission to write.** Say what was tried and how it was put back.

Then, with `jsonschema` installed ([how](README.md#work-on-this-repository)):

```sh
python tools/validate.py
python tools/generate.py canonical --output canonical/ex4-spec.json
python tools/generate.py docs
python tools/generate.py check
python -m unittest discover -s tests
```

When the export changed, set the date and a counter in `REVISION` first, such as `2026-12-29.2`, and add a line to the [changelog](CHANGELOG.md).
