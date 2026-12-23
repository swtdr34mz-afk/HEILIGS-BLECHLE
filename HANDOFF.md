# HEILIGS BLECHLE - handoff

Brass, all computed, no samples. Work happens on the branch `test/first-sound`; no PR yet, `main` holds only the workflows.

## State
- DEEP CHOIR (`Knobs::choir`): the additive engine in `dsp/brass.h`. It is the signature sound and must never change (check: `tools/demos.py` number 2 against a saved render, difference below -100 dB).
- Soloists and sections (everything else): **blown**, new in round 4, refitted to real players in round 5.
  - `dsp/lips.h` the physics: outward-striking lip, 16 moving tube resonances, flow and pressure solved at once, wave steepening to the bell (never folds over), radiation.
  - `dsp/player.h` the player: breath shot and tongue, slide that really moves, valves one by one (plus thumb valve of the horn, fourth valve), lips crossing partials, ear, shape of a held note, piston knock, body EQ, mutes.
  - `dsp/kinds.inc` written by `tools/kinds.py`: parts per instrument (from `tools/fit_lips.py`), tuning and loudness tables, mutes. **Any change in lips.h or in the breath levels needs `python3 kinds.py` again**, otherwise it plays out of tune.
- The old additive soloist code in `brass.h` (Shift, begin, move, land, arc, the `p.solo` parts of `block`) is dead now. Remove once the sound is accepted.

## Goal recordings (round 5)
The owner's own reference folder on his desktop (`BLECHLE`: Posaune 1-3, Trompete 1-5, Waldhorn 1-3) plus flugelhorn, two tubas and two brass orchestras. For measuring and comparing only: never into the repo, the plugin or public. Ask for them again in a new chat.
- `tools/userbone.py` finds the notes, attacks, endings and colours; `tools/goals.py` turns them into goals for `fit_lips.py`; then `kinds.py`.

## DECISION (after round 6)
Blown/computed soloists B and C were both rejected. The soloists go to **real recordings**, moved by a player (slide, tongue, valves, breath); DEEP CHOIR stays computed. Proof: `tools/sampled_proof*.py` (offline, VSCO 2 CE, CC0: the old trombone has nearly every key in 5 strengths, the trumpet is thin). Better sources, to be fetched: TinySOL (zenodo 3685367, CC BY 4.0, needs a credit), University of Iowa MIS (no restrictions, anechoic). Never the owner's reference recordings.

- Trumpet: University of Iowa MIS, 6 zips delivered by the owner (vib/novib x pp/mf/ff), cut into 212 single notes, chromatic 52-87 (`tools/iowa_cut.py`, `tools/iowa_play.py`). Files are not in the repo yet: ask for them again in a new chat. Horn, trombone, tuba and a second trumpet: TinySOL (CC BY 4.0, credit needed), 455 notes, chromatic x pp/mf/ff; the owner has it unpacked on his desktop (`Neuer Ordner (3)`), brass only as `tinysol_brass.tar` in `BLECHLE/Posaune`. `tools/sol_cut.py` cuts, `tools/band.py` is the player (slide gesture, layers blended by colour: always a stronger note made darker, never a weak one brighter), `tools/band_demos.py` the examples V9. Next after the verdict: port the player to C++, pack the notes (mono, FLAC or similar), then the plugin shell.

- `tools/flow.py`: bound notes as ONE breath, as in PUSTEKUCHEN: one pitch curve through the phrase, every recording enters in step with the sounding wave. Port this one, not `band.py`'s perform.
- How to send examples (owner's rule): ONE file at a time, one instrument, before then after, single notes and bound notes, say what is where. NEVER send or mix in the original reference recordings.

- Verdict on the trumpet: the blown engine is "fatter", the recorded one "nobler", wanted is a MIX of both. Measured: fat = the body, 17 dB more at 260 Hz and 9 dB more at 380 Hz. `tools/flow_mix.py`: the blown tone follows the recorded one's pitch, strengths of both are added per band (body from the blown one, shine from the recorded one), the wave is the recorded one's, so it stays ONE trumpet and nothing beats. So lips.h / player.h are NOT dead: they carry the body.

- Trumpet: mix (body computed, shine recorded) APPROVED.
- Trombone: ONLY the recorded notes APPROVED (`tools/flow_trombone.py`); the computed one was called horrible, the mix is out.
- Horn: only recorded notes APPROVED (`tools/flow_horn.py`, `even=True` levels short notes).
- Tuba: only recorded notes (`tools/flow_tuba.py`), verdict open. Then the player goes to C++.
- Do not send computed soloists as a "before" again.

## Learned
- **Round 5 was rejected outright (worst so far) although every average got closer.** Averages do not hear a frozen tone: held notes moved by 0.03 dB where real players move by 0.4-3 dB (the noise clean-up had removed it). Now `alive()` in player.h, by instrument. Always check the life of held notes, not only colour, and compare with the same room around both.
- Open question to the owner: A real / B round 3 / C now. If C is not clearly better than B: say so and offer real CC0 samples for the soloists instead of another round of tuning.
- What real players do: the fundamental is strong (the sample library lost it); notes begin DARK and open within 80 ms; trumpet notes grow by 3-5 dB; the trombone's arm leaves early and drags the old note along, a soft tongue (50 ms, 15 dB), lands beside the note and swings in; horn and tuba play arches; the tuba has nothing above 1 kHz; no vibrato on the trombone; breath is heard between phrases; a brass orchestra is uncorrelated left to right above 80 Hz.
- The recordings are all of middle strength: soft and loud colours come from a tilt tied to the breath (`tiltG`), check that loud stays brighter.
- Church look rejected, night city (1989 film mood, no emblem or figure) accepted. Choir accepted: "exactly the style".
- Painted overtones, however well measured, were always heard as "generated". Physics gives the behaviour, the measurement gives the colour.
- Clicks were numerics: flow and pressure one sample apart chatter; a delay that moves faster than the wave folds it over.
- High loud notes fall to the next partial unless the player supports the aimed one (`aim`, `hold`).

## Checks
- `cd tools && sh build.sh`, `hb_engine_test.cpp` (command in its first line): all good, 24 players about 13 % of one core.
- `duel.py`, `solo_test.py`: same notes as real players, numbers and picture. The recordings stay outside the repo.
- Not checked: by ear, in a DAW, Windows, Mac. Horn, tuba, flugelhorn, euphonium have no real phrase to compare with.

## Next
1. Verdict on round 5 (examples 3 to 9 and the side by side files).
2. Plugin shell from PUSTEKUCHEN `src/`, night look (`tools/design/`), test version for Windows (PR with `test` and `hold`).
3. Panel: edge below the skyline, stripes at the bottom, knobs less alike, glow, Ko-fi and ? button, section zoom, welcome card, manual, icon, homepage card.
