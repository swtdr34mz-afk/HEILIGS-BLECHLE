# HANDOFF - HEILIGS BLECHLE (brass, all computed, no samples)

## State (23.12.2026)
- Sound engine with two ways of playing: `choir` (DEEP CHOIR) and the soloist. No plugin shell yet, no PR.
- Round 1: DEEP CHOIR "unbelievably good" = SIGNATURE, final. Never change it: `Knobs::choir`, compare a render before and after (must stay below -100 dB).
- Round 1, solos rejected ("90s ROMpler"). Round 2 "better", but: changes from note to note still unreal, horn too wet, notes stop dead, everybody plays the same. Round 3 (mechanics, chairs, air) is out, verdict open.
- Look: a night city, dark, gothic, art deco, cold blue and amber (`tools/design/night.py`, `front.py`), first draft liked, lettering redone. The bright church altar was rejected. No emblem, figure or vehicle from any film.

## Next
- Verdict on round 3 (the draft of the panel is liked), then the plugin shell from PUSTEKUCHEN (`src/`), groups DEEP CHOIR and ENSEMBLE, the panel.

## How we got there with the sisters (keep to it)
- FLUEGELSCHLAG: textbook physics = "20 % piano". What helped: take the real one apart, measure the BEGINNING of the note, play the same piece with the recordings next to ours, softest to hardest, no stroke like the last one, SAG, CLEAN UP, stage.
- NACHTEULE: static = cheap. Warm middle, hardly any reverb, no ticks from anything.
- PUSTEKUCHEN: a standing spectrum proves nothing, every overtone lives; the guard at the output must never work while playing; long slides are not wanted, the deep choir is.

## Code
- `dsp/brass.h` the players. `measured.inc` colour (soft, middle, loud), `gestures.inc` 335 beginnings and 83 held notes as curves. Both are written by tools, never by hand.
- `dsp/room.h` stage, SAG, reverb, guard.
- `tools/build.sh`, then `demos.py [2-9]`, `truth.py` (1: recordings against engine), `compare.py` (single notes, picture). Rules: `hb_engine_test.cpp`.
- New measurement: `dissect.py VSCO/Brass brass.pkl`, `dissect.py VSCO/Brass starts.pkl starts`, `extract.py brass.pkl ../dsp/measured.inc`, `gestures.py starts.pkl brass.pkl ../dsp/gestures.inc`. Source: github.com/sgossner/VSCO-2-CE (CC0), folder Brass.

## Learned
- Loud: the metal comes after the tone (8th overtone 25-33 dB down at first). Soft: a small bump of the tongue. Formulas for that sounded wrong in the picture, the measured curves fit at once.
- Not enough voices = clicks when big sections change chords (64 now). Low notes need a softer first millisecond.

- Why round 1 sounded like a ROMpler: a soloist at mezzo forte lives in the upper half of the colours (trumpet centre 1100-1600 Hz, ours was 450-750); above 3 kHz ours was 4-14 dB too bright; bound notes glided. Real: the old note breaks off by 8-25 dB in 15-30 ms, the pitch jumps in the hole, the new note opens. Endings take twice as long as ours did. Vibrato moves the upper overtones (3-5 dB), hardly the ground tone.
- `phrase_test.py`: a real trumpeter's phrase next to ours (librosa/data on GitHub, sorohanro solo-trumpet-06, CC BY, only for comparing).

- Round 3, `Shift`, `Who`, `begin`, `move`, `land` in `dsp/brass.h`: every key has its fingering; valves move one by one and never quite together, in between the wrong tube sounds and air squeezes through; the lips look for the nearest overtone of the tube as it is at that moment. Or the tongue closes. Real changes (67 measured on trumpet and trombone): 5-33 dB, 8-110 ms, slow down, fast up, no two alike.
- Horn: starts 1-2 semitones sharp and metallic, falls on the note in 50-65 ms, then duller (Stevenson, thesis Edinburgh 2009). Slurs on the horn take about 100 ms.
- `solo_test.py`: two whole real parts (URMP, from midi-ddsp.github.io) next to ours, picture and sound. Licence unclear: only for comparing, nothing of it in repo or plugin. The picture shows at once what is wrong: haze between the overtones, notes without a shape.
- War Tuba (CC0) has no real legato, only valve and breath noises.

## Open
- Flugelhorn, bass trombone, euphonium and contrabass tuba were not recorded: mixed from their neighbours.
- No real phrase of horn and tuba to compare with.
- After letting go a note holds 10-90 ms and rings out; key lag of a bound change 10-40 ms: check under the fingers.
