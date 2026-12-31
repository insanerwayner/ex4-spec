# Provenance

Who made what is in [ATTRIBUTION](../ATTRIBUTION.md). This page is about how the data keeps it apart.

| In the data | Meaning |
| --- | --- |
| `source_artifacts` | The revisions of `hungryjos/ex4-editor` that the data came from, and this repository |
| `field_origins` in `spec/provenance.yaml`, exported as `source_claim.origin` | Who first mapped a setting. A later correction does not change it |
| `source_status`, exported as `source_claim.status` | What the source says about itself. `confirmed` there is a claim of the source, not a finding |
| `interpretation` | How this repository reads the setting: `supported`, `observed`, `correlated`, `inferred`, `contradicted`, `disputed`, `unknown` or `source_only` |
| `superseded_claim` | What the source said, where it was corrected. It is kept, so that the correction can be followed |
| `attribution` of a finding | Which program or person made it |

- `804ca6c` was imported. `e609c63` and `102a7e0` were reviewed later. Do not write them as one source revision.
- When a new revision of the source is reviewed, its changes are claims of the source until a pedal shows them.
- Where source and finding disagree, both stay and the correction is written down. Nothing is resolved in silence.

## Names and lists of the manufacturer

The repository and the data from ex4-editor are MIT. Neither license can give rights in what the manufacturer owns.

- **The names of effects and settings, the value lists and the list of targets** stay. The owner judged that they are facts about the device, in the words anybody uses to talk about it (target list 2026-12-29, the rest 2026-12-31).
- **Never add** manuals, pages or tables copied from them, software, sounds, logos or artwork.
