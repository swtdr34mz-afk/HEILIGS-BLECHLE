/* SPDX-License-Identifier: MPL-2.0
 * Plays every sound over the whole keyboard and every strength into one raw file (mono float, 48 kHz); tools/balance.py weighs it as the ear does.
 * balance out.raw [first last]   one line on stdout per note: instrument key velocity repeat start length */
#include "PluginProcessor.h"
#include <cstdio>
int main(int argc, char **argv)
{
    juce::ScopedJuceInitialiser_GUI gui; BlechleProcessor p; const double sr = 48000; p.setPlayConfigDetails(0, 2, sr, 256); p.prepareToPlay(sr, 256); p.notes->wait(60000);
    FILE *f = std::fopen(argc > 1 ? argv[1] : "balance.raw", "wb"); if (!f) return 1; long at = 0; const int first = argc > 2 ? atoi(argv[2]) : 0, last = argc > 3 ? atoi(argv[3]) : hbp::NINSTR - 1;
    auto run = [&](double s, juce::MidiBuffer m, bool keep) { juce::AudioBuffer<float> b(2, 256); for (int i = 0; i < s * sr / 256; i++) { p.processBlock(b, m); m.clear(); if (keep) { float o[256]; for (int j = 0; j < 256; j++) o[j] = std::sqrt(.5f) * (b.getSample(0, j) + b.getSample(1, j)) * std::sqrt(.5f); std::fwrite(o, 4, 256, f); at += 256; } } };
    auto set = [&](int q, float v) { p.param(q)->setValueNotifyingHost(p.param(q)->convertTo0to1(v)); };
    for (int in = first; in <= last; in++) {
        p.setCurrentProgram(in == hbp::CHOIR ? 1 : in == hbp::ENSEMBLE ? 2 : 0); set(hbp::INST, (float)in); set(hbp::MODE, 1); run(.5, {}, false);
        for (int key = 24; key <= 91; key++) for (float v : { .2f, .4f, .6f, .8f, 1.f }) for (int rep = 0; rep < 4; rep++) {
            juce::MidiBuffer on, off; on.addEvent(juce::MidiMessage::noteOn(1, key, v), 0); off.addEvent(juce::MidiMessage::noteOff(1, key), 0); const long a = at; run(1.5, on, true); std::printf("%d %d %.1f %d %ld %ld\n", in, key, v, rep, a, at - a); run(.45, off, false); }
    }
    std::fclose(f); return 0;
}
