# ex4-spec: a MIDI and SysEx reference for the BOSS EX-4

How to talk to a BOSS EX-4 over MIDI: the messages, the address of every known setting, and what the pedal does with them. For people who write editors, controllers and tools.

Unofficial, and not connected with BOSS or Roland.

## Read your first setting

You need Python 3.11 or newer, and there is nothing to install for the examples. The two that talk to a pedal use `amidi`, so they need Linux with `alsa-utils`.

Connect the pedal by USB and close every other program that uses it:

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

## Use the data in your own program

All settings are in one file, [`canonical/ex4-spec.json`](canonical/ex4-spec.json). [use_spec.py](examples/use_spec.py) goes from a name to the address and the meaning of the bytes. It needs neither a pedal nor `amidi`:

```console
$ python examples/use_spec.py master bpm --bytes 07 08
memory:MASTER BPM
  current sound  30 02 00 06
  bytes          2
  range          40 to 250, stored as 40 to 250
  stored as      nib2
  how sure       compared with a pedal, often at one or two values (F-0010, F-0023, F-0039)
  07 08 means    120
```

Copy its functions into your program, or read [interfacing](docs/interfacing.md) for what else is in the file.

## Find your way

| You want to | Read |
| --- | --- |
| Read a preset, change a sound, load a memory, save, set the memory extent | [Common tasks](docs/tasks.md) |
| Look up a setting: address, values, how sure it is | [Parameters](docs/parameters.md) |
| Understand the messages, addresses and checksums | [Protocol](docs/protocol.md), then [addressing](docs/addressing.md) |
| Know where things are in a preset | [Memory layout](docs/memory-layout.md), [routing](docs/routing.md) |
| Know how fast you can ask | [Timing](docs/timing.md) |
| Write a program that uses this data | [`canonical/ex4-spec.json`](canonical/ex4-spec.json), and [interfacing](docs/interfacing.md) for the order to read it in |
| Let an AI agent work with it | [AGENTS.md](AGENTS.md) |
| Find something out yourself | [Research](docs/research.md), then the [open questions](research/open-questions.md) |

## Where this comes from

**The map of settings began with HungryJos.** Their open-source [ex4-editor](https://github.com/hungryjos/ex4-editor), an editor for the EX-4 that runs in the browser, is where nearly all names, addresses and ranges here come from, and the effect codes, the value lists and the list of assignment targets. If you want to edit your sounds rather than write a program, go there.

**What the pedal does with them was tested here,** with a pedal, one question at a time. Among the results:

- loading a memory over MIDI so that the pedal also sends that memory's own MIDI (F-0062)
- saving into a stored memory, block by block, and that it survives switching off (F-0038, F-0050)
- how soon the pedal answers, when it sends a request back, and what it reports by itself (F-0035, F-0030, F-0072)
- setting the first and last memory of the switches (F-0064, F-0069)
- what each of the 26 assignment presets stores, and the range that each new target brings (F-0054, F-0055)
- the complete routing bytes of all five structures (F-0071), and the names of the MIDI settings (F-0049, F-0067)
- corrections to the map: ASSIGN MODE and MODE stood in each other's place (F-0026), TARGET is four bytes long (F-0027), BALANCE reads differently on the screen (F-0022), and WARP has its LEVEL elsewhere (F-0040)

In the export, `source_claim.origin` says for every setting who first mapped it. More in [attribution](ATTRIBUTION.md).

## How sure is it?

About a third of the settings were compared with a pedal here. The rest stand as ex4-editor has them, and most of those are marked there as confirmed on its author's pedal. So each setting says two things: what the source claims, and what was seen since.

- What was seen is a **finding**, numbered F-0001 and up, in [findings/index.yaml](findings/index.yaml): what was done, on what, and what it does not show.
- What nobody knows yet is an **open question**, numbered like U-ENC-001.
- What turned out wrong stays listed and marked, so that nobody finds it again: [corrected readings](findings/contradictions.md).

Everything was seen on **one pedal, with firmware 1.02 0065**. Nothing here is a promise that a write is safe. [Common tasks](docs/tasks.md) says what worked and how to go back.

## Work on this repository

The most useful thing you can add is a reading from another pedal. [CONTRIBUTING](CONTRIBUTING.md) says how.

**Edit** the data in `spec/`, `findings/` and `research/unknowns.yaml`; it is YAML that is also valid JSON. **Do not edit** `canonical/ex4-spec.json`, `docs/parameters.md`, `docs/memory-layout.md` or `research/open-questions.md`; they are made from it.

The checks need one package, `jsonschema`. Once, in the folder of the repository:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install "jsonschema>=4.18"
```

After each change:

```sh
python tools/validate.py
python tools/generate.py canonical --output canonical/ex4-spec.json
python tools/generate.py docs
python tools/generate.py check
python -m unittest discover -s tests
```

[Methodology](docs/methodology.md) explains the words used for evidence, [CHANGELOG](CHANGELOG.md) the history, and [maintainers](maintainers/README.md) how it is run.

## Rights

Data, documents and code are under the [MIT license](LICENSE): use them for anything, and keep the notice. Part of the data comes from [ex4-editor](https://github.com/hungryjos/ex4-editor), also MIT; keep [its notice](LICENSES/MIT.txt) too ([third-party notices](THIRD_PARTY_NOTICES.md), [attribution](ATTRIBUTION.md)).

BOSS and Roland are trademarks of Roland Corporation. They and the names of effects and settings are used here only to say which device and which setting is meant; the license gives no rights in them.
