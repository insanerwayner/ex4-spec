# Provenance classes

The consolidation uses these classes without silently resolving disagreements:

| Class | Where it appears here | Treatment |
| --- | --- | --- |
| Original manufacturer documentation already recorded | `documented` source notes and the Parameter Guide reading cited by AEX4 | Summarized, not redistributed as a manual |
| Upstream-derived mapping information | `spec/*.yaml` `provenance` and `source_status` | Preserved with attribution and not promoted to independent verification |
| Independently discovered AEX4 findings | `findings/index.yaml` | Stable finding IDs, scope, method, limitations, and verification axes |
| Independently verified upstream information | Finding F-0015's local replication of the three-byte code | Marked as local evidence with its original scope |
| Corrected interpretations | `findings/contradictions.md` and `research/contradictions.md` | Original source labels remain visible; correction is explicit |
| Previously identified contradictions | F-0001/F-0015 and CHAIN/PLACE limits | Never silently merged |
| Existing hypotheses | `research/unknowns.yaml` and finding classifications | Recorded as open; no experiment is started here |
| Known unknowns | `research/unknowns.yaml` | First-class records, not reserved bytes or empty table cells |

This classification describes the existing record. It is not a new confidence judgment and does not authorize hardware access or writes.
