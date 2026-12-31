# How things are known here

The repository began on 2026-12-18 with the map of [ex4-editor](https://github.com/hungryjos/ex4-editor) and the first tests of it. This page explains the words it uses.

## Who tested

Each finding names who made it. Behind these names is one person:

| Name | What it is |
| --- | --- |
| **AEX4** | An editor for the EX-4, by the maintainer of this repository |
| **Verification workbench** | A second program by the same maintainer, for trying one thing at a time |
| **The operator** | The person at the pedal, who changed settings and typed what the screen showed |

"Independent" in a finding means that a separate program did it, or that it did not rest on ex4-editor. **Every test so far was made on the same pedal, by the same person.** That is why a reading from another pedal is worth so much ([research](research.md#is-your-pedal-like-ours)).

That says who tested, not whose idea it was. Some of what was tested was first found or claimed by ex4-editor or by a project for another BOSS model, and some was found here. [Attribution](../ATTRIBUTION.md) and `source_claim.origin` in the export tell them apart.

## How sure a finding is

| Word | Meaning |
| --- | --- |
| observed | Seen, in the scope the finding gives |
| replicated | Seen again in another test |
| inferred | Follows from what was seen, but was not seen itself |
| hypothesis | A guess that fits |
| disputed | Something seen speaks against it |

## What is kept apart

A setting can be known in one way and unknown in another, so these are separate questions:

- the address, and whether the pedal answers a read there,
- how the value is stored, and whether it matched the screen,
- how far the value goes at both ends,
- whether a write to the current sound works, and whether it could be put back,
- whether a write to a stored memory stays, and
- how it sounds.

`findings/index.yaml` answers them for each finding under `verification`, and `findings/evidence.yaml` for single settings. A change made on the panel never counts as a write by a program. What the source says about itself, such as "confirmed", stays beside all this and is not evidence.

## What is not published

Addresses, sizes, counts and single values are given. Whole recordings, preset names, serial numbers and pages of the manual are not ([privacy](../maintainers/privacy.md)).
