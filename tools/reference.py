"""The readable pages that are made from the data: parameters, memory layout and open questions."""

from __future__ import annotations

import re
from typing import Any

from common import ROOT, address_value, definition_rows, format_address, load_data, normalized_definitions

PAGES = {"parameters": "docs/parameters.md", "layout": "docs/memory-layout.md", "questions": "research/open-questions.md"}
NOTE = "<!-- Made by tools/generate.py docs. Change the data, not this page. -->"
KNOWN = {"observed": "compared", "correlated": "compared", "supported": "compared", "inferred": "inferred", "source_only": "source",
         "contradicted": "**wrong**", "disputed": "disputed", "unknown": "unknown"}
# Said shorter here than in the data.
TEXT = {"memory:name": ("16 characters", "ASCII, spaces at the end"), "memory:CHAIN": ("the order of the blocks", "[routing](routing.md)"),
        "memory:STRUCTURE": ("", "first byte of the [layout code](routing.md), not a choice of five"), "memory:ROUTING DIVIDER CODE": ("", "second byte of the [layout code](routing.md)"),
        "memory:MIXER MODE": ("", "third byte of the [layout code](routing.md)"),
        "memory:MIXER A/B BALANCE": ("100:0 to 0:100", "0 to 100, 50 = 100:100; below that A stays at 100 and B is twice the number, above it B stays at 100"),
        "memory:MIXER SPREAD": ("100:0 to 0:100", "0 to 200, 100 = 0:0; between 0 and 100 not compared"),
        "assignment:TARGET": ("the setting it moves", "its place in the TARGET list, 0 to 1379"), "assignment:PREF?": ("", "part of TARGET"),
        "assignment:MIN": ("as the target shows its value", "as the target stores it"), "assignment:MAX": ("as the target shows its value", "as the target stores it"),
        "system:FOOTSW setting (on/off)": ("▼&▲ SW: OFF, MEM/MAN", "0, 1"),
        "system:MEM EXTENT MIN": ("U001 to P128", "0 = U001, 127 = U128, 128 = P001"), "system:MEM EXTENT MAX": ("U001 to P128", "0 = U001, 127 = U128, 128 = P001, 255 = P128"),
        "system:SYSTEM-ASSIGN 1-8": ("eight assignments", "PREF (0 MEMORY, 1 SYSTEM), then the 22 bytes of an [assignment](#assignments)")}
SHORT = 7        # a list of up to this many names stands in the table; a longer one stands below it


def _number(value: float) -> str:
    return str(int(value)) if float(value).is_integer() else f"{value:g}"


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _anchor(title: str) -> str:
    return "".join(c for c in title.lower().replace(" ", "-") if c.isalnum() or c in "-_")


def _names(values: Any) -> list[tuple[str, str]]:
    return [(str(k), str(v)) for k, v in (values.items() if isinstance(values, dict) else enumerate(values))]


def _shown(row: dict[str, Any], item: dict[str, Any], tables: dict[str, Any], below: list[str]) -> tuple[str, str]:
    """(what the screen shows, how it is stored)"""
    ui = row.get("ui") if isinstance(row.get("ui"), dict) else {}
    if item["id"] in TEXT:
        return TEXT[item["id"]]
    encoding, listed = item["encoding"], row.get("values") or None
    named = re.fullmatch(r"u8, index in value_tables\.(\w+)", str(encoding["name"]))
    extra = []
    if isinstance(ui.get("off"), int):
        extra.append(f"{ui['off']} = OFF")
    if isinstance(ui.get("notes"), dict):
        raw = sorted(int(k) for k, v in (encoding["special_values"] or {}).items() if v != "OFF")
        extra.append(f"{raw[0]} to {raw[-1]} = [note lengths](#{_anchor(ui['notes']['table'])})" + (", short to long" if ui["notes"].get("reverse") else ""))
    if listed:
        names = [(k, item["panel"].get(k, v)) for k, v in _names(listed)]
        if len(names) <= SHORT:
            return "; ".join(f"{k} = {v}" for k, v in names), "the number"
        below.append(f"**{row['field']}:** " + ", ".join(f"{k} {v}" for k, v in names))
        return f"{len(names)} names, see below", "the number"
    if named or ui.get("values") in tables:
        table = named.group(1) if named else ui["values"]
        return f"[{table}](#{_anchor(table)})", "the number"
    if ui.get("kind") == "bool" or encoding["name"] in ("u8 0/1", "u8, 0 = OFF, 1 = ON"):
        return "OFF, ON", "0, 1"
    if encoding["display_range"]:
        low, high = encoding["display_range"]
        unit = f" {ui.get('unit') or row.get('unit')}" if ui.get("unit") or row.get("unit") else ""
        scale, add = ui.get("scale", 1), ui.get("add", 0)
        stored = "as shown" if scale == 1 and add == 0 else "shown" + (f" × {_number(1 / scale)}" if scale != 1 else "") + (f" {'+' if add > 0 else '-'} {_number(abs(add))}" if add else "")
        return f"{_number(low)} to {_number(high)}{unit}", "; ".join([stored, *extra])
    return "", "; ".join([_cell(row.get("encoding", "unknown")), *extra])


def _condition(item: dict[str, Any]) -> str:
    condition = item["condition"]
    if not condition:
        return ""
    if isinstance(condition, dict) and set(condition) == {"only_for"}:
        return ", ".join(condition["only_for"])
    if isinstance(condition, dict) and set(condition) == {"only_when"} and set(condition["only_when"]) == {"param", "values"}:
        return f"{condition['only_when']['param']} {' or '.join(condition['only_when']['values'])}"
    if isinstance(condition, dict):
        return "; ".join(f"{k.replace('_', ' ')}: {', '.join(map(str, v)) if isinstance(v, list) else v if not isinstance(v, dict) else ', '.join(f'{a} = {b}' for a, b in v.items())}" for k, v in condition.items())
    return str(condition)


def _table(rows: list[tuple[dict[str, Any], dict[str, Any]]], tables: dict[str, Any], base: int | None, wide: bool) -> list[str]:
    below: list[str] = []
    lines = [f"| {'Address' if base is not None else 'Byte'} | Bytes | Setting | On the screen | Stored | " + ("Only with | " if wide else "") + "Known |",
             "| --- | ---: | --- | --- | --- | " + ("--- | " if wide else "") + "--- |"]
    for row, item in rows:
        offset = item["address"]["offset"]
        if base is None:
            place = str(offset["numeric"])
        elif "numeric" in offset:
            place = format_address(base + offset["numeric"])
        elif "start_numeric" in offset:
            place = f"{format_address(base + offset['start_numeric'])} and {offset['count'] - 1} more, {offset['stride']} apart"
        else:
            place = ", ".join(format_address(base + address_value(part)) for part in offset["parts"])
        shown, stored = _shown(row, item, tables, below)
        status = "unknown" if item["source_claim"]["status"] == "unknown" and item["interpretation"]["status"] == "source_only" else KNOWN[item["interpretation"]["status"]]
        found = sorted({ref["finding"] for ref in item["evidence_refs"]})
        cells = [place, item["address"]["width_bytes"], row["field"], shown, stored, *([_condition(item)] if wide else []), status + (f" ({', '.join(found)})" if found else "")]
        lines.append("| " + " | ".join(map(_cell, cells)) + " |")
    return lines + [line for text in below for line in ("", text)]


def parameters_text(modules: dict[str, Any]) -> str:
    items = {item["id"]: item for item in normalized_definitions(modules)}
    tables = modules["enumerations"]["tables"]
    # Names the panel shows differently from the source: F-0060 for the lists, F-0026 and F-0034 for the arrows.
    panel = {entry["definition_ref"]: entry["values"] for entry in modules["assignments"]["assignments"]["target_list"]["panel_values"]["entries"] if entry.get("differs")}
    panel["assignment:PRESET"] = {"1": "MEMORY ▼", "2": "MEMORY ▲"}
    for key, item in items.items():
        item["panel"] = panel.get(key, {})
    groups: dict[tuple[str, str], list] = {}
    for row in definition_rows(modules):
        item = items[f"{row['domain']}:{row['family']}:{row['field']}" if row["family"] else f"{row['domain']}:{row['field']}"]
        groups.setdefault((row["domain"], row["family"]), []).append((row, item))

    def place(pair):
        offset = pair[1]["address"]["offset"]
        return offset.get("numeric", offset.get("start_numeric", address_value(offset["parts"][0]) if "parts" in offset else 0)), pair[0]["field"]
    for group in groups.values():
        group.sort(key=place)
    regions = {r["name"]: address_value(r["base"]) for r in modules["addresses"]["regions"]}
    temp, system = regions["TEMP"], regions["SYSTEM"]
    assignments, midi = modules["assignments"]["assignments"], modules["memory-midi"]["memory_midi"]
    blocks = modules["memory"]["memory"]["fx_blocks"]
    types = {code: v["name"] for code, v in modules["effects"]["fx_types"].items() if isinstance(v, dict) and "name" in v}
    families = {family: rows for (domain, family), rows in groups.items() if domain == "effect"}
    out = [NOTE, "# Parameters", "",
           "Every setting of the EX-4 that is mapped: where it is, what the screen shows and what is stored. [Common tasks](tasks.md) shows how to use it, and `canonical/ex4-spec.json` has the same for programs.", "",
           "- **Addresses** are four base-128 digits; add them with a carry at 128 ([addressing](addressing.md)). Those of a preset are given for the **current sound** at `30 00 00 00`. For memory U*n*, add *n* × `00 04 00 00`: U001 starts at `30 04 00 00`.",
           "- **More than one byte** is a number in half-bytes, the highest first: 120 is `07 08`. Always read or write all bytes of a setting.",
           "- **Known** says what the reading rests on. **compared**: read from a pedal, and it matched the screen or what the pedal sent, often at one or two values. **inferred**: follows from other evidence. **source**: from the mapping this began with, not compared here. **unknown**: what the byte does is not known. **wrong**: kept so that nobody uses it by mistake. Findings are in [index.yaml](../findings/index.yaml).", "",
           "Contents: [Preset](#preset) · [Memory MIDI](#memory-midi) · [Assignments](#assignments) · [System](#system) · [Effect types](#effect-types) · [Effects](#effects) · [Value lists](#value-lists)", "",
           "## Preset", "", "The effect blocks are under [Effects](#effects).", "", *_table(groups[("memory", "")], tables, temp, False), "",
           "## Memory MIDI", "", "Four sets of 13 bytes. Set 1 starts at `30 02 10 00`, set *n* at + 13 × (*n* - 1). A stored Bank, PC or CC number is one more than the pedal sends (F-0042).", "",
           *_table(groups[("memory-midi", "")], tables, None, False), "",
           "## Assignments", "", "Eight records of 22 bytes. Assignment 1 starts at `30 02 20 00`, the next ones `00 00 10 00` apart. The same record, with one byte for PREF before it, is in [System](#system). The 1380 places of TARGET are in `assignments.target_list` of the export.", "",
           *_table(groups[("assignment", "")], tables, None, True), "",
           "## System", "", "For all memories. The pedal keeps a change at once.", "", *_table(groups[("system", "")], tables, system, False), "",
           "## Effect types", "", "Each FX has two header bytes, the switch and the type, and a block of 355 bytes for the settings. The block has room for the settings of every effect, so they stay when the type changes. It is read in two parts, 243 and 112 bytes.", "",
           "| | Switch | Type | Settings |", "| --- | --- | --- | --- |"]
    for n in range(1, 5):
        header, params = (temp + address_value(blocks[f"FX{n}"][key]) for key in ("header", "params"))
        out.append(f"| FX{n} | `{format_address(header)}` | `{format_address(header + 1)}` | `{format_address(params)}` |")
    out += ["", "Type codes: " + ", ".join(f"`{code[2:]}` " + (f"[{name}](#{_anchor(name)})" if name in families else name) for code, name in types.items()), "",
            "## Effects", "", "**Byte** counts from the start of the FX's settings: byte 147 of FX1 is `30 00 30 00` + 147 = `" + format_address(temp + address_value(blocks["FX1"]["params"]) + 147) + "`."]
    for family in sorted(families):
        out += ["", f"### {family}", "", *_table(families[family], tables, None, any(item["condition"] for _, item in families[family]))]
    out += ["", "## Value lists"]
    for name in sorted(tables):
        out += ["", f"### {name}", "", ", ".join(f"{n} {v}" for n, v in _names(tables[name]["values"]))]
    return "\n".join(out) + "\n"


def layout_text(modules: dict[str, Any]) -> str:
    addresses, memory = modules["addresses"], modules["memory"]["memory"]
    layout, regions = addresses["memory"], addresses["regions"]
    names = {0: "Name", address_value("00 10 00"): "[Order of the blocks](routing.md) (CHAIN)", address_value("01 20 00"): "Foot volume", address_value("01 30 00"): "NS1", address_value("01 40 00"): "NS2",
             address_value("01 50 00"): "Unknown, and the second byte of the [layout code](routing.md)", address_value("01 60 00"): "Mixer, with the third byte of the layout code", address_value("01 70 00"): "Send/return",
             address_value("02 00 00"): "First byte of the layout code, places of NS1, NS2 and FV, and the master settings", address_value("02 10 00"): "[Memory MIDI](parameters.md#memory-midi), four sets of 13 bytes"}
    for n in range(1, 5):
        block = memory["fx_blocks"][f"FX{n}"]
        params = address_value(block["params"])
        names |= {address_value(block["header"]): f"FX{n}: switch and type", params: f"FX{n}: settings, bytes 0 to 242", params + 243: f"FX{n}: settings, bytes 243 to 354"}
    for n in range(8):
        names[address_value("02 20 00") + n * address_value("00 10 00")] = f"Assignment {n + 1}"
    base = address_value(layout["temporary_base"])
    out = [NOTE, "# Memory layout", "", "## The areas", "", "| From | What is there | Known |", "| --- | --- | --- |"]
    out += [f"| `{r['base']}`" + (f" to `{r['end']}`" if "end" in r else "") + f" | **{r['name']}**: {_cell(r['description'])} | {r['status']} |" for r in sorted(regions, key=lambda r: address_value(r["base"]))]
    out += ["", "## A preset", "",
            f"{len(layout['sparse_blocks'])} blocks, together {layout['preset_size_bytes']:,} bytes, with gaps between them. The current sound is at `{layout['temporary_base']}`, and the user memories follow it with the same layout:", "",
            "| Memory | Starts at |", "| --- | --- |", f"| Current sound | `{layout['temporary_base']}` |"]
    out += [f"| U{n:03d} | `{format_address(base + n * address_value('00 04 00 00'))}` |" for n in (1, 2, 31, 32, 128)]
    out += ["", "That is *n* × `00 04 00 00` after the current sound, with a carry at 128. The preset memories P001 to P128 were not found at such addresses; only the name of P001 answered, at `34 04 00 00` (F-0037).", "",
            "Read and write each block on its own. Do not read across a gap, and do not take a gap or an unnamed byte for unused.", "",
            "| Address in the current sound | Bytes | What it holds |", "| --- | ---: | --- |"]
    out += [f"| `{format_address(base + address_value(b['offset']))}` | {b['length']} | {names[address_value(b['offset'])]} |" for b in layout["sparse_blocks"]]
    return "\n".join(out + ["", "[parameters.md](parameters.md) has every setting in these blocks."]) + "\n"


NEEDS = (("look", "Look and read", "You need the pedal, its screen and [read.py](../examples/read.py). The computer writes nothing, so this is where to begin."),
         ("temporary", "Change the current sound", "The computer writes to the current sound. Loading a memory undoes it."),
         ("stored", "Save or write something the pedal keeps", "Back up first, and use a memory or setting you can put back. See [common tasks](../docs/tasks.md)."),
         ("more", "Another pedal, computer or firmware", "What one person with one pedal cannot answer."))


def questions_text() -> str:
    items = load_data(ROOT / "research" / "unknowns.yaml")["items"]
    out = [NOTE, "# Open questions", "", "What nobody knows yet about the EX-4, sorted by what it takes to find out. [Research](../docs/research.md) shows how to do it and what to write down. The data is in [unknowns.yaml](unknowns.yaml), and the findings in [index.yaml](../findings/index.yaml)."]
    for key, title, text in NEEDS:
        out += ["", f"## {title}", "", text]
        for item in items:
            if item["needs"] == key and "settled" not in item:
                out += ["", f"### {item['question']}", "", f"`{item['id']}` {item['known']}", "", *(f"- {step}" for step in item["next"])]
    settled = [item for item in items if "settled" in item]
    return "\n".join(out + ["", "## Settled", "", *(f"- **{item['question']}** {item['settled']['answer'].rstrip('.')} ({', '.join(item['settled']['by'])}, `{item['id']}`)." for item in settled)]) + "\n"


def pages(modules: dict[str, Any]) -> dict[str, str]:
    return {PAGES["parameters"]: parameters_text(modules), PAGES["layout"]: layout_text(modules), PAGES["questions"]: questions_text()}
