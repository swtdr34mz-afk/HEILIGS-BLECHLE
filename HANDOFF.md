# HEILIGS BLECHLE - handoff

Brass plugin. Soloists: recorded notes moved by a player. DEEP CHOIR: computed. Branch `test/first-sound`, PR with `test` + `hold` (Windows only) until the owner has played it.

## Approved, do not change
- DEEP CHOIR (`dsp/brass.h`, `Knobs::choir`): the signature. In the plugin within about 2 dB of the approved example (`hb_test shots choir.raw` against `demos.d2`).
- Trumpet: mix (body from the blown engine, shine from the recording), baked into the notes by `tools/bake.py`. Trombone, horn, tuba: recorded notes only.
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

## Open
1. The owner's verdict on the Windows test version (playing feel, transitions live, ENSEMBLE, light).
2. No recordings yet for flugelhorn, euphonium, bass trombone, mutes.
3. Before release: homepage card and manual page with credit, unremarkable check on Mac and Linux, independent reviewer, release note with `[major]`.

## Learned
- **Round 5 was rejected outright (worst so far) although every average got closer.** Averages do not hear a frozen tone: held notes moved by 0.03 dB where real players move by 0.4-3 dB (the noise clean-up had removed it). Now `alive()` in player.h, by instrument. Always check the life of held notes, not only colour, and compare with the same room around both.
- Open question to the owner: A real / B round 3 / C now. If C is not clearly better than B: say so and offer real CC0 samples for the soloists instead of another round of tuning.
- What real players do: the fundamental is strong (the sample library lost it); notes begin DARK and open within 80 ms; trumpet notes grow by 3-5 dB; the trombone's arm leaves early and drags the old note along, a soft tongue (50 ms, 15 dB), lands beside the note and swings in; horn and tuba play arches; the tuba has nothing above 1 kHz; no vibrato on the trombone; breath is heard between phrases; a brass orchestra is uncorrelated left to right above 80 Hz.
- The recordings are all of middle strength: soft and loud colours come from a tilt tied to the breath (`tiltG`), check that loud stays brighter.
- Church look rejected, night city (1989 film mood, no emblem or figure) accepted. Choir accepted: "exactly the style".
- Painted overtones, however well measured, were always heard as "generated". Physics gives the behaviour, the measurement gives the colour.
- Clicks were numerics: flow and pressure one sample apart chatter; a delay that moves faster than the wave folds it over.
- High loud notes fall to the next partial unless the player supports the aimed one (`aim`, `hold`).

