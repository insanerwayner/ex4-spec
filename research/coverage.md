# Coverage policy

Coverage counts unique definitions, not repeated occurrences across 128 memories. The total address space is not used as a denominator, so no overall completion percentage is claimed.

The generator computes the current counts from `spec/` and writes a deterministic report. The baseline expected values are:

| Measure | Baseline |
| --- | ---: |
| Unique mapped field definitions | 404 |
| Unique mapped offset values (normalized text) | 384 |
| Source-confirmed definitions | 360 |
| Source-assumed definitions | 40 |
| Source-unknown definitions | 4 |
| Effect families/type identities | 46 |
| Effect parameter definitions | 336 |
| TYPE selector families | 9 |
| Common enumeration tables | 9 |
| Common enumeration values | 178 |
| Findings | 20 |
| Directly observed or replicated findings | recorded per finding; not a field total |
| Persistent-write verification | 0 |
| Routing-write verification | 0 |

The field-level distinction between source-derived, directly observed, inferred, independently verified, unknown, and disputed is retained in the source modules and findings. A later release may add a field-level evidence join, but this baseline does not manufacture evidence for every definition.
