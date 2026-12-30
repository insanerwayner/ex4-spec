# ex4-spec: a MIDI and SysEx reference for the BOSS EX-4

How to talk to a BOSS EX-4 over MIDI: the messages, the address of every known setting, and what the pedal does with them. For people who write editors, controllers and tools.

Unofficial, and not connected with BOSS or Roland.

## Read your first setting

Connect the pedal by USB and close every other program that uses it. On Linux with `alsa-utils`:

```sh
python examples/first_read.py          # lists the MIDI ports
python examples/first_read.py PORT     # prints the name of the current sound
```

This only asks. What it sends is one message, 16 bytes from address `30 00 00 00`:

```text
F0 41 10 01 06 14  11  30 00 00 00  00 00 00 10  40  F7
Roland, EX-4       ask address      length       sum
```

The pedal answers with command `12`, the address, and the 16 letters. [first_read.py](examples/first_read.py) is one short page; `request()` and `answer()` are all another MIDI library needs.

## Find your way

| You want to | Read |
| --- | --- |
| Read a preset, change a sound, load a memory, save, set the memory extent | [Common tasks](docs/tasks.md) |
| Look up a setting: address, values, how sure it is | [Parameters](docs/parameters.md) |
| Understand the messages, addresses and checksums | [Protocol](docs/protocol.md), then [addressing](docs/addressing.md) |
| Know where things are in a preset | [Memory layout](docs/memory-layout.md), [routing](docs/routing.md) |
| Know how fast you can ask | [Timing](docs/timing.md) |
| Write a program that uses this data | [`canonical/ex4-spec.json`](canonical/ex4-spec.json), and [interfacing](docs/interfacing.md) for the order to read it in |
| Find something out yourself | [Research](docs/research.md), then the [open questions](research/open-questions.md) |

## How sure is it?

The list of settings came from the open-source [ex4-editor](https://github.com/hungryjos/ex4-editor). Since then many were compared with a pedal, and some were corrected. So each setting says two things: what the source claims, and what was seen since.

- What was seen is a **finding**, numbered F-0001 and up, in [findings/index.yaml](findings/index.yaml): what was done, on what, and what it does not show.
- What nobody knows yet is an **open question**, numbered like U-ENC-001.
- What turned out wrong stays listed and marked, so that nobody finds it again: [corrected readings](findings/contradictions.md).

Everything was seen on **one pedal, with firmware 1.02 0065**. Nothing here is a promise that a write is safe. [Common tasks](docs/tasks.md) says what worked and how to go back.

## Work on this repository

The most useful thing you can add is a reading from another pedal. [CONTRIBUTING](CONTRIBUTING.md) says how.

The data is in `spec/` and `findings/`, as YAML that is also valid JSON. The export, the parameter table and the open questions are made from it:

```sh
python tools/validate.py                                                  # needs the jsonschema package
python tools/generate.py canonical --output canonical/ex4-spec.json
python tools/generate.py docs
python tools/generate.py check
python -m unittest discover -s tests
```

[Methodology](docs/methodology.md) explains the words used for evidence, [CHANGELOG](CHANGELOG.md) the history, and [maintainers](maintainers/README.md) how it is run.

## Rights

Data, documents and code are under the [MIT license](LICENSE): use them for anything, and keep the notice. Part of the data comes from [ex4-editor](https://github.com/hungryjos/ex4-editor), also MIT; keep [its notice](LICENSES/MIT.txt) too ([third-party notices](THIRD_PARTY_NOTICES.md), [attribution](ATTRIBUTION.md)).

BOSS and Roland are trademarks of Roland Corporation. They and the names of effects and settings are used here only to say which device and which setting is meant; the license gives no rights in them.
