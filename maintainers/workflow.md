# The maintainer's workflow

Two programs by the same maintainer use this repository. Neither is needed to use the reference.

- **AEX4** is an editor for the EX-4. It carries a checked copy of the export.
- **The verification workbench** tries things on a pedal and hands in findings ([intake](intake.md)).

What belongs here is knowledge of the device: addresses, settings, encodings, evidence, provenance, contradictions and unknowns, and the export made from them. What a program does with it, and when it may write to a pedal, belongs to that program.

## After a change

Change the YAML and run the commands in [CONTRIBUTING](../CONTRIBUTING.md#change-the-files). Validate before the export is generated.

With the repositories side by side, AEX4 finds the new export by itself:

```sh
cd ../aex4
PYTHONPATH=src python -m aex4 spec status
PYTHONPATH=src python -m aex4 spec validate
PYTHONPATH=src python -m aex4 spec diff
PYTHONPATH=src python -m unittest discover -s tests
```

Its acceptance tools take the export with `--spec ../ex4-spec/canonical/ex4-spec.json`. Run its compatibility and simulated acceptance tests before the new export is put to use, and keep a checked copy in AEX4 so that it works alone.

The workbench reads the export from the folder beside it. Its reports name the revision and SHA-256 they were made with.
