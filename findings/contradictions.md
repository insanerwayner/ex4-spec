# Contradictions and corrected interpretations

## STRUCTURE

The source mapping labeled `02 00 00` as a confirmed five-value `STRUCTURE` selector. Stage 3F showed that selecting PARALLEL1 left this byte unchanged while eleven other bytes changed. The original single-byte interpretation was therefore contradicted and routing writes were blocked.

F-0015 later recorded an existing layout walk in which five displayed layouts correlated with a three-byte code: `02 00 00`, `01 50 03`, and `01 60 00`. The local AEX4 record also notes that an upstream audit independently arrived at the same three-byte code. This is a replication of the code, not a reversal of the earlier evidence: the single-byte selector interpretation remains incorrect, while the broader divider/mixer reading is supported but not audibly verified.

## CHAIN and utility placement

The upstream successor-list reading is consistent with corpus permutations and selected on-pedal arrangements, but a single successor cycle does not by itself explain branches. F-0016 adds observed branch markers; F-0018 shows that identical layout and PLACE values can accompany different CHAIN orders. The general placement rule is not resolved.

## Confidence versus source labels

The source mapping's `confirmed`, `assumed`, and `unknown` labels are preserved as `source_status`. They are not overwritten by `observed`, `replicated`, `disputed`, or `unknown` finding classifications. This prevents a corrected independent interpretation from silently rewriting source provenance.
