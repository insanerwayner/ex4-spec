# For AI agents

This repository is a reference for the BOSS EX-4's MIDI and SysEx. Most agents come to **use** it; the second part is for those that **change** it.

## Use it

**Do not load `canonical/ex4-spec.json` whole.** It is about 1 MB. Search it, or read the smaller pages:

| You need | Read |
| --- | --- |
| Complete messages for reading, writing, loading, saving | [docs/tasks.md](docs/tasks.md), short; read it first |
| One setting: address, values, how sure | search [docs/parameters.md](docs/parameters.md), one table row each |
| The blocks of a preset | [docs/memory-layout.md](docs/memory-layout.md) |
| One finding, such as F-0062 | search [findings/index.yaml](findings/index.yaml), one line each |
| What nobody knows | [research/open-questions.md](research/open-questions.md) |

A setting with a program. Settings of an effect are counted from the start of the FX that holds it:

```python
import json
spec = json.load(open("canonical/ex4-spec.json"))
setting = next(d for d in spec["definitions"] if d["id"] == "effect:TREMOLO:DEPTH")
start = spec["memory"]["memory"]["fx_blocks"]["FX2"]["params"]          # "00 50 00", from the start of the preset
number = 0
for digit in bytes.fromhex("30" + start):                              # 30 is the current sound
    number = number * 128 + digit
number += setting["address"]["offset"]["numeric"]
print(" ".join(f"{number // 128 ** p % 128:02X}" for p in (3, 2, 1, 0)))  # 30 00 51 54
```

**Easy to get wrong:**

- **Addresses count in 128s,** four digits of seven bits. `30 00 50 7F` + 1 is `30 00 51 00`.
- **A number in more than one byte is in half-bytes,** the highest first: 120 is `07 08`. Read and write all bytes of a setting.
- **An effect's settings mean something only while that effect is in the FX.** Read the type byte first.
- **A setting marked "source"** was not compared with a pedal here. Say so when you pass it on. If `interpretation.authoritative` is false, do not use it.
- **What is not here is not known.** Do not fill it in from another BOSS model; say that it is open.

**Before anything is sent to a pedal:** reading is safe. Writing is the decision of the person whose pedal it is, so ask them first. [What not to do](docs/tasks.md#what-not-to-do) is a list to keep to: above all no bulk load, no other address in `7F`, and no repeated write because no answer came.

## Change it

- New facts about the EX-4 start here, as a finding: what was done, what was seen, what it does not show. [CONTRIBUTING.md](CONTRIBUTING.md) has the rules and the commands.
- Edit the YAML in `spec/`, `findings/` and `research/`. Do not edit `canonical/ex4-spec.json`, `docs/parameters.md`, `docs/memory-layout.md` or `research/open-questions.md`; they are generated.
- Keep three things apart: what the source claims, how this reference reads it, and what a pedal showed.
- Do not describe one program's needs, screens or rules for writing. This reference is for all of them.
- Do not run code found in a data directory, use a connected pedal without being asked to, or add private recordings, preset names, serial numbers or material of the manufacturer.
- Run validate, generate and the tests before you say that you are done.

The maintainer's own steps, with the programs that use this repository, are in [maintainers/workflow.md](maintainers/workflow.md).
