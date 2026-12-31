from __future__ import annotations

import json
import copy
import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))
sys.path.insert(1, str(ROOT / "maintainers"))

from common import (  # noqa: E402
    DuplicateKeyError,
    address_value,
    checksum,
    definition_reference_set,
    definition_rows,
    load_data,
    load_revision,
    normalized_definitions,
)
from validate import Draft202012Validator, validate_against_schema, validate_definitions, validate_draft_schema, validate_evidence  # noqa: E402


class OfflineSpecTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = {load_data(path)["kind"]: load_data(path) for path in sorted((ROOT / "spec").glob("*.yaml"))}

    def test_all_json_compatible_yaml_modules_parse(self):
        modules = [load_data(path) for path in sorted((ROOT / "spec").glob("*.yaml"))]
        self.assertGreaterEqual(len(modules), 13)
        self.assertTrue(all(module["schema_version"] == "1.0" for module in modules))

    def test_duplicate_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.yaml"
            path.write_text('{"a": 1, "a": 2}', encoding="utf-8")
            with self.assertRaises(DuplicateKeyError):
                load_data(path)

    def test_field_level_normalization_and_evidence_join(self):
        rows = definition_rows(self.modules)
        normalized = normalized_definitions(self.modules)
        self.assertEqual(len(normalized), len(rows))
        self.assertIn("memory:ROUTING DIVIDER CODE", definition_reference_set(self.modules))
        structure = next(row for row in normalized if row["id"] == "memory:STRUCTURE")
        self.assertEqual(structure["interpretation"]["status"], "contradicted")
        self.assertFalse(structure["interpretation"]["authoritative"])
        self.assertEqual(structure["interpretation"]["superseded_by"], "routing.layout_code")
        rate = next(row for row in normalized if row["id"] == "effect:TREMOLO:RATE")
        self.assertEqual(rate["evidence_refs"][0]["finding"], "F-0020")

    def test_special_values_carry_off_and_note_labels_outside_the_range(self):
        by_id = {item["id"]: item["encoding"] for item in json.loads((ROOT / "canonical" / "ex4-spec.json").read_text(encoding="utf-8"))["definitions"]}
        self.assertEqual(by_id["memory-midi:PC#"]["special_values"], {"0": "OFF"})
        chorus = by_id["effect:CHORUS:RATE"]["special_values"]
        self.assertEqual((len(chorus), chorus["101"], chorus["118"]), (18, "2/1", "1/32"))
        delay = by_id["effect:DELAY:TIME"]["special_values"]  # listed short to long
        self.assertEqual((delay["2001"], delay["2012"], delay["2018"]), ("1/32", "1/4D", "2/1"))
        step = by_id["effect:PHASER:STEP RATE"]
        self.assertEqual((step["raw_range"], step["special_values"]["0"], step["special_values"]["102"]), ([1, 101], "OFF", "2/1"))
        self.assertIsNone(by_id["effect:REVERB:LEVEL"]["special_values"])
        self.assertEqual((by_id["system:OUT LEVEL"]["nibbles"], by_id["system:OUT LEVEL"]["raw_range"]), (2, [1, 200]))

    def test_repeated_system_assignment_address_is_structured(self):
        field = self.modules["system"]["area"]["fields"]["SYSTEM-ASSIGN 1-8"]
        self.assertEqual(field["offset"], {
            "addressing": "base128",
            "start": "00 70 00",
            "count": 8,
            "stride": "00 10 00",
            "end": "01 60 00",
        })
        self.assertEqual(self.modules["effects"]["fx_params"]["_documentation"]["DELAY"]["only_for"], "only_for = DELAY types (TYPE) for which the parameter is shown on screen; from the parameter guide footnotes, corrected with what the pedal shows")
        normalized = next(row for row in normalized_definitions(self.modules) if row["id"] == "system:SYSTEM-ASSIGN 1-8")
        self.assertEqual(normalized["address"]["offset"]["representation"], "repeated-base128")
        repeated = normalized["address"]["offset"]
        self.assertEqual(repeated["count"], 8)
        self.assertEqual(repeated["stride"], "00 10 00")
        self.assertEqual(repeated["addressing"], "base128")
        self.assertEqual(repeated["calculated_end"], repeated["end"])
        self.assertEqual(repeated["calculated_end_numeric"], repeated["end_numeric"])

    def test_assignment_record_layout_follows_workbench_findings(self):
        fields = {row["field"]: row for row in definition_rows(self.modules) if row["domain"] == "assignment"}
        # F-0026: the mode offsets are swapped relative to the source mapping.
        self.assertEqual((fields["ASSIGN MODE"]["offset"], fields["MODE"]["offset"]), (1, 4))
        self.assertEqual(fields["ASSIGN MODE"]["superseded_claim"]["offset"], 4)
        self.assertEqual(fields["MODE"]["superseded_claim"]["offset"], 1)
        # F-0027: TARGET is the four-byte unit the pedal answers; PREF? is superseded by it.
        self.assertEqual((fields["TARGET"]["offset"], fields["TARGET"]["length"], fields["TARGET"]["ui"]["nibbles"]), (5, 4, 4))
        normalized = {row["id"]: row for row in normalized_definitions(self.modules)}
        self.assertFalse(normalized["assignment:PREF?"]["interpretation"]["authoritative"])
        self.assertEqual(normalized["assignment:PREF?"]["interpretation"]["superseded_by"], "assignment:TARGET")
        self.assertTrue(normalized["assignment:TARGET"]["interpretation"]["authoritative"])
        # Authoritative assignment fields must not overlap one another.
        spans = sorted((row["offset"], row["offset"] + row.get("length", 1), name) for name, row in fields.items()
                       if isinstance(row.get("offset"), int) and row.get("authoritative", True))
        for (_, end, left), (start, _, right) in zip(spans, spans[1:]):
            self.assertLessEqual(end, start, f"{left} overlaps {right}")

    def test_overlap_check_ignores_only_superseded_rows(self):
        errors = []
        validate_definitions(self.modules, errors)
        self.assertEqual(errors, [])
        broken = copy.deepcopy(self.modules)
        broken["assignments"]["assignments"]["fields"]["PREF?"].pop("authoritative")
        broken["assignments"]["assignments"]["fields"]["PREF?"].pop("interpretation_status")
        errors = []
        validate_definitions(broken, errors)
        self.assertTrue(any("PREF?" in item and "overlapping" in item for item in errors), errors)

    @unittest.skipIf(Draft202012Validator is None, "jsonschema is required for full Draft 2020-12 validation")
    def test_intake_schema_accepts_the_example_and_rejects_spec_owned_or_private_content(self):
        schema = load_data(ROOT / "maintainers" / "schema" / "intake.schema.json")
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        example = load_data(ROOT / "maintainers" / "examples" / "finding-submission.json")
        self.assertEqual([error.message for error in validator.iter_errors(example)], [])

        def rejected(mutate):
            candidate = copy.deepcopy(example)
            mutate(candidate)
            return list(validator.iter_errors(candidate))

        # Spec-owned judgements cannot be submitted.
        self.assertTrue(rejected(lambda c: c["evidence_axes"][0].update(persistent_write="verified")))
        self.assertTrue(rejected(lambda c: c["evidence_axes"][0].update(source_status="confirmed")))
        self.assertTrue(rejected(lambda c: c.update(finding_id="F-0099")))
        # Private or local material is rejected, including in free text.
        self.assertTrue(rejected(lambda c: c["limitations"].append("read via /home/someone/journal.jsonl")))
        self.assertTrue(rejected(lambda c: c["limitations"].append("port hw:3,0,0 was used")))
        self.assertTrue(rejected(lambda c: c.update(narrative="/abs/path.md")))
        self.assertTrue(rejected(lambda c: c["privacy"].update(raw_captures_included=True)))
        # Layers are not blurred, and an answered read needs its bytes.
        self.assertTrue(rejected(lambda c: c["statements"][0].pop("observations")))
        self.assertTrue(rejected(lambda c: c["statements"][2].pop("rests_on")))
        self.assertTrue(rejected(lambda c: c["observations"][0]["read"].pop("payload_hex")))
        # A withdrawal needs a reason; a submission needs observations.
        self.assertTrue(rejected(lambda c: c.update(status="withdrawn")))
        self.assertTrue(rejected(lambda c: c.update(observations=[])))
        withdrawn = {key: example[key] for key in ("kind", "intake_version", "submission_id", "title", "spec", "scope", "privacy")}
        withdrawn.update(status="withdrawn", withdrawn_reason="Panel text was paired with the wrong record.")
        self.assertEqual(list(validator.iter_errors(withdrawn)), [])
        # Ordinary field names containing a slash are not mistaken for paths.
        self.assertEqual(rejected(lambda c: c["limitations"].append("Applies to ON/OFF and A/B BALANCE fields.")), [])

    def test_repeated_offset_validation_rejects_wrong_count_or_end(self):
        schema = load_data(ROOT / "schema" / "spec.schema.json")
        bad = copy.deepcopy(self.modules["system"])
        bad["area"]["fields"]["SYSTEM-ASSIGN 1-8"]["offset"]["count"] = 7
        errors = []
        validate_definitions({"system": bad}, errors)
        self.assertTrue(any("end does not equal" in error for error in errors))
        errors = []
        bad["area"]["fields"]["SYSTEM-ASSIGN 1-8"]["offset"]["count"] = 8
        bad["area"]["fields"]["SYSTEM-ASSIGN 1-8"]["offset"]["stride"] = "00 11 00"
        validate_definitions({"system": bad}, errors)
        self.assertTrue(any("end does not equal" in error for error in errors))

    def test_full_schema_rejects_the_two_original_malformed_definitions(self):
        schema = load_data(ROOT / "schema" / "spec.schema.json")
        effects = copy.deepcopy(self.modules["effects"])
        effects["fx_params"]["DELAY"]["_only_for_doc"] = "metadata accidentally placed among fields"
        errors = []
        self.assertTrue(validate_draft_schema(effects, schema, "effects", errors))
        self.assertTrue(any("_only_for_doc" in error and "object" in error for error in errors))

        system = copy.deepcopy(self.modules["system"])
        system["area"]["fields"]["SYSTEM-ASSIGN 1-8"]["offset"] = "00 70 00 … 01 60 00"
        errors = []
        self.assertTrue(validate_draft_schema(system, schema, "system", errors))
        self.assertTrue(any("SYSTEM-ASSIGN 1-8.offset" in error and "valid" in error for error in errors))

    def test_address_arithmetic_and_checksum(self):
        self.assertEqual(address_value("30 00 00 00"), 0x30 * 128**3)
        self.assertEqual(address_value("00 7F 7F 7F") + 1, address_value("01 00 00 00"))
        rq1_body = [0x30, 0x02, 0x00, 0x06, 0, 0, 0, 0x02]
        dt1_body = [0x30, 0x02, 0x00, 0x06, 0x07, 0x04]
        self.assertEqual(checksum(rq1_body), 0x46)
        self.assertEqual(checksum(dt1_body), 0x3D)
        self.assertEqual((sum(rq1_body) + checksum(rq1_body)) % 128, 0)
        self.assertEqual((sum(dt1_body) + checksum(dt1_body)) % 128, 0)

    def test_synthetic_frame_examples_are_complete(self):
        example = load_data(ROOT / "examples" / "read-frame.json")
        for key in ("rq1", "dt1"):
            frame = [int(part, 16) for part in example[key]["frame"].split()]
            self.assertEqual(frame[0], 0xF0)
            self.assertEqual(frame[-1], 0xF7)
            self.assertTrue(all(byte < 0x80 for byte in frame[1:-1]))
        self.assertEqual(example["rq1"]["checksum"], "46")
        self.assertEqual(example["dt1"]["checksum"], "3D")

    def test_negative_schema_and_semantic_cases(self):
        schema = load_data(ROOT / "schema" / "normalized.schema.json")
        errors = []
        validate_against_schema({"kind": "wrong"}, schema, "bad", errors)
        self.assertTrue(errors)
        bad = {"effects": {"fx_params": {"X": {"A": {"offset": 0, "length": 1}, "B": {"offset": 0, "length": 1}}}}}
        errors = []
        validate_definitions({"effects": bad["effects"]}, errors)
        self.assertTrue(any("duplicate offset" in error for error in errors))

    def test_evidence_and_condition_references(self):
        errors = []
        validate_evidence(self.modules, errors)
        self.assertEqual(errors, [])
        self.assertEqual(load_data(ROOT / "research" / "unknowns.yaml")["items"][-1]["id"], "U-PERSIST-001")

    def test_width_follows_the_nibbles_and_the_label_the_evidence(self):
        by_id = {item["id"]: item for item in normalized_definitions(self.modules)}
        self.assertEqual({key: by_id[key]["address"]["width_bytes"] for key in ("memory:MASTER BPM", "memory-midi:PC#", "system:OUT LEVEL", "memory:CHAIN", "assignment:TARGET")},
                         {"memory:MASTER BPM": 2, "memory-midi:PC#": 2, "system:OUT LEVEL": 2, "memory:CHAIN": 16, "assignment:TARGET": 4})
        self.assertEqual({key: (by_id[key]["interpretation"]["status"], by_id[key]["interpretation"]["basis"])
                          for key in ("assignment:MODE", "effect:AC BASS:LEVEL", "memory:MIXER A LEVEL", "effect:BASS FLANGER:RATE")},
                         {"assignment:MODE": ("observed", "decision"), "effect:AC BASS:LEVEL": ("correlated", "evidence"),
                          "memory:MIXER A LEVEL": ("source_only", "source"), "effect:BASS FLANGER:RATE": ("source_only", "source")})

    def test_answered_questions_point_to_later_findings(self):
        import validate
        errors = []
        validate.validate_answers(errors)
        self.assertEqual(errors, [])
        broken = {"findings": [{"id": "F-0005", "remaining_unknowns": ["a"], "answered_later": [
            {"question": "a", "answered_by": ["F-0004"], "answer": "x"}]}, {"id": "F-0004"}]}
        with unittest.mock.patch.object(validate, "finding_data", return_value=broken), \
                unittest.mock.patch.object(validate, "load_data", return_value={"items": [{"id": "U-X-001", "settled": {"by": ["F-0009"], "answer": "x"}}]}):
            validate.validate_answers(errors)
        self.assertEqual(len(errors), 3)

    def test_every_message_in_the_documents_is_valid(self):
        found = {}
        for path in [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]:
            for text in re.findall(r"F0 41 10 01 06 14(?:[ \t]+[0-9A-F]{2}\b)+", path.read_text(encoding="utf-8")):
                data = bytes.fromhex(text)
                self.assertEqual((data[-1], data[6] in (0x11, 0x12)), (0xF7, True), f"{path.name}: {text}")
                body = data[7:-2]
                self.assertEqual(checksum(list(body)), data[-2], f"{path.name}: {text}")
                self.assertTrue(len(body) == 8 if data[6] == 0x11 else len(body) > 4, f"{path.name}: {text}")
                found.setdefault(path.name, []).append(data)
        self.assertGreater(len(found["tasks.md"]), 10)
        # A two-byte setting is always asked for and written whole.
        widths = {item["address"]["offset"].get("numeric"): item["address"]["width_bytes"] for item in normalized_definitions(self.modules) if item["domain"] == "memory"}
        tempo = [d for d in found["tasks.md"] if d[7:11] == bytes.fromhex("30 02 00 06")]
        self.assertEqual({d[14] if d[6] == 0x11 else len(d) - 13 for d in tempo}, {widths[address_value("02 00 06")]})

    def test_the_first_read_example(self):
        sys.path.insert(0, str(ROOT / "examples"))
        self.addCleanup(sys.path.remove, str(ROOT / "examples"))
        import first_read
        asked = first_read.request("30 00 00 00", 16)
        self.assertEqual(asked.hex(" ").upper(), "F0 41 10 01 06 14 11 30 00 00 00 00 00 00 10 40 F7")
        name = b"FIRST SOUND     "
        good = first_read.frame(0x12, bytes.fromhex("30 00 00 00") + name)
        self.assertEqual(first_read.answer(asked + good, "30 00 00 00", 16), name)
        for bad in (b"", asked, good[:-3] + bytes([good[-3] ^ 1]) + good[-2:], good[:-6] + good[-1:], first_read.frame(0x12, bytes.fromhex("30 04 00 00") + name)):
            with self.subTest(bad=bad.hex()), self.assertRaises(ValueError):
                first_read.answer(bad, "30 00 00 00", 16)

    def test_the_reading_example_shows_what_moved(self):
        sys.path.insert(0, str(ROOT / "examples"))
        self.addCleanup(sys.path.remove, str(ROOT / "examples"))
        import read
        self.assertEqual([read.add("30 00 31 73", n) for n in (0, 12, 13)], ["30 00 31 73", "30 00 31 7F", "30 00 32 00"])
        self.assertEqual(read.changes("10 00 60 7F", bytes([0, 1, 2]), bytes([0, 1, 2])), [])
        self.assertEqual(read.changes("10 00 60 7F", bytes([0, 1, 2]), bytes([0, 9, 2])), ["10 00 61 00  byte 1: 01 -> 09  (1 -> 9)"])

    def test_the_readings_to_compare_are_settings_of_that_width(self):
        page = (ROOT / "docs" / "research.md").read_text(encoding="utf-8")
        rows = re.findall(r"\| `([0-9A-F ]+)`, (\d+) bytes? \| `([0-9A-F ]+)`", page)
        self.assertEqual(len(rows), 5)
        parameters = (ROOT / "docs" / "parameters.md").read_text(encoding="utf-8")
        for address, width, expected in rows:
            with self.subTest(address=address):
                self.assertEqual(len(expected.split()), int(width))
                if address.startswith("30 02 20"):
                    self.assertIn(f"| {int(address[-2:], 16)} | {width} | ASSIGN MODE |", parameters)
                elif address.startswith("30"):
                    self.assertIn(f"| {address} | {width} |", parameters)

    def test_the_parameter_page_has_every_setting(self):
        page = (ROOT / "docs" / "parameters.md").read_text(encoding="utf-8")
        self.assertEqual(sum(bool(re.match(r"\| (?:[0-9]+|[0-9A-F]{2} [0-9A-F]{2} [^|]+) \| +[0-9]+ \|", line)) for line in page.splitlines()), len(definition_rows(self.modules)))
        self.assertIn("| 30 02 00 06 | 2 | MASTER BPM | 40 to 250 | as shown | compared (F-0010, F-0023, F-0039) |", page)
        titles = {re.sub(r"[^\w-]", "", line.lstrip("# ").lower().replace(" ", "-")) for line in page.splitlines() if line.startswith("#")}
        self.assertEqual({target for target in re.findall(r"\]\(#([^)]+)\)", page)} - titles, set())

    def test_every_setting_says_who_first_mapped_it(self):
        found = {d["id"]: d["source_claim"]["origin"] for d in normalized_definitions(self.modules)}
        self.assertEqual(found["effect:TREMOLO:DEPTH"], "hungryjos/ex4-editor 804ca6c")
        self.assertEqual(found["assignment:WAVE RATE"], "hungryjos/ex4-editor e609c63")
        self.assertEqual(sum(o.startswith("this repository") for o in found.values()), 11)       # the README and ATTRIBUTION rest on this
        import validate
        broken, errors = copy.deepcopy(self.modules), []
        broken["provenance"]["field_origins"]["exceptions"]["memory:NOT THERE"] = "x"
        validate.validate_origins(broken, errors)
        self.assertEqual(len(errors), 1)

    def test_the_example_for_agents_gives_the_address(self):
        code = re.search(r"```python\n(.*?)```", (ROOT / "AGENTS.md").read_text(encoding="utf-8"), re.S)[1]
        result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.stdout.strip(), "30 00 51 54", result.stderr)

    def test_a_python_environment_in_the_folder_is_not_checked(self):
        import validate
        with tempfile.TemporaryDirectory() as directory:
            for folder, extra in (("any-name", "pyvenv.cfg"), ("docs", "other.txt")):
                (Path(directory) / folder / "lib").mkdir(parents=True)
                (Path(directory) / folder / extra).write_text("", encoding="utf-8")
                (Path(directory) / folder / "lib" / "a.md").write_text("see /home/" + "someone/dump and [this](missing.md)", encoding="utf-8")
            with unittest.mock.patch.object(validate, "ROOT", Path(directory)):
                self.assertEqual([p.relative_to(directory).as_posix() for p in validate.project_files()], ["docs/lib/a.md", "docs/other.txt"])
                errors = []
                validate.validate_private_material(errors)
            self.assertEqual(len(errors), 1, errors)

    def example(self):
        sys.path.insert(0, str(ROOT / "examples"))
        self.addCleanup(sys.path.remove, str(ROOT / "examples"))
        import use_spec
        return use_spec, use_spec.load()

    def test_the_lookup_example_finds_every_setting_where_the_tables_have_it(self):
        use, spec = self.example()
        page = (ROOT / "docs" / "parameters.md").read_text(encoding="utf-8")
        for setting in spec["definitions"]:
            with self.subTest(setting["id"]):
                self.assertEqual([d["id"] for d in use.find(spec, setting["id"])], [setting["id"]])
                self.assertIn(setting["id"], use.describe(spec, setting))
                found = use.places(spec, setting)
                if setting["address"]["space"] in ("preset-relative", "system-relative"):
                    self.assertIn(f"| {next(iter(found.values()))}", page)
        by_id = {d["id"]: d for d in spec["definitions"]}
        self.assertEqual(use.places(spec, by_id["effect:TREMOLO:DEPTH"])["FX2"], "30 00 51 54")
        self.assertEqual(use.places(spec, by_id["assignment:SW"])["ASSIGN 7"], "30 03 00 00")
        self.assertEqual(use.places(spec, by_id["memory-midi:CH"])["MIDI set 2"], "30 02 10 0D")
        self.assertEqual(use.places(spec, by_id["system:SYSTEM-ASSIGN 1-8"])["system 8"], "10 01 60 00")
        self.assertEqual(use.places(spec, by_id["system:GLOBAL EQ SET1/2/3"])["system 2"], "10 00 40 00")

    def test_the_readme_shows_what_the_lookup_example_prints(self):
        shown = re.search(r"```console\n\$ python (\S+) (.*?)\n(.*?)```", (ROOT / "README.md").read_text(encoding="utf-8"), re.S)
        result = subprocess.run([sys.executable, shown[1], *shown[2].split()], cwd=ROOT, text=True, encoding="utf-8", capture_output=True)
        self.assertEqual(result.stdout, shown[3], result.stderr)

    def test_the_lookup_example_reads_values(self):
        use, spec = self.example()
        for words, data, meant in (("memory master bpm", "07 08", "120"), ("effect tremolo rate", "6D", "1/4"), ("effect tremolo depth", "32", "50"),
                                   ("effect tremolo depth", "7F", "127, outside the known range"), ("effect reverb type", "01", "HALL M"),
                                   ("effect ac reso tone", "28", "-10"), ("effect reverb time", "19", "2.5"), ("effect limiter ratio", "00", "1:1"),
                                   ("memory master key", "01", "Db (Bbm)"), ("memory mixer a/b balance", "19", "100:50"), ("memory mixer a/b balance", "32", "100:100"),
                                   ("memory mixer a/b balance", "4C", "48:100"), ("memory mixer spread", "06 04", "0:0"), ("memory mixer spread", "0B 0D", "0:89"),
                                   ("effect od/ds solo sw", "01", "ON"), ("memory name", "41 42" + " 20" * 14, "AB")):
            with self.subTest(words):
                setting, = use.find(spec, words)
                self.assertEqual(use.meaning(spec, setting, bytes.fromhex(data)), meant)
        with self.assertRaises(ValueError):
            use.meaning(spec, use.find(spec, "memory master bpm")[0], b"\x07")

    def test_a_path_of_somebodys_computer_is_refused(self):
        import validate
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "note.md").write_text("see /home/" + "someone/dump", encoding="utf-8")
            errors = []
            with unittest.mock.patch.object(validate, "ROOT", Path(directory)):
                validate.validate_private_material(errors)
            self.assertEqual(len(errors), 1, errors)

    def test_validation_command(self):
        result = subprocess.run([sys.executable, str(TOOLS / "validate.py")], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("full Draft 2020-12 validation", result.stdout)

    def test_fallback_validation_requires_explicit_opt_in(self):
        blocked = subprocess.run([sys.executable, "-S", str(TOOLS / "validate.py")], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(blocked.returncode, 2)
        allowed = subprocess.run([sys.executable, "-S", str(TOOLS / "validate.py"), "--allow-fallback"], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(allowed.returncode, 0, allowed.stdout + allowed.stderr)
        self.assertIn("fallback structural validation", allowed.stdout)

    def test_generation_is_deterministic_across_processes(self):
        first = subprocess.run([sys.executable, str(TOOLS / "generate.py"), "json"], cwd=ROOT, text=True, capture_output=True, check=True)
        second = subprocess.run([sys.executable, str(TOOLS / "generate.py"), "json"], cwd=ROOT, text=True, capture_output=True, check=True)
        self.assertEqual(first.stdout, second.stdout)
        data = json.loads(first.stdout)
        self.assertEqual(data["kind"], "developer-mapping")
        self.assertEqual(len(data["definitions"]), len(definition_rows(self.modules)))
        self.assertIn("evidence", data)
        self.assertEqual((data["artifact_version"], {"modules", "qualification_summary"} & set(data)), (2, set()))
        for module in self.modules:       # each file of spec/ once, under its kind
            if module != "provenance":
                self.assertEqual(data[module], self.modules[module])
        schema_errors = []
        validate_against_schema(data, load_data(ROOT / "schema" / "normalized.schema.json"), "generated", schema_errors)
        self.assertEqual(schema_errors, [])

    def test_revision_is_stored_dated_and_carried_by_the_export(self):
        revision = load_revision()
        self.assertRegex(revision, r"^\d{4}-\d{2}-\d{2}\.[1-9]\d*$")
        self.assertEqual(load_data(ROOT / "canonical" / "ex4-spec.json")["revision"], revision)
        for bad in ("s3", "2026-13-01.1", "2026-12-20.0", "2026-12-20", "2026-12-20.1\n2"):
            with tempfile.TemporaryDirectory() as directory:
                (Path(directory) / "REVISION").write_text(bad, encoding="utf-8")
                import common
                original = common.ROOT
                common.ROOT = Path(directory)
                try:
                    with self.assertRaises(ValueError):
                        common.load_revision()
                finally:
                    common.ROOT = original

    def test_a_changed_export_never_keeps_the_committed_revision(self):
        head = subprocess.run(["git", "show", "HEAD:canonical/ex4-spec.json"], cwd=ROOT, text=True, capture_output=True)
        if head.returncode != 0:
            self.skipTest("no committed export to compare with")
        committed = json.loads(head.stdout)
        current = load_data(ROOT / "canonical" / "ex4-spec.json")
        if committed == current:
            return
        self.assertNotEqual(committed["revision"], current["revision"],
                            "the export changed but REVISION was not bumped; edit REVISION and regenerate")
        pattern = re.compile(r"^(\d{4}-\d{2}-\d{2})\.(\d+)$")
        old, new = pattern.match(committed["revision"]), pattern.match(current["revision"])
        if old and new:
            self.assertGreater((new[1], int(new[2])), (old[1], int(old[2])), "REVISION must increase")

    def test_generation_check_command(self):
        result = subprocess.run([sys.executable, str(TOOLS / "generate.py"), "check"], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class IntakeToolTests(unittest.TestCase):
    """maintainers/intake.py reads one submission, applies no edit, and judges staleness per change."""

    def _check(self, mutate=None):
        import intake
        example = load_data(ROOT / "maintainers" / "examples" / "finding-submission.json")
        if mutate:
            mutate(example)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "candidate.finding.json"
            path.write_text(json.dumps(example), encoding="utf-8")
            return intake.check_submission(path)

    def test_the_example_is_valid_and_its_changes_are_already_applied(self):
        status, lines = self._check()
        text = "\n".join(lines)
        self.assertEqual(status, 0, text)
        self.assertIn("already_applied", text)

    def test_a_submission_with_no_proposed_changes_is_checked_not_crashed(self):
        def drop(c):
            c.pop("proposed_changes", None)
            for statement in c["statements"]:
                statement.pop("supports", None)

        status, lines = self._check(drop)
        text = "\n".join(lines)
        self.assertEqual(status, 0, text)
        self.assertIn("0 proposed changes", text)

    def test_a_change_whose_from_no_longer_matches_is_stale_not_invalid(self):
        status, lines = self._check(lambda c: c["proposed_changes"][0].update({"from": 7, "to": 3}))
        self.assertEqual(status, 2, "\n".join(lines))
        self.assertIn("STALE: C1", "\n".join(lines))

    def test_broken_cross_references_and_unknown_definitions_are_invalid(self):
        status, _ = self._check(lambda c: c["statements"][0].update(observations=["O99"]))
        self.assertEqual(status, 1)
        status, _ = self._check(lambda c: c["proposed_changes"][0].update(supports=["S99"]))
        self.assertEqual(status, 1)
        status, _ = self._check(lambda c: c["proposed_changes"][0].update(definition_ref="system:NO SUCH FIELD"))
        self.assertEqual(status, 1)

    def _transport(self, mutate=None):
        import intake
        example = load_data(ROOT / "maintainers" / "examples" / "transport-submission.json")
        if mutate:
            mutate(example)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "candidate.transport.json"
            path.write_text(json.dumps(example), encoding="utf-8")
            status, lines = intake.check_submission(path)
            return status, "\n".join(lines)

    def test_a_transport_submission_is_checked_by_its_own_contract(self):
        status, text = self._transport()
        self.assertEqual(status, 0, text)
        self.assertIn("12774 exchanges", text)
        self.assertIn("not excluded: The host", text)
        self.assertIn("client policy, not specification content", text)

    @unittest.skipIf(Draft202012Validator is None, "jsonschema is required for full Draft 2020-12 validation")
    def test_transport_submissions_keep_layers_policy_and_private_material_apart(self):
        for name, mutate in {
            "finding id": lambda c: c.update(finding_id="F-0099"),
            "field evidence": lambda c: c.update(evidence_axes=[]),
            "raw frame": lambda c: c["measurements"][0].update(frame_hex="F0 F7"),
            "port name": lambda c: c["limitations"].append("port hw:3,0,0 was used"),
            "local path": lambda c: c["limitations"].append("see /home/someone/run.json"),
            "cause without alternatives": lambda c: c["statements"][6].pop("alternatives"),
            "demonstrated without measurements": lambda c: c["statements"][0].pop("measurements"),
            "no limitations": lambda c: c.update(limitations=[]),
            "settings left out": lambda c: c["runs"][0].pop("settings"),
            "unexplained quantity": lambda c: c["measurements"][-1].update(quantity="other") or c["measurements"][-1].pop("condition"),
            "withdrawn without a reason": lambda c: c.update(status="withdrawn"),
        }.items():
            with self.subTest(name):
                self.assertEqual(self._transport(mutate)[0], 1)

    def test_transport_references_and_statistics_are_checked(self):
        for expected, mutate in {
            "unknown run R99": lambda c: c["measurements"][0].update(runs=["R99"]),
            "unknown measurement M99": lambda c: c["statements"][0].update(measurements=["M99"]),
            "out of order": lambda c: c["measurements"][0]["stats"].update(min=500),
            "unknown finding F-9999": lambda c: c.update(extends=["F-9999"]),
            "U-NONE-999 does not exist": lambda c: c.update(related_unknowns=["U-NONE-999"]),
            "protocol.no_such_entry": lambda c: c.update(concerns=["protocol.no_such_entry"]),
            "duplicate id R1": lambda c: c["runs"][1].update(id="R1"),
        }.items():
            with self.subTest(expected):
                status, text = self._transport(mutate)
                self.assertEqual(status, 1)
                self.assertIn(expected, text)

    def test_both_contracts_share_their_privacy_rules(self):
        field, transport = (load_data(ROOT / "maintainers" / "schema" / name) for name in ("intake.schema.json", "transport-intake.schema.json"))
        self.assertEqual(field["$defs"]["safe_text"], transport["$defs"]["safe_text"])
        self.assertEqual(field["properties"]["privacy"]["properties"], transport["properties"]["privacy"]["properties"])

    def test_the_checker_never_edits_the_specification(self):
        before = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
        self._check()
        after = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
        self.assertEqual(before, after)

    def test_the_ledger_is_valid_and_exported_with_the_findings(self):
        import intake
        self.assertEqual(intake.ledger_errors(), [])
        export = json.loads((ROOT / "canonical" / "ex4-spec.json").read_text(encoding="utf-8"))
        self.assertEqual(export["findings"]["intake"], load_data(ROOT / "maintainers" / "ledger.yaml"))
        self.assertEqual(export["findings"]["intake"]["entries"][0]["answered_in_revision"], "2026-12-20.1")

    def test_ledger_rules_reject_an_unanswerable_entry(self):
        import intake
        original = intake.load_data
        ledger = copy.deepcopy(load_data(ROOT / "maintainers" / "ledger.yaml"))
        entry = ledger["entries"][0]
        entry.update(disposition="deferred", findings=["F-9999"], definition_refs=["system:NO SUCH FIELD"])
        entry.pop("needs", None)
        intake.load_data = lambda path: ledger if path.name == "ledger.yaml" else original(path)
        try:
            errors = "\n".join(intake.ledger_errors())
        finally:
            intake.load_data = original
        self.assertIn("F-9999", errors)
        self.assertIn("NO SUCH FIELD", errors)
        self.assertIn("must say what is needed", errors)


if __name__ == "__main__":
    unittest.main()
