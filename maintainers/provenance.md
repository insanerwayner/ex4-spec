# Provenance classes

## Source timeline

| Layer | Identity | Meaning |
| --- | --- | --- |
| Original imported mapping | `hungryjos/ex4-editor` `804ca6c` | The upstream revision recorded by the AEX4 independence audit. |
| Later upstream revision reviewed | `hungryjos/ex4-editor` `e609c63`, reviewed 2026-12-21 | Selected `mapping.json` changes since `804ca6c` are recorded as source claims, with their own uncertainty text. It does not replace the imported revision and is not hardware evidence. |
| Local AEX4 mapping copy | semantic digest `7bf32279c504f4f00350eb2266bddefcaaf48a704fabaea4b588377a` | The normalized local record from which these modules were consolidated. |
| Later audit material | AEX4 revisions and findings, including F-0001–F-0020; the local record also cites later audit revision `c8b7381` | Local corrections, observations, and qualification summaries; the later citation is not substituted for the original imported revision. |

The earlier imported revision and later audited revisions must not be collapsed into one “source revision”. A source label such as `confirmed` is retained as a source claim only.

The consolidation uses these classes without silently resolving disagreements:

| Class | Where it appears here | Treatment |
| --- | --- | --- |
| Original manufacturer documentation already recorded | `documented` source notes and the Parameter Guide reading cited by AEX4 | Summarized, not redistributed as a manual |
| Upstream-derived mapping information | `spec/*.yaml` `provenance` and `source_status` | Preserved with attribution and not promoted to independent verification |
| Independently discovered AEX4 findings | `findings/index.yaml`; each finding names who made it | Stable finding IDs, scope, method, limitations, and verification axes |
| Verification-workbench findings | `findings/index.yaml`; each finding names who made it | Hardware evidence from an independent client, one pedal, firmware 1.02 0065; attributed separately from AEX4 and not an upstream source revision |
| Independently verified upstream information | Finding F-0015's local replication of the three-byte code | Marked as local evidence with its original scope |
| Corrected interpretations | `findings/contradictions.md` | Original source labels remain visible; correction is explicit |
| Previously identified contradictions | F-0001/F-0015 and CHAIN/PLACE limits | Never silently merged |
| Existing hypotheses | `research/unknowns.yaml` and finding classifications | Recorded as open; no experiment is started here |
| Known unknowns | `research/unknowns.yaml` | First-class records, not reserved bytes or empty table cells |

Interpretation status is a separate axis from source status and evidence. The normalized export uses `supported`, `observed`, `correlated`, `inferred`, `contradicted`, `disputed`, and `unknown`; a contradicted definition is retained for provenance but marked non-authoritative.

## Names and lists of the manufacturer

The repository is MIT since 2026-12-29, and so is the upstream data in it. Neither license can give rights in what the manufacturer owns.

- **The list of assignment targets** stays. The owner judged on 2026-12-29 that it lists facts about the device: its order is the number that the pedal stores.
- **Names of effects and settings, and the value lists,** are used to say which setting is meant. Look over them once more before a public release; `redistribution` in `spec/provenance.yaml` still marks this as open.
- **Never add** manuals, pages or tables copied from them, software, sounds, logos or artwork.

This classification describes the existing record. It is not a new confidence judgment and does not authorize hardware access or writes.
