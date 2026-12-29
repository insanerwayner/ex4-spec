<!-- Made by tools/generate.py docs. Change the data, not this page. -->
# Open questions

What is not known about the EX-4, from [unknowns.yaml](unknowns.yaml). A finding settles a question; findings are in [index.yaml](../findings/index.yaml). An unknown byte is not a reserved byte.

## GEAR SUITE

**U-GEAR-001** Region 40-43 entry structure, identities, links, favorite state, browse/recall/save semantics.
- Next: Existing A6 offline investigation proposal; no transmissions.

## MEMORY MIDI

**U-MIDI-001** When Bank Select is transmitted without PC/CC and what PC OFF means; several active sets in one memory; whether Bank 128 is accepted (the panel shows the stored number and the pedal sends one less, F-0042). *See F-0007, F-0042.*
- Next: Existing U006 observation and U003 comparison; no new listening.

## MIDI settings and recall

**U-MIDI-002** Whether the memory select command at 7F 00 01 00 reaches the preset memories (F-0062); whether a DT1 to region 20 changes the program map; receive channel values other than 01; SYNC, TX CH = RX CH and the controller numbers of the MIDI block against the panel (F-0049). *See F-0037, F-0049, F-0062.*
- Next: Read 10 00 60 00 to 0A beside the panel at two or more settings of each item; writes need separate approval.

**U-RECALL-001** On which condition loading a memory replaces MODE and TARGET of a MANUAL assignment with the values of its PRESET index. It did so for U125 A5 and A6 (F-0047); SYSTEM PREF is a candidate. *See F-0034, F-0044, F-0047.*
- Next: Load U125 with SYSTEM PREF of A5 or A6 set to MEMORY on the panel and compare; no host write.

## Algorithm-specific uncertainties

**U-ALG-001** General applicability of fields when a TYPE selector changes. The guide's conditions are recorded (F-0051) but not compared with the panel. Changing the effect of a slot that was off, with its whole parameter block, worked in the temporary sound (F-0053); of a slot that is on, a host write is untested; an assignment that changed it left all settings in place (F-0061). *See F-0009, F-0012, F-0051, F-0053, F-0061.*
- Next: Existing R6 algorithm walk and disabled-slot replacement study.

## Incomplete enumerations

**U-ENUM-001** Algorithm-dependent COMPRESSOR parameter lists and unverified parameter values. SUSTAIN and THRESHOLD exchange places for X-BASS according to the guide (F-0051). *See F-0012, F-0051.*
- Next: Existing algorithm enumeration walk proposal.

**U-ENUM-002** Assignment PRESET labels MEMORY É and MEMORY Ç (indices 1 and 2) look like text artefacts of the panel's ▲ and ▼ glyphs; the panel showed ▲ at index 2 (F-0026) and ▼, as MEMORY (down), at index 1 (F-0034), so both are paired and the printed labels are kept as the source prints them. *See F-0026, F-0034.*
- Next: None open beyond deciding whether the definition should print the panel text.

## Persistence

**U-PERSIST-001** Stored-memory writes of whole preset blocks persisted across a recall and a power cycle and were reversed (F-0038). U001-U008 were written, and routing only as complete copies (F-0041). Unknown: partial-block writes, writes past U008, composed routing, SYSTEM, writing the memory while a stored change is pending, and other firmware. A second client replaced and restored U005 (F-0050). *See F-0010, F-0011, F-0038, F-0050.*
- Next: Existing deployment gates and recovery plan.

## Protocol research questions

**U-PROTO-001** Late traffic, exact timing bounds, and bulk-load recovery semantics: one session shows no byte after a complete reply and millisecond replies (F-0028), and a reply requested soon after another is held back in step with the previous reply's size (F-0035), but the cause of that hold, the maximum reply gap, behaviour while the pedal is busy, and the effect of host, controller, firmware and request size are unknown, and USB outages (F-0029) are not explained. *See F-0019, F-0028, F-0029, F-0031, F-0035.*
- Next: Existing timing and synchronization records; this baseline conducts no timing work.

**U-PROTO-002** Which pedal settings produce the RQ1 echo: with MIDI IN THRU and USB IN THRU off none was seen, and with USB IN THRU set to USB OUT it came before every reply (F-0030, setting values operator-stated); the effect of MIDI IN THRU, of the MIDI OUT and MIDI&USB options, and whether malformed input is also passed through are untested; a DT1 write was echoed exactly too with USB IN THRU on (F-0032); through a USB MIDI router several reads then ended on duplicate or trailing replies, with the echo present while USB IN THRU was on and absent once it was off, before the path ran clean, and the cause is not established (F-0034). *See F-0030, F-0032, F-0034.*
- Next: None; a client must accept a reply with or without a preceding echo.

**U-PROTO-003** Whether the EX-4 answers a universal Identity Request (F0 7E 7F 06 01 F7). No record shows one being sent; AEX4 identifies a pedal behind a router by a validated RQ1 reply instead. *See F-0031.*

## Suspected parameter relationships

**U-REL-001** Utility PLACE and CHAIN ordering rule, including shared placement and initialization, and whether PLACE is after the named block in the sound (F-0045). Upstream states since 102a7e0 that the pedal rebuilds CHAIN in an order of its own when a PLACE byte is written, so that CHAIN has to be written last, and that OUTPUT is the very end of the chain; a source claim, not tested here. *See F-0005, F-0016, F-0018, F-0045.*
- Next: Existing R3 candidate; use captured links and do not generalize.

**U-REL-002** The effect in an FX decides the TARGET and MODE of its TRIGGER preset, and the temporary record follows a change of effect (F-0057). Open: whether a stored or SYSTEM record does, and what the pedal does on loading a record that does not fit the effect. *See F-0044, F-0047, F-0054, F-0057.*
- Next: Read the record after loading a memory saved with another effect's TRIGGER target; needs separate approval.

**U-REL-003** How an assignment that is switched on starts after a memory is loaded: a TOGGLE that starts at MIN acts at the first press (F-0059). One that started at MAX probably did not (F-0061, inferred). Open: a stored value that is neither MIN nor MAX, CC sources, and continuous sources. *See F-0059, F-0061.*
- Next: The same presses with a parameter target and a CC source in a saved memory; read only.

## Unexplained bytes

**U-BYTE-001** SYSTEM bytes 10 00 60 04 and 05 hold the two THRU settings (F-0049); which is MIDI IN THRU and which is USB IN THRU rests on the order in the Parameter Guide. *See F-0008, F-0049.*
- Next: Set the two THRU settings to different values on the panel and read both bytes; no write.

**U-BYTE-002** Assignment mode offsets are observed on slots A1, A4, A7 and A8; A2, A3, A5 and A6 and an isolating panel change in a SYSTEM record are untested, and the MODE byte is populated in PRESET records by inference. *See F-0026.*
- Next: Repeat the ASSIGN MODE and MODE transitions on A2, A3, A5 and A6 with PREF=MEMORY and SW=OFF; no write.

**U-BYTE-003** Assignment record bytes 17-19 are unmapped and were constant across 1,024 recorded records (F-0006). Bytes 20 and 21 are WAVE FORM and WAVE RATE, seen on the panel at two values each with SOURCE = WAVE PEDAL (F-0039). Untested: the other note values, whether 20 and 21 matter with another SOURCE, and the matching bytes of a SYSTEM-ASSIGN record. *See F-0006, F-0039.*
- Next: Proposed, not performed or authorized: read-only; change each remaining assignment setting on the panel and read record offsets 17-19 after each step.

## Unknown addresses

**U-ADDR-001** Meaning of unidentified regions 40-43; what 7F 00 00 01 changes besides the memory select command, and whether it returns to 0 after a disconnect or power cycle (F-0062). What the pedal reports at 7F 00 00 02 (F-0065). *See F-0019, F-0062, F-0065.*
- Next: Attachment review in AEX4; no new procedure here.

**U-ADDR-002** Assignment TARGET: offsets 05-08 are now defined as one four-nibble unit equal to the position in the Parameter Guide's TARGET list (F-0027), with the width a specification choice because the leading byte cannot be set by any of the 1380 entries; neighbouring entries with equal ranges (the ranges the pedal sets fit the whole of FX1, F-0055), any dependence on firmware, and SYSTEM-ASSIGN panel labels for parts 2-4, 7 and 8 are unobserved. *See F-0024, F-0025, F-0027, F-0055.*
- Next: Further operator-paired targets inside effect parameter runs; no write.

**U-ADDR-003** Assignment MIN and MAX: paired with the panel for each kind of value, note divisions included (F-0056). An FX TYPE target changes only the effect code (F-0061). Open: whether it switches on an FX that is off, and what an assignment does whose target belongs to the effect that left. *See F-0027, F-0039, F-0043, F-0055, F-0056, F-0061.*
- Next: Repeat the presses with the FX off and no other switch touched; read only.

## Unknown bit fields

**U-BIT-001** The semantic decomposition of the three routing-code bytes beyond the supported layout fit. *See F-0015.*
- Next: Existing routing-layout walk only; routing writes remain blocked.

## Unknown firmware differences

**U-FW-001** Differences between firmware versions. All findings are from one pedal with 1.02 0065. No message that returns the version is known. *See F-0014, F-0015, F-0020.*

## Unresolved routing behavior

**U-ROUTE-001** General CHAIN order, node 8 on the panel (inferred to be S/R, F-0052), utility identity in all positions, and audio behavior. One new order per structure was accepted and shown (F-0045). *See F-0003, F-0016, F-0018, F-0045, F-0052.*
- Next: Existing R3 and routing-layout-walk records; no new experiment.

## Unverified encodings

**U-ENC-001** Memory extent: MIN above MAX, a memory outside the extent, and whether a written extent survives a power cycle (writes, wrapping and 128 = P001 settled by F-0064; 129-254 inferred from both ends). *See F-0013, F-0014, F-0021, F-0064.*
- Next: Existing A1 extent experiment record; changed extent would require separate approval.

**U-ENC-003** MIXER A/B BALANCE display between the sampled stored values (the knee at 50 is now paired at 49 and 51, F-0022) and MIXER SPREAD display between 0 and 100. Upstream marks both fields confirmed on the pedal since 102a7e0, and still describes the balance as (100-value):value, which F-0022 contradicts. *See F-0022, F-0023.*
- Next: Additional operator panel/read pairs; no write.

**U-ENC-004** Inside an assignment OD/DS DRIVE, DELAY LEVEL and MASTER MEM LEVEL go down to 0 and DELAY ANALOG TIME to 12 (F-0058), where the fields are given as starting at 1. Whether the parameters themselves reach these ends is not known. Upstream gives ANALOG TIME a minimum of 12 ms since 102a7e0, after a test on the pedal; the source range follows it. *See F-0055, F-0058.*
- Next: Turn each parameter to its lowest value on its own screen and read it; no write.

**U-ENC-005** The panel names MASTER KEY 1 Db (Bbm), where the source has C# (A#m) (F-0060). The other eleven names agree. Whether KEY's own screen uses the panel's name too, and the units of the frequency lists, are not established. Upstream marks its own names, C# (A#m) included, confirmed on the pedal since 102a7e0. *See F-0060.*
- Next: Read KEY's own screen while it holds 1, and one frequency below and one above 1 kHz; no write.

## Unverified write behavior

**U-WRITE-001** Stored-memory, SYSTEM, routing, GEAR SUITE, attachment, and bulk-load writes. Bounded cases were accepted since: stored memories (F-0038, F-0050), routing copies (F-0041, F-0045), one SYSTEM ASSIGN record (F-0046), the number of the loaded memory, 7F 00 00 01 and the memory select command (F-0062), MEM EXTENT MIN and MAX (F-0064). *See F-0008, F-0015, F-0019, F-0038, F-0041, F-0045, F-0046, F-0050, F-0062, F-0064.*
- Next: AEX4 maintains separate gates; none are authorized by this repository.

## Settled

- **U-CON-001** Single-byte STRUCTURE selector versus three-byte divider/mixer code. The three-byte code. The single-byte reading stays recorded as contradicted (F-0015, F-0041, F-0052).
- **U-ENC-002** Wire width of nib2 definitions: thirteen declared one byte, although every nib2 field that was read answered as two. The export takes the width from the number of nibbles. Where another field follows it starts two bytes later, also after the fields that were not read (F-0021, F-0023, F-0036).
