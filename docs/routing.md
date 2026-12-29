# Routing and STRUCTURE

The original single-byte interpretation of `02 00 00` as a five-value layout selector was contradicted by Stage 3F and is retained only as a superseded source claim. Existing AEX4 findings F-0015 through F-0018 support a three-byte code involving `02 00 00`, `01 50 03`, and `01 60 00`, correlated with five displayed layouts. The fit is supported by the recorded Parameter Guide reading but was not audibly or electrically verified.

CHAIN is best represented as an observed successor list with branch markers in the tested scope. Utility PLACE values are correlated with chain changes but have counterexamples and initialization effects. Node 8 is S/R by inference: a utility that directly follows it stores PLACE = SEND/RETURN in 223 of 224 cases (F-0052). Nodes 9–B are scoped candidates rather than universal identities. In SERIAL1 the panel follows the PLACE bytes, not the chain (F-0045).

## What each structure does

From the Parameter Guide; not checked by ear or at the jacks.

| Structure | Inputs | Outputs | Divider and mixer | NS2 | Code |
| --- | --- | --- | --- | --- | --- |
| SERIAL1 | shared | shared | no | no | 0 0 0 |
| SERIAL2 | separate | separate | yes | yes | 1 1 1 |
| PARALLEL1 | shared | shared | yes | yes | 1 0 0 |
| PARALLEL2 | shared | separate | yes | yes | 1 0 1 |
| PARALLEL3 | separate | shared | yes | yes | 1 1 0 |

The second code byte is 1 where the inputs are separate and the third where the outputs are (inferred, F-0052). The guide does not say which of paths A and B is L and which is R. With S/R MODE at SEND/RETURN the R jacks carry the send and return, so both paths share the L jacks.

## Writes

Complete copies of a memory's routing, and copies with the blocks in a new order, were accepted in stored memories (F-0041, F-0045, F-0050). Composed, partial or inconsistent routing is untested. Routing writes remain blocked by this specification. See `spec/routing.yaml`, [open questions](../research/open-questions.md) and [corrected readings](../findings/contradictions.md).
