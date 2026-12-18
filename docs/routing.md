# Routing and STRUCTURE

The original single-byte interpretation of `02 00 00` as a five-value layout selector was contradicted by Stage 3F. Existing AEX4 findings F-0015 through F-0018 support a three-byte code involving `02 00 00`, `01 50 03`, and `01 60 00`, correlated with five displayed layouts. The fit is supported by the recorded Parameter Guide reading but was not audibly or electrically verified.

The routing code, CHAIN order, utility placement, and branch nodes are therefore inspection data only. Routing writes remain blocked. See `spec/routing.yaml` and [contradictions.md](../research/contradictions.md).
