# Bulk dump

Existing AEX4 records document a native bulk capture with 128 complete stored memories and sparse DT1 records. Private streams and exact capture files are intentionally excluded. A consumer should validate every frame, retain ordering and raw bytes, preserve duplicate frames, and reject conflicting overlaps.

This baseline does not define a safe bulk-load procedure. It must never be interpreted as permission to replay a dump.
