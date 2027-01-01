/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (HEILIGS BLECHLE) */
#pragma once
#include <juce_audio_processors/juce_audio_processors.h>
#include <atomic>
#include "brass.h"
#include "tape.h"
#include "Notes.h"
#include "SwtdMidiLearn.h"
#include "SwtdBreath.h"
#include "SwtdTuning.h"

namespace hbp {
enum Param { INST, MODE, SLIDE, TONGUE, METAL, BODY, LIFE, VIB, RATE, HALL, SIZE, TAPE, VOL, MPE, SAG, CLEAN, MIXTUB, MIXTBN, MIXHRN, MIXTPT, NPARAM };
/* the faders of the ENSEMBLE, from low to high, and whose they are */
constexpr int NMIX = 4; inline int mixOf(int fader) { static const int I[NMIX] = { hb::flow::TUB, hb::flow::TBN, hb::flow::HRN, hb::flow::TPT }; return I[fader]; }
/* 0..3 the soloists (flow.h, recorded notes), then two groups: DEEP CHOIR (brass.h, computed, never changes) and
 * ENSEMBLE (tuba, trombones, horns, trumpets over the keyboard) */
enum { CHOIR = hb::flow::NINST, ENSEMBLE, NINSTR };
inline const char *instName(int i) { return i < CHOIR ? hb::flow::NAME[i] : i == CHOIR ? "DEEP CHOIR" : "ENSEMBLE"; }
juce::String shownAs(int param, float value);
inline bool ofTheSound(int p) { return p != VOL && p != MPE && p != SAG; }
struct Def { const char *id, *name; float lo, hi, def; };
inline const Def DEF[NPARAM] = {
    { "inst", "INSTRUMENT", 0, NINSTR - 1, hb::flow::TPT }, { "mode", "MODE", 0, 1, 1 },
    { "slide", "SLIDE", 0, 1, 0 }, { "tongue", "TONGUE", 0, 1, .5f }, { "metal", "METAL", 0, 1, .5f }, { "body", "BODY", 0, 1, .5f }, { "life", "LIFE", 0, 1, .5f },
    { "vib", "VIBRATO", 0, 1, .2f }, { "rate", "RATE", 3, 7, 5.f }, { "hall", "HALL", 0, 1, .08f }, { "size", "SIZE", 0, 1, .46f }, { "tape", "TAPE", 0, 1, .4f }, { "vol", "VOLUME", -30, 12, 0 }, { "mpe", "MPE", 0, 1, 0 }, { "sag", "SAG", 0, 3, 2 }, { "clean", "CLEAN UP", 0, 1, 1 },
    { "mixtub", "TUBA", -30, 6, 0 }, { "mixtbn", "TROMBONE", -30, 6, 0 }, { "mixhrn", "FRENCH HORN", -30, 6, 0 }, { "mixtpt", "TRUMPET", -30, 6, 0 } };
struct Set { int p; float v; };
struct Preset { const char *name; std::vector<Set> set; };
inline const std::vector<Preset> &presets()
{
    static const std::vector<Preset> p {
        { "INIT", {} },
        { "DEEP CHOIR", { { INST, CHOIR }, { MODE, 1 }, { TONGUE, .35f }, { LIFE, .6f }, { VIB, .12f }, { HALL, .32f }, { TAPE, 0 }, { SIZE, .52f } } },
        { "ENSEMBLE", { { INST, ENSEMBLE }, { MODE, 1 }, { HALL, .20f }, { SIZE, .52f }, { VIB, .1f } } },
        { "NIGHT TRUMPET", { { INST, hb::flow::TPT }, { TONGUE, .3f }, { METAL, .35f }, { BODY, .65f }, { VIB, .4f }, { HALL, .30f }, { SIZE, .60f } } } };
    return p;
}
}
class BlechleProcessor : public juce::AudioProcessor, public swtd::MidiLearnHost
{
public:
    swtd::MidiLearn midiLearn;
    swtd::MidiLearn &getMidiLearn() override { return midiLearn; }
    BlechleProcessor();
    void prepareToPlay(double, int) override;
    void releaseResources() override {}
    bool isBusesLayoutSupported(const BusesLayout &) const override;
    void processBlock(juce::AudioBuffer<float> &, juce::MidiBuffer &) override;
    using AudioProcessor::processBlock;
    juce::AudioProcessorEditor *createEditor() override;
    bool hasEditor() const override { return true; }
    const juce::String getName() const override { return "HEILIGS BLECHLE"; }
    bool acceptsMidi() const override { return true; }
    bool producesMidi() const override { return false; }
    bool isMidiEffect() const override { return false; }
    bool supportsMPE() const override { return true; }
    double getTailLengthSeconds() const override { return 8.0; }
    int getNumPrograms() override { return (int)hbp::presets().size(); }
    int getCurrentProgram() override { return program; }
    void setCurrentProgram(int) override;
    const juce::String getProgramName(int i) override { return i >= 0 && i < getNumPrograms() ? hbp::presets()[(size_t)i].name : ""; }
    void changeProgramName(int, const juce::String &) override {}
    void getStateInformation(juce::MemoryBlock &) override;
    void setStateInformation(const void *, int) override;
    juce::RangedAudioParameter *param(int p) const { return params[p]; }
    float value(int p) const { return raw[p]->load(); }
    float breathOf(int i) const { return breathShown[i].load(); }       /* for the picture: how hard each is blown (4: the choir) */
    bool loaded() const { const int i = juce::roundToInt(value(hbp::INST)); return i == hbp::CHOIR || (i == hbp::ENSEMBLE ? notes->all() : notes->ready(i)); }
    juce::String userName() const { const juce::ScopedLock l(nameLock); return user; }
    void setUserName(const juce::String &n) { const juce::ScopedLock l(nameLock); user = n; }
    float level(int i) const { return levelShown[i].load(); }      /* what comes out of each player group, for the meters */
    float passed() const { return guard.g; }      /* what the guard lets through, 1: everything */
    juce::SharedResourcePointer<Notes> notes;
    double uiScale = 0.0;
    std::atomic<int> program { 0 }, soundInst { hb::flow::TPT };      /* the loaded sound, and the instrument it was made with */
    swtd::Breath blower;      /* what blows: velocity and everything on top, or one chosen controller */
    juce::AudioProcessorValueTreeState apvts;
private:
    swtd::Tuning tuning;                                                /* M1CR0 or another MTS-ESP master sets the scale */
    static juce::AudioProcessorValueTreeState::ParameterLayout layout();
    void handle(const juce::MidiMessage &);
    void press(int note, float vel, int ch); void lift(int note);
    void play(int note, float vel, int ch); void stop(int note);
    float seat(int note); juce::int64 samples = 0, lastHit = -(1 << 30); int inChord = 0;
    void silence(); void choose(); void controls(); void render(float *, float *, int);
    hb::flow::Band band; hb::Brass choir; hb::flow::Room room; hb::Guard guard; hb::Rng dice;
    struct Down { int note = 0; float vel = 0; int ch = 1; };
    Down held[32]; int nheld = 0; bool pedal = false, waits[128] {}, isDown[128] {}; int soloNote = -1, instNow = 0; bool polyNow = false;
    float cc2 = 1, cc11 = 1, wheel = 0, press1 = 0, vol = 1, swell = 0, exprNow = 1, hushTo = 1, hushNow = 1, gain = .1f, gainTo = .1f, hall = .2f, size = .46f, stage = .3f; int untilControls = 0, quiet = 0;
    juce::RangedAudioParameter *params[hbp::NPARAM] {}; std::atomic<float> *raw[hbp::NPARAM] {};
    std::atomic<float> breathShown[5] {}, levelShown[4] {}; hb::Tape tape;
    juce::CriticalSection nameLock; juce::String user; std::vector<float> L, R;
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(BlechleProcessor)
};
