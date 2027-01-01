<!-- Made by tools/generate.py docs. Change the data, not this page. -->
# Open questions

What nobody knows yet about the EX-4, sorted by what it takes to find out. [Research](../docs/research.md) shows how to do it and what to write down. The data is in [unknowns.yaml](unknowns.yaml), and the findings in [index.yaml](../findings/index.yaml).

## Look and read

You need the pedal, its screen and [read.py](../examples/read.py). The computer writes nothing, so this is where to begin.

### What does the pedal report at 7F 00 00 02, and what else does 7F 00 00 01 change?

`U-ADDR-001` With 7F 00 00 01 at 1 the pedal obeys the memory select command (F-0062). It then sent 02 at 7F 00 00 02 once, unasked (F-0065). With it at 0, one read of 7F 00 00 02 got no answer (F-0080). On another BOSS model that address is the running mode, and 02 a tuner; the EX-4 has no tuner that is visible or advertised (operator statement, 2026-12-31), so that meaning does not carry over. It also reports each new value of a setting that is moving, most likely by a WAVE PEDAL assignment (F-0072); whether it does so for a knob is open. Whether the 1 goes back to 0 after unplugging or switching off is open too.

- With 7F 00 00 01 at 1, read one byte at 7F 00 00 02 with the pedal on its play screen, in a menu, while an effect is edited and on the CHAIN screen. Set the first byte back to 0 afterwards.
- Read 7F 00 00 01 after a program that set it to 1 has ended, after unplugging, and after switching off and on.

### Does each byte of the layout code have a meaning of its own, and what are the two bytes beside it?

`U-BIT-001` The three bytes together give the structure (F-0015). The second seems to say that the inputs are separate, and the third that the outputs are (F-0052). The byte at 01 50 00 and the one at 01 50 02 are 01 in nearly every preset and 00 in a few, and are not part of the code (F-0071). What they mean, and what changes them, is unknown.

- Choose each of the five structures on the pedal, and read the four bytes from 30 01 50 00 after each.
- Listen at each input and output, one at a time, and compare what is shared and what is separate with the table in docs/routing.md.

### Does the pedal hide the settings that the guide limits to one type, voice or mode?

`U-ALG-001` It does for the COMPRESSOR (F-0068). The other conditions of the guide are recorded (F-0051) and not compared with the pedal. An assignment that changes the effect leaves all settings in place (F-0061). A host changed the type in an FX that was off (F-0053), and once in one that was on (F-0074).

- For PITCH SHIFT, HARMONIST, FEEDBACKER and HUMANIZER, change the voice or mode on the pedal and write down which settings appear and disappear.

### What do the numbers in CHAIN stand for in every structure?

`U-ROUTE-001` Byte n names the block after block n. 1 to 7 are FX1 to FX4, NS1, NS2 and FV. 9 to 11 are where the path splits and joins: read while blocks were moved in one structure (F-0016), and one new order written in each of the five showed on the screen as intended (F-0045). 8 is S/R: with S/R MODE at SEND/RETURN it moved in CHAIN as S/R did on the screen, once, in PARALLEL1 (F-0078).

- In PARALLEL1, PARALLEL2 and PARALLEL3, move one effect past the points where the path splits and joins, and read CHAIN after each step.
- With S/R MODE at SEND/RETURN, move S/R into the shared part and to the other path, and do the same in the other structures.

### Which settings make the pedal send a request back?

`U-PROTO-002` With both THRU settings off nothing came back; with USB IN THRU at USB OUT every request did (F-0030), and writes too (F-0032). With both at MIDI&USB there is one early record of it, never repeated (F-0030). MIDI OUT was not looked at. Through a USB MIDI router some readings then ended in double answers, for a reason that was not found (F-0034). Over a wireless connection with a router requests came back with both THRU settings off, so the pedal is not the only thing that can do it (F-0079).

- Connect the pedal directly, so that no other device can send the request back. Go through the choices of MIDI IN THRU and USB IN THRU one at a time, and note whether the request comes back. The two bytes from 10 00 60 04 say how they are set (F-0067).

### Does the pedal answer a universal Identity Request?

`U-PROTO-003` Nobody has sent one: F0 7E 7F 06 01 F7. It is a standard question that should change nothing. The answer usually has the firmware version, which would help with U-FW-001.

- Send it and write down what comes back, also if that is nothing.

### How are the MIDI settings stored?

`U-MIDI-002` The eleven bytes from 10 00 60 00 fit the eleven items in the guide (F-0049). The two THRU settings were found by changing them (F-0067), and the two channels were compared at one value each (F-0037). SYNC and the controller numbers rest on their place alone.

- Read the eleven bytes from 10 00 60 00, change one MIDI setting on the pedal, and read again. Two values of each are enough.

### What is in the area from 40 to 43, GEAR SUITE?

`U-GEAR-001` A dump of the pedal has 100 entries there, in pieces of 240 bytes.

- Receive a dump, change one thing in GEAR SUITE on the pedal, receive another and compare. Do not write there.

### What does the screen show for A/B BALANCE and SPREAD between the values that were compared?

`U-ENC-003` BALANCE was compared at 0, 25, 26, 49, 50, 51, 76 and 100 and fits A = min(100, 2 × (100 - value)), B = min(100, 2 × value) (F-0022). SPREAD was compared at 0, 100, 189 and 200 (F-0023). The middle of both was seen again on 2026-12-31 (F-0075). Upstream marks both confirmed and still describes BALANCE as (100 - value):value.

- Set BALANCE to a few other values on the pedal, and read the byte for each.
- Do the same with SPREAD below the middle.

### Does every place in the TARGET list control what the list says?

`U-ADDR-002` TARGET is the place of a setting in the list of the guide (F-0027). The ranges that the pedal sets fit the whole of FX1 (F-0055), and 43 targets in FX1 showed the values that belong to them (F-0060), but others with equal ranges side by side could still be swapped. In the SYSTEM records assignments 1, 2, 3, 5 and 6 were compared by name (F-0024, F-0076).

- Choose a target on the pedal whose neighbour has the same range, read the four bytes, and look the number up.

### What does an assignment do when its effect is off or gone?

`U-ADDR-003` MIN and MAX are stored as the target stores its value (F-0056). An assignment to FX TYPE changes only the effect (F-0061).

- Give a switch the target FX TYPE, turn that FX off, press the switch, and see whether the FX comes on.
- Assign a setting, change the effect, press the switch, and see whether anything moves.

### What are bytes 17 to 19 of an assignment for?

`U-BYTE-003` They had the same values in 1,024 stored records (F-0006). The two after them belong to WAVE PEDAL (F-0039).

- Change every setting of one assignment on the pedal, one at a time, also with INT PEDAL and WAVE PEDAL as its source. Read the 22 bytes after each step.

### How far do DRIVE, DELAY LEVEL, MEM LEVEL and the LEVEL of WARP go on their own screens?

`U-ENC-004` Inside an assignment they go to 0, and ANALOG TIME to 12 ms (F-0058); the source has 1 for the first three. Upstream has 12 ms for ANALOG TIME since 102a7e0. WARP shares its byte with TWIST, which goes to 100 in the source, while the other types go to 120 (F-0040).

- Turn each to its lowest value on its own screen, and read it.
- Turn the LEVEL of a DELAY of the type WARP to its highest value, and read it.

### Do the other input sets and the other two sets of the global EQ read as the screen shows them?

`U-ENC-006` The settings from 10 00 00 04 to 10 00 00 0A, the first input set and SET1 of the global EQ do (F-0077). COLOR was read at three of its eleven values, and TYPE only at GUITAR.

- Set TYPE of an input set to BASS, and the GAIN of SET2 and SET10 to values of their own, and read the 21 bytes from 10 00 10 00.
- Give each of the eight values of the global EQ SET2 and SET3 one of its own, and read the 8 bytes from 10 00 40 00 and from 10 00 50 00.

### What does byte 154 of CHORUS do?

`U-BYTE-004` The source has it without a name, as 0 or 1. The TARGET list has no entry for it (F-0043).

- With CHORUS in FX1, watch the byte at 30 00 31 1A while you change every setting of CHORUS on the pedal, one at a time.

### When does the pedal ignore a Program Change?

`U-MIDI-004` Two had no effect: one sent seconds after the pedal was connected, and one after its panel had been used. Others loaded the memory within 0.4 seconds, and the pedal does not say that it ignored one (F-0048).

- Send one right after connecting, one with a menu open, and one while an effect is edited, and read the two bytes at 00 00 00 00 after each. Loading a memory drops unsaved changes.

## Change the current sound

The computer writes to the current sound. Loading a memory undoes it.

### By which rule do NS1, NS2 and FV get their place, and does the current sound change its order when PLACE is written?

`U-REL-001` PLACE names the block before them in nearly all stored presets (F-0045), with exceptions (F-0005, F-0018). In SERIAL1 the screen follows PLACE and not CHAIN (F-0045); which of them the sound follows is unknown. Upstream says since 102a7e0 that the pedal makes an order of its own when a PLACE byte is written, and that OUTPUT is the very end. In the current sound ex4-editor therefore sends all of CHAIN after it. In a stored memory it did not: CHAIN stayed as written (F-0070).

- Without writing: move NS1 step by step on the pedal, and read CHAIN and the three PLACE bytes after each step.
- Write one PLACE byte in the current sound, and read CHAIN again.

### Does the select command reach the preset memories?

`U-MIDI-003` Only user memories were tried, and the first of its two bytes was always 0 (F-0062). A Program Change does reach them (F-0037).

- Set 7F 00 00 01 to 1, send 01 00 to 7F 00 01 00, and read the name of the current sound. That 01 00 stands for P001 is a guess: it is 128, counted in 128s. Set the byte back to 0 afterwards.

## Save or write something the pedal keeps

Back up first, and use a memory or setting you can put back. See [common tasks](../docs/tasks.md).

### What happens with memories outside the memory extent, and are 129 to 254 P002 to P127?

`U-ENC-001` A written extent is used at once and survives switching off, and 128 is P001 (F-0064, F-0069). 129 to 254 are inferred from both ends. A first memory above the last is untried, and not something to try: see docs/tasks.md.

- With an extent of U001 to U005, load U010 with a Program Change and see where the switches go from there.
- Read the extent that the pedal has when its last memory is a preset memory other than P001 and P128.

### Which writes does the pedal accept that were not tried here?

`U-WRITE-001` Tried: stored memories (F-0038, F-0050, F-0073), complete routing (F-0041, F-0045), SYSTEM ASSIGN records (F-0046), the memory number and the select command (F-0062), and the memory extent (F-0064). Of the system settings, only the extent was looked at again after switching off (F-0069). ex4-editor (b99cc74) also writes S/R MODE, EXP HOLD, LOCK, COLOR, OUT LEVEL, the input settings and the global EQ, one setting in a message, and reads each back; its author notes that S/R MODE worked and showed at once. That is their claim, not repeated here.

- Repeat what ex4-editor does with one system setting that you can see on the screen and set back by hand, such as COLOR: read it, write another value, look, read, and put it back. GEAR SUITE and the program map are untried as far as we know.
- After a write to a SYSTEM ASSIGN record, switch the pedal off and on, and read the record again.

### What does a memory send when only part of its Memory MIDI is set?

`U-MIDI-001` Each of the four sets sends Bank, PC and CC in that order; stored numbers are one more than what is sent (F-0042).

- On the pedal, make a memory with a Bank but PC OFF, one with only a CC, and one with two sets active. Choose each on the pedal while a computer listens.
- Try Bank 128.

### When does loading a memory replace the target of an assignment?

`U-RECALL-001` Two assignments in MANUAL were loaded with the target of their old PRESET instead of their own (F-0047). Both had PREF at SYSTEM; two with MEMORY were loaded as stored.

- Save a memory with an assignment in MANUAL. Load it with PREF at MEMORY and again at SYSTEM, and read the record in the current sound each time.

### What happens to a TRIGGER assignment in a memory that is saved with another effect?

`U-REL-002` In the current sound its target follows the effect (F-0057).

- Save a memory with an FX TRIGGER assignment, change the effect, save it again, and read the stored record.

### Where does an assignment start after a memory is loaded?

`U-REL-003` A TOGGLE that starts at MIN acts at the first press (F-0059). One that starts at MAX probably does not (F-0061).

- Save a memory in which the setting is halfway between MIN and MAX. Load it, press once, and read the setting.
- Do the same with a CC as the source.

### Which writes to stored memories are still untried?

`U-PERSIST-001` Whole blocks in U001 to U005 were kept through switching off and on (F-0038). Later ones, in U001 to U008 (F-0041, F-0050) and in eight memories from U009 to U128 (F-0073), read back as written; whether the pedal was switched off after those is not recorded.

- Save to a memory above U005, switch the pedal off and on, and read it again.
- Write part of a block and read the whole block. Take a memory you can lose.

## Another pedal, computer or firmware

What one person with one pedal cannot answer.

### Is anything different with another firmware?

`U-FW-001` All findings are from one pedal with 1.02 0065. No message that returns the version is known.

- If your pedal shows another version, repeat a few readings from docs/research.md and tell us, also when they are the same.

### What limits how fast the pedal answers?

`U-PROTO-001` Answers are complete within milliseconds (F-0028, F-0031). One that is asked for soon after another is held back, longer after a longer one (F-0035). One computer lost the USB connection for seconds at a time (F-0029).

- Time the same readings with another computer or operating system. If the hold is the same, it is the pedal's.
- Time them while you turn knobs or play.

## Settled

- **Which of the two bytes at 10 00 60 04 and 10 00 60 05 is MIDI IN THRU, and which is USB IN THRU?** 10 00 60 04 is MIDI IN THRU, and 10 00 60 05 is USB IN THRU (F-0067, `U-BYTE-001`).
- **Which settings does the pedal show for each type of the COMPRESSOR?** All types show ATTACK, SUSTAIN, LEVEL, TONE, RATIO and DIRECT; X-BASS has THRESHOLD in place of SUSTAIN (F-0068, `U-ENUM-001`).
- **Does one byte choose the structure, or three?** The three-byte code. The single-byte reading stays recorded as contradicted (F-0015, F-0041, F-0052, `U-CON-001`).
- **How many bytes does a setting of two half-bytes take?** The export takes the width from the number of nibbles. Where another field follows it starts two bytes later, also after the fields that were not read (F-0021, F-0023, F-0036, `U-ENC-002`).
- **Are ASSIGN MODE and MODE in the same place in all eight assignments?** Yes: ASSIGN MODE at offset 1 and MODE at offset 4 (F-0026, F-0076, `U-BYTE-002`).
- **What are the assignment presets MEMORY É and MEMORY Ç?** MEMORY ▼ and MEMORY ▲. The arrows were garbled in the source, whose spelling the data keeps (F-0026, F-0034, `U-ENUM-002`).
- **Does the KEY screen say Db (Bbm) or C# (A#m)?** Db (Bbm), on its own screen as in an assignment. The data keeps the spelling of the source (F-0060, F-0075, `U-ENC-005`).
- **With which unit does the pedal show frequencies?** Hz below 1 kHz and kHz from there, such as 800Hz and 4.00kHz, as the tables have it. Seen in the global EQ (F-0077, `U-ENC-007`).
