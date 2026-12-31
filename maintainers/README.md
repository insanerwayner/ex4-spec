# For maintainers

How this repository is run. You do not need any of it to use the reference.

| | |
| --- | --- |
| [workflow.md](workflow.md) | The steps after a change, and the two programs that use this repository |
| [intake.md](intake.md) | How a program that tests a pedal hands in findings, and what happens with them |
| [ledger.yaml](ledger.yaml) | What was handed in and what became of it; exported as `findings.intake` |
| `intake.py` | Checks what is handed in: `python maintainers/intake.py check FILE` |
| `schema/`, `examples/` | The formats for that, with an example of each |
| [provenance.md](provenance.md) | Where the material comes from, and what may be published |
| [privacy.md](privacy.md) | What must stay out, and how to make a public release |
| [validation.md](validation.md) | What the checks cover |
