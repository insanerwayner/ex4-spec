# Privacy

**What stays out of the files:** recordings of whole memories, the names of presets and songs, serial numbers, credentials, paths on somebody's computer, the numbers of its MIDI ports, session records, and the manuals of the manufacturer.

`tools/validate.py` looks for paths, port numbers and recordings in all files. Words of your own, such as preset names, go into `.privacy-denylist`, one word or regular expression on each line. Git ignores that file, and the check uses it when it is there.

**The history.** The owner's name and commit email may be public (decided on 2026-12-31). The check above sees only the files as they are now, so look through the older commits before the history is published, or publish a new repository that starts from the current files.
