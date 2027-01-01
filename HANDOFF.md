# HEILIGS BLECHLE - handoff

Brass plugin. Soloists: recorded notes moved by a player. DEEP CHOIR: computed. Work on a branch, PR into main.

## Approved, do not change
- DEEP CHOIR (`dsp/brass.h`, `Knobs::choir`): the signature. In the plugin within about 2 dB of the approved example (`hb_test shots choir.raw` against `demos.d2`).
- Trumpet: mix (body from the blown engine, shine from the recording), baked into the notes by `tools/bake.py`. Trombone, horn, tuba: recorded notes only.
- DEEP CHOIR starts with TAPE at 0 (decided 24 Dec 2026), the knob is there for who wants it.
- Night look (1989 film mood, no emblem, figure or vehicle), flat amber lettering.

## Code
- `res/notes/*.ogg` + `dsp/notes.inc`: written by `tools/bake.py` (460 notes, 16.6 MB). It needs the cut recordings in /tmp (`sol_cut.py`, `iowa_cut.py`; the raw files are not in the repo, the packed notes are enough for all work on the player).
- `dsp/flow.h`: the live player (one breath, new recording enters in step with the sounding wave, held notes go over into another place of the recording, 11 band colour by key and strength). Model: `tools/flow.py`. Check: `tools/live.py`, `tools/flow_test.cpp`.
- `src/Notes.h` unpacks once in the background. `src/PluginProcessor.cpp`: solo line, POLY, ENSEMBLE split (41 / 53 / 65), choir parts, room, guard.
- `src/PluginEditor.cpp`: `City` = bells with light; layout shared with `tools/design/front.py`. Pictures: `night.py`, `front.py` (panel, knob), then `assets.py`.
- `dsp/lips.h`, `player.h`, `kinds.inc` are only used by `bake.py` for the trumpet's body.
- Test: `cmake -B build -G Ninja -DHB_TOOLS=ON -DHB_FORMATS=VST3`, target `hb_test`, run with xvfb.

## Sources
- Trumpet: University of Iowa MIS (free). Trombone, horn, tuba: TinySOL, CC BY 4.0: the credit in README, manual and on the homepage card must stay.
- The owner's own reference recordings are for measuring only: never in the repo, the plugin, public, or in an example.

## Examples for the owner
One file at a time, say exactly what it is, single notes and bound notes, never an original recording, never the computed soloists again.

## Test version 2 (the owner's notes on version 1)
- Low notes came into tune late: a trumpet below key 52 now borrows trombone notes (`source`), and `dsp/onset.inc` (`tools/onset.py`) takes every recording's own way into tune out. Check: `tools/settle.py`.
- Less shrill (1 to 3 kHz down), more edge (real overtones up, `edge()` exciter per player, METAL feeds it), drier (HALL .08, STAGE .18). Never lift the hiss: compare tone and noise above 3 kHz.
- SAG (OFF, LIGHT, MEDIUM, HEAVY; default MEDIUM, remembered on the computer, not part of a sound): every note has its own delay, rise, curve, scoop, tongue and recording. Check: `tools/sag_test.py`. CL: only the lowest note keeps its full low end. With SAG OFF and CL on the DEEP CHOIR is exactly the approved one.
- Balance: low players hold back when somebody plays above (`DUCK`), test 'right hand' in `hb_test`.
- DEEP CHOIR and ENSEMBLE: by the bells and the display, no buttons.

## Test version 3 (the owner's notes on version 2: "sound much better now")
- Every sound: SLIDE 0, POLY, MPE off. SAG default MEDIUM (confirmed as the best).
- ENSEMBLE: trumpets come in from key 60 on, softer and rounder (`tools/ens.py`, table in `ens_parts.py` = `play()` in the processor). MIXER view (`City::mixer`, `Fader`): four faders with meters, only while the ENSEMBLE plays, saved with the sound. Pictures: `front.py mixer|cap`.
- TAPE (`dsp/tape.h`, `tools/tape_test.cpp`): .4 in INIT, ENSEMBLE, NIGHT TRUMPET, 0 in DEEP CHOIR (stays as approved). STAGE is gone, HALL brings it along.

## 1.1
- POLY soloists: `seat()` in the processor. A line stays in the middle, only notes struck within 35 ms open up, nothing below key 48. Test 'a line leans' in `hb_test`.

## Balance (the owner: "the low instruments are much louder than the ones on top, most of all with velocity")
- State: approved by the owner by ear on 31.12.2026 (test version 3), released with 1.4. The DEEP CHOIR in 1.4 is the approved one now.
- `dsp/balance.inc`: dB per sound, key (24 to 91) and strength, a plain gain on the note, no compressor. Written by `tools/balance.py write` from what target `balance` plays (repeat until it stands still). After any change to colour, EQ, exciter, notes or gains: measure again.
- The ear: ISO 226 at 70 phon, excitation spread 27 / 12 dB per Bark, ^.27, added. (Fixed boxes per Bark were wrong: keys jumped by 3 dB when an overtone crossed an edge.) Plain level or LUFS do not show it: a low note has more overtones and is louder than its level.
- Goal: even with a gentle slope: .6 dB less below C3, about 3 dB less at the top (high notes must never hurt). All sounds share one level per strength, the DEEP CHOIR has its own narrower range. Its colour is untouched, its key balance is new.
- `pick()`: a softer recording than asked costs 9 per layer (it cannot be made bright), a louder one 3. Before, single hits fell by up to 15 dB.
- `DUCK` stays at 4, the table does the work. Test: 'seven keys', 'the same hit twelve times' in `hb_test`.

## Warmth (the owner on the first balance test: "very poor in bass, extremely cold, please more natural")
- Two hands on the ENSEMBLE: everything below 250 Hz lay 11 to 28 dB under the middle. The recordings miss the fundamental (microphone at the bell), and the first table had taken 3 to 4 dB of bass from tuba and choir.
- `Bells` (per recording): six bells travel with the first six harmonics. `tools/harm.py` measures every recording (`dsp/harm.inc`: H_ and the even course C_ of the instrument); each recording is put on the course, then the fundamental (up to 11 dB) and the octave (up to 6 dB) are lifted towards `GROUND` / `OCTAVE`. Nothing is painted on. BODY moves them too.
- `VOICE` softer at 750 Hz and above 5 kHz, `EDGE` 30 % less, the cut of CL at 420 Hz is 3 dB instead of 7.
- Check: `balance out.raw 0 5 0` plays two-handed chords; `tools/colour.py` compares single notes with the recordings.

## Borders (the owner on test 2: "G sharp is warm, B flat is as before, there is a split")
- Causes: the band equaliser hit harmonics of one key and missed them on the next; hard changes of players at 41 / 47 / 53 / 60 (ENSEMBLE) and 37 / 44 / 52 / 60 (DEEP CHOIR); the choir's players cancelled each other's fundamental on some keys; fixed early echoes (a comb of +-4 dB below 450 Hz).
- Now: `Bells`; ranges with soft ends in `play()`; `th` of the first three overtones aligned in `Brass::noteOn`; early echoes high-passed in `flow::Room` and `Brass`; `ground()` lets borrowed notes go over across an octave. The DEEP CHOIR is no longer bit for bit the approved example, its players and colours are.
- Check: `tools/warm.py out.raw out.txt .6` (steps from key to key), test 'warmth' in `hb_test`.

## Open
- Versions 1.0 and 1.1 released on 24 Dec 2026. Homepage card and manual: `heiligs-blechle` in the website repo.
- No recordings yet for flugelhorn, euphonium, bass trombone, mutes.
- Finished pictures go through `pics::finished()`, else Windows sends them to the graphics card again for every frame.

## Learned
- **Round 5 was rejected outright (worst so far) although every average got closer.** Averages do not hear a frozen tone: held notes moved by 0.03 dB where real players move by 0.4-3 dB (the noise clean-up had removed it). Now `alive()` in player.h, by instrument. Always check the life of held notes, not only colour, and compare with the same room around both.
- Open question to the owner: A real / B round 3 / C now. If C is not clearly better than B: say so and offer real CC0 samples for the soloists instead of another round of tuning.
- What real players do: the fundamental is strong (the sample library lost it); notes begin DARK and open within 80 ms; trumpet notes grow by 3-5 dB; the trombone's arm leaves early and drags the old note along, a soft tongue (50 ms, 15 dB), lands beside the note and swings in; horn and tuba play arches; the tuba has nothing above 1 kHz; no vibrato on the trombone; breath is heard between phrases; a brass orchestra is uncorrelated left to right above 80 Hz.
- The recordings are all of middle strength: soft and loud colours come from a tilt tied to the breath (`tiltG`), check that loud stays brighter.
- Church look rejected, night city (1989 film mood, no emblem or figure) accepted. Choir accepted: "exactly the style".
- Painted overtones, however well measured, were always heard as "generated". Physics gives the behaviour, the measurement gives the colour.
- Clicks were numerics: flow and pressure one sample apart chatter; a delay that moves faster than the wave folds it over.
- High loud notes fall to the next partial unless the player supports the aimed one (`aim`, `hold`).


- MTS-ESP (24.12.2026): `swtd::Tuning tuning` in the processor, the engines read `tuned[key]` in semitones all the time. Check: target `TuningTest` (`-DSWTD_STANDARD=ON`, needs /usr/local/lib/libMTS.so, see build.yml). Not checked by hand: M1CR0 and this plugin together in a DAW.

## BREATH (January 2027)
- What blows: AUTO (as before, same sound), aftertouch, or one CC alone from silence to full, with Learn. Shared code: `common/SwtdBreath.h`, test `common/tools/breath_test.h`. Kept with the project (property `breath`), not a parameter, not part of a sound.
- The switch stands in the line along the foot of the panel. The recorded players hardly get softer by themselves: `hushTo` lets them down 7 dB more (`Breath::down`). Each part of the ENSEMBLE keeps its share (`struck`).
- Approved on 1 January 2027, released together with the other seven wind instruments (one shared Discord post).
