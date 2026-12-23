# HEILIGS BLECHLE - handoff

Brass, all computed, no samples. Work happens on the branch `test/first-sound`; no PR yet, `main` holds only the workflows.

## State
- DEEP CHOIR (`Knobs::choir`): the additive engine in `dsp/brass.h`. It is the signature sound and must never change (check: `tools/demos.py` number 2 against a saved render, difference below -100 dB).
- Soloists and sections (everything else): **blown**, new in round 4.
  - `dsp/lips.h` the physics: outward-striking lip, 16 moving tube resonances, flow and pressure solved at once, wave steepening to the bell (never folds over), radiation.
  - `dsp/player.h` the player: breath shot and tongue, slide that really moves, valves one by one (plus thumb valve of the horn, fourth valve), lips crossing partials, ear, shape of a held note, piston knock, body EQ, mutes.
  - `dsp/kinds.inc` written by `tools/kinds.py`: parts per instrument (from `tools/fit_lips.py`), tuning and loudness tables, mutes. **Any change in lips.h or in the breath levels needs `python3 kinds.py` again**, otherwise it plays out of tune.
- The old additive soloist code in `brass.h` (Shift, begin, move, land, arc, the `p.solo` parts of `block`) is dead now. Remove once round 4 is accepted.

## Learned
- Church look rejected, night city (1989 film mood, no emblem or figure) accepted. Choir accepted: "exactly the style".
- Painted overtones, however well measured, were always heard as "generated". Physics gives the behaviour, the measurement gives the colour.
- Clicks were numerics: flow and pressure one sample apart chatter; a delay that moves faster than the wave folds it over.
- High loud notes fall to the next partial unless the player supports the aimed one (`aim`, `hold`).

## Checks
- `cd tools && sh build.sh`, `hb_engine_test.cpp` (command in its first line): all good, 24 players about 13 % of one core.
- `duel.py`, `solo_test.py`: same notes as real players, numbers and picture. The recordings stay outside the repo.
- Not checked: by ear, in a DAW, Windows, Mac. Horn, tuba, flugelhorn, euphonium have no real phrase to compare with.

## Next
1. Verdict on round 4 (examples 3 to 9).
2. Plugin shell from PUSTEKUCHEN `src/`, night look (`tools/design/`), test version for Windows (PR with `test` and `hold`).
3. Panel: edge below the skyline, stripes at the bottom, knobs less alike, glow, Ko-fi and ? button, section zoom, welcome card, manual, icon, homepage card.
