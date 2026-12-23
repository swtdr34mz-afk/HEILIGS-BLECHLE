# HANDOFF - HEILIGS BLECHLE (brass, all computed, no samples)

## State (23.12.2026)
- Sound engine 1 stands, first listening round is out. No plugin shell and no panel yet, no PR.
- 8 instruments (trumpet, flugelhorn, French horn, trombone, bass trombone, euphonium, tuba, contrabass tuba), mutes (straight, harmon; the horn has its own), sections of several players.

## Next
- Verdict on the examples, then the plugin shell from PUSTEKUCHEN (`src/`), groups DEEP CHOIR and ENSEMBLE, the panel.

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

## Open
- Flugelhorn, bass trombone, euphonium and contrabass tuba were not recorded: mixed from their neighbours.
- Bound notes (valve, slide, lips) are still formulas: there was no recording of them.
