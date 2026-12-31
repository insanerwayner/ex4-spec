"""Look up a setting in the export: its name, its address, and what its bytes mean. No pedal is needed.

python use_spec.py tremolo depth             where it is, what it can be, how sure that is
python use_spec.py master bpm --bytes 07 08  what these bytes mean there
python use_spec.py reverb                    every setting with that word

For your own program, copy load(), find(), places() and meaning().
"""

import json
import sys
from pathlib import Path

EXPORT = Path(__file__).resolve().parents[1] / "canonical" / "ex4-spec.json"
KNOWN = {"source_only": "from the source, not compared with a pedal here", "contradicted": "wrong", "inferred": "follows from other evidence",
         **dict.fromkeys(("observed", "correlated", "supported"), "compared with a pedal, often at one or two values")}
PAIRS = {"memory:MIXER A/B BALANCE": lambda n: (min(100, 2 * (100 - n)), min(100, 2 * n)),    # shown as two numbers, F-0022 and F-0023
         "memory:MIXER SPREAD": lambda n: (max(0, 100 - n), max(0, n - 100))}
CURRENT, SYSTEM = "30 00 00 00", "10 00 00 00"      # the current sound, and the settings of the whole pedal


def number(address: str) -> int:
    """An address as a number. Its digits count in 128s."""
    total = 0
    for digit in bytes.fromhex(address):
        total = total * 128 + digit
    return total


def address(value: int) -> str:
    return " ".join(f"{value // 128 ** place % 128:02X}" for place in (3, 2, 1, 0))


def load(path: Path = EXPORT) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def find(spec: dict, words: str) -> list[dict]:
    """The settings with all these words in their name, such as "tremolo depth". An exact name wins."""
    wanted = words.casefold().replace(":", " ").split()
    names = [(d, d["id"].casefold().replace(":", " ").split()) for d in spec["definitions"]]
    exact = [d for d, name in names if wanted in (name, name[1:])]
    return exact or [d for d, name in names if all(any(word in part for part in name) for word in wanted)]


def places(spec: dict, setting: dict) -> dict[str, str]:
    """Every place of a setting: {"FX2": "30 00 51 54", ...}. In stored memory n, add n times 00 04 00 00 to those that begin with 30."""
    space, offset = setting["address"]["space"], setting["address"]["offset"]
    if space == "effect-parameter-block":           # counted from the start of the FX that holds the effect
        starts = {fx: number(CURRENT) + number(spec["memory"]["memory"]["fx_blocks"][fx]["params"]) for fx in ("FX1", "FX2", "FX3", "FX4")}
    elif space == "assignment-record":
        starts = {f"ASSIGN {n + 1}": number("30 02 20 00") + n * number("00 00 10 00") for n in range(8)}
    elif space == "memory-midi-record":
        starts = {f"MIDI set {n + 1}": number("30 02 10 00") + n * 13 for n in range(4)}
    else:
        starts = {"current sound": number(CURRENT)} if space == "preset-relative" else {"system": number(SYSTEM)}
    if "parts" in offset:                           # one setting in several places
        steps = [number(part) for part in offset["parts"]]
    elif "count" in offset:
        steps = [offset["start_numeric"] + n * offset["stride_numeric"] for n in range(offset["count"])]
    else:
        steps = [offset["numeric"]]
    return {name if len(steps) == 1 else f"{name} {i}": address(start + step) for name, start in starts.items() for i, step in enumerate(steps, 1)}


def names(spec: dict, setting: dict) -> dict[int, str]:
    """The stored numbers that have a name: {0: "HALL S", 1: "HALL M", ...}"""
    encoding, tables = setting["encoding"], spec["enumerations"]["tables"]
    listed = encoding["enumeration"] or {}
    if "value_tables." in encoding["name"]:
        listed = tables[encoding["name"].split("value_tables.")[1]]["values"]
    pairs = listed.items() if isinstance(listed, dict) else enumerate(listed)
    shown = [entry["values"] for entry in spec["assignments"]["assignments"]["target_list"]["panel_values"]["entries"]
             if entry["definition_ref"] == setting["id"] and entry.get("differs")]      # where the pedal has another name than the source
    return {int(k): str(v) for k, v in [*pairs, *(encoding["special_values"] or {}).items(), *(pair for values in shown for pair in values.items())]}


def meaning(spec: dict, setting: dict, data: bytes) -> str:
    """What stored bytes say. Where nothing is known about a number, the number itself."""
    encoding = setting["encoding"]
    if len(data) != encoding["width_bytes"]:
        raise ValueError(f"{setting['id']} has {encoding['width_bytes']} bytes, not {len(data)}")
    if encoding["name"].startswith("ascii"):
        return data.decode("ascii").rstrip()
    if len(data) > 1 and not encoding["nibbles"]:   # a record or a list, not one number
        return data.hex(" ").upper()
    stored = 0
    for part in data:                               # half-bytes, the highest first: 07 08 is 120
        stored = stored * 16 + part
    if stored in names(spec, setting):
        return names(spec, setting)[stored]
    if not encoding["raw_range"]:
        return str(stored)
    (low, high), (first, last) = encoding["raw_range"], encoding["display_range"]
    if not low <= stored <= high:
        return f"{stored}, outside the known range"
    if setting["id"] in PAIRS:
        return "{}:{}".format(*PAIRS[setting["id"]](stored))
    return f"{first + (stored - low) * (last - first) / (high - low):g}"


def describe(spec: dict, setting: dict) -> str:
    known, encoding = setting["interpretation"], setting["encoding"]
    lines = [setting["id"]]
    if not known["authoritative"]:
        lines.append("  DO NOT USE     this reading turned out wrong")
    lines += [f"  {name:<15}{place}" for name, place in places(spec, setting).items()]
    lines.append(f"  bytes          {encoding['width_bytes']}")
    if encoding["display_range"]:
        lines.append("  range          {:g} to {:g}, stored as {:g} to {:g}".format(*encoding["display_range"], *encoding["raw_range"]))
    if names(spec, setting):
        lines.append("  names          " + ", ".join(f"{k} = {v}" for k, v in names(spec, setting).items()))
    lines.append(f"  stored as      {encoding['name']}")
    if setting["condition"]:
        lines.append(f"  only when      {json.dumps(setting['condition'], ensure_ascii=False)}")
    found = ", ".join(sorted({e["finding"] for e in setting["evidence_refs"]}))
    lines.append("  how sure       " + KNOWN.get(known["status"], known["status"]) + (f" ({found})" if found else ""))
    return "\n".join(lines)


if __name__ == "__main__":
    words, _, data = " ".join(sys.argv[1:]).partition("--bytes")
    if not words.strip():
        sys.exit(__doc__)
    spec = load()
    found = find(spec, words)
    if len(found) != 1:
        sys.exit("\n".join(d["id"] for d in found) or "No setting has all these words in its name.")
    print(describe(spec, found[0]))
    if data:
        print(f"  {data.strip() + ' means':<15}{meaning(spec, found[0], bytes.fromhex(data))}")
