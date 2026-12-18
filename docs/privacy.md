# Privacy and release-history boundary

The tracked snapshot contains synthetic examples only. It intentionally excludes captures, preset/song names, session identifiers, private qualification ledgers, personal presets, credentials, private paths, and proprietary manuals.

The current private Git history is not rewritten. Its metadata and earlier snapshots remain part of the private development record and must not be treated as a reviewed public history. A public release should be created as a new repository from a reviewed snapshot; preserve this repository and its development history separately. Do not publish a clone of the current history.

Before a release, review both the snapshot and Git metadata. The current local audit records a personal commit email in the private history; this is a reason for the clean-snapshot recommendation, not a reason to rewrite history here.

An optional local deny-list may be created as `.privacy-denylist` (one literal or regular-expression marker per line); it is ignored by Git. The offline privacy test always scans tracked content and Git metadata separately and uses this file only when present.

The repository has no authority to remove or rewrite the private AEX4 history. The local AEX4 project was used only as read-only reference material for this consolidation.
