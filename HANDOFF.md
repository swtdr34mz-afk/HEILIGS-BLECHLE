# HANDOFF - HEILIGS BLECHLE (brass, all computed, no samples)

## State (23.12.2026)
- Sound engine with two ways of playing: `choir` (DEEP CHOIR) and the soloist. No plugin shell yet, no PR.
- Round 1: DEEP CHOIR "unbelievably good" = SIGNATURE, final. Never change it: `Knobs::choir`, compare a render before and after (must stay below -100 dB).
- Round 1, solos rejected: trombone and trumpet not recognisable, soft horn fake, bound notes unreal, flugelhorn/euphonium and the tutti "90s ROMpler". Round 2 (new soloist) is out, verdict open.
- Look: a night city, dark, gothic, art deco, cold blue and amber (`tools/design/night.py`, `front.py`), first draft shown, verdict open. The bright church altar was rejected. No emblem, figure or vehicle from any film.

## Next
- Verdict on round 2 and the draft, then the plugin shell from PUSTEKUCHEN (`src/`), groups DEEP CHOIR and ENSEMBLE, the panel.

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

## Open
- Flugelhorn, bass trombone, euphonium and contrabass tuba were not recorded: mixed from their neighbours.
- Phrases of trombone, horn and tuba are missing: their bound notes follow the trumpeter's.
