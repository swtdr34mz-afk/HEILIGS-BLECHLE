/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (HEILIGS BLECHLE) */
/* The recorded notes, unpacked once in the background for all windows of the plugin (juce::SharedResourcePointer). */
#pragma once
#include <juce_audio_formats/juce_audio_formats.h>
#include "BinaryData.h"
#include "flow.h"
class Notes : private juce::Thread
{
public:
    Notes() : juce::Thread("brass notes") {}
    ~Notes() override { stopThread(4000); }
    void start(int first) { const juce::ScopedLock l(lock); if (!begun) { begun = true; one = first; startThread(juce::Thread::Priority::normal); } }
    bool ready(int i) const { return bank.ready[i].load(std::memory_order_acquire) != nullptr; }
    bool all() const { for (int i = 0; i < hb::flow::NINST; i++) if (!ready(i)) return false; return true; }
    bool wait(int ms) { const auto end = juce::Time::getMillisecondCounter() + (juce::uint32)ms; while (!all() && isThreadRunning() && juce::Time::getMillisecondCounter() < end) juce::Thread::sleep(5); return all(); }
    hb::flow::Bank bank;
private:
    void run() override { for (int k = 0; k < hb::flow::NINST && !threadShouldExit(); k++) unpack((juce::jlimit(0, hb::flow::NINST - 1, one) + k) % hb::flow::NINST); }
    void unpack(int i)
    {
        int size = 0; const char *d = BinaryData::getNamedResource((juce::String(hb::flow::FILE_[i]) + "_ogg").toRawUTF8(), size); if (d == nullptr) return;
        juce::OggVorbisAudioFormat ogg; std::unique_ptr<juce::AudioFormatReader> r(ogg.createReaderFor(new juce::MemoryInputStream(d, (size_t)size, false), true)); if (r == nullptr) return;
        const int n = (int)r->lengthInSamples; auto &pcm = bank.pcm[i]; int need = 0; for (int j = 0; j < hb::flow::KIND[i].count; j++) need = juce::jmax(need, hb::flow::KIND[i].n[j].start + hb::flow::KIND[i].n[j].len + 8);
        pcm.assign((size_t)juce::jmax(n, need), 0); juce::AudioBuffer<float> b((int)r->numChannels, 32768);
        for (int at = 0; at < n; at += 32768) { if (threadShouldExit()) return; const int c = juce::jmin(32768, n - at); r->read(&b, 0, c, at, true, true); const float *s = b.getReadPointer(0); for (int k = 0; k < c; k++) pcm[(size_t)(at + k)] = (int16_t)juce::roundToInt(juce::jlimit(-1.f, 1.f, s[k]) * 32767.f); }
        bank.ready[i].store(pcm.data(), std::memory_order_release);
    }
    juce::CriticalSection lock; bool begun = false; int one = 0;
};
