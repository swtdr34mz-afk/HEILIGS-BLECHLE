/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (HEILIGS BLECHLE) */
#include "PluginProcessor.h"
#include "PluginEditor.h"
#include "WindowSize.h"
using namespace hbp;

juce::String hbp::shownAs(int p, float v)
{
    if (p == INST) return instName(juce::jlimit(0, NINSTR - 1, juce::roundToInt(v)));
    if (p == SAG) { const char *n[] = { "OFF", "LIGHT", "MEDIUM", "HEAVY" }; return n[juce::jlimit(0, 3, juce::roundToInt(v))]; }
    if (p == CLEAN) return v > .5f ? "ON" : "OFF";
    if (p == MODE) return v > .5f ? "POLY" : "SOLO";
    if (p == MPE) return v > .5f ? "ON" : "OFF";
    if (p >= MIXTUB && p <= MIXTPT && v < -29.5f) return "OFF";
    if (p == VOL || (p >= MIXTUB && p <= MIXTPT)) return (v > .05f ? "+" : "") + juce::String(v, 1) + " dB";
    if (p == RATE) return juce::String(v, 1) + " Hz";
    return juce::String(juce::roundToInt(v * 100));
}
juce::AudioProcessorValueTreeState::ParameterLayout BlechleProcessor::layout()
{
    juce::AudioProcessorValueTreeState::ParameterLayout l;
    for (int p = 0; p < NPARAM; p++) {
        auto &d = DEF[p]; const juce::ParameterID id { d.id, 1 }; const auto name = juce::String(d.name).toLowerCase();
        if (p == INST || p == MODE || p == MPE || p == SAG || p == CLEAN) { juce::StringArray a; for (int i = 0; i <= (int)d.hi; i++) a.add(shownAs(p, (float)i)); l.add(std::make_unique<juce::AudioParameterChoice>(id, name, a, (int)d.def)); continue; }
        l.add(std::make_unique<juce::AudioParameterFloat>(id, name, juce::NormalisableRange<float>(d.lo, d.hi), d.def, juce::AudioParameterFloatAttributes()
            .withStringFromValueFunction([p](float v, int) { return shownAs(p, v); })
            .withValueFromStringFunction([p](const juce::String &t) { return t.getFloatValue() * (p == VOL || p == RATE || p >= MIXTUB ? 1.f : .01f); })));
    }
    return l;
}
BlechleProcessor::BlechleProcessor()
    : AudioProcessor(BusesProperties().withOutput("Output", juce::AudioChannelSet::stereo(), true)), apvts(*this, nullptr, "BLECHLE", layout())
{
    for (int p = 0; p < NPARAM; p++) { params[p] = apvts.getParameter(DEF[p].id); raw[p] = apvts.getRawParameterValue(DEF[p].id); }
    if (const int k = juce::jlimit(0, 3, winsize::kept("sag", 2)); k != 2) params[SAG]->setValueNotifyingHost((float)k / 3.f);      /* it belongs to the way one plays: a new window starts with it */
}
bool BlechleProcessor::isBusesLayoutSupported(const BusesLayout &l) const { auto o = l.getMainOutputChannelSet(); return o == juce::AudioChannelSet::mono() || o == juce::AudioChannelSet::stereo(); }
void BlechleProcessor::prepareToPlay(double sr, int block)
{
    notes->start(juce::roundToInt(value(INST)) % hb::flow::NINST);
    band.prepare((float)sr); choir = hb::Brass(); choir.s.choir = true; choir.s.mono = false; choir.s.room = choir.s.stage = 0; choir.s.volume = .06f; choir.prepare((float)sr); room = hb::flow::Room(); room.prepare((float)sr); tape.prepare((float)sr); tape.set(value(TAPE)); tape.amt = tape.to; tape.tune();
    nheld = 0; soloNote = -1; pedal = false; std::fill(std::begin(waits), std::end(waits), false); std::fill(std::begin(isDown), std::end(isDown), false);
    cc2 = cc11 = 1; wheel = press1 = 0; swell = 0; guard.prepare((float)sr, .74f); untilControls = 0; quiet = 0; vol = juce::Decibels::decibelsToGain(value(VOL), -30.0f); hall = value(HALL); size = value(SIZE); stage = .06f + 1.55f * value(HALL);
    instNow = juce::roundToInt(value(INST)); polyNow = value(MODE) > .5f; for (int i = 0; i < 40; i++) controls(); gain = gainTo;
    L.assign((size_t)juce::jmax(block, 512), 0.f); R = L; setLatencySamples((int)(sr * .002f) + hb::Tape::LAG);
}
void BlechleProcessor::controls()
{
    auto g = [](float &a, float b) { a += (b - a) * .10f; }; const bool fingers = value(MPE) > .5f;
    blower.step(); const float turned = blower.wheel() ? 0.f : wheel;      /* (the mod wheel blows: it does nothing else then) */
    g(exprNow, blower.chosen() ? 1.f : juce::jlimit(0.f, 1.f, cc2 * cc11)); const float blow = blower.blown(); g(hall, value(HALL)); g(size, value(SIZE)); g(stage, juce::jmin(1.f, .06f + 1.55f * value(HALL)));      /* the first answers of the stage grow with the hall */
    tape.set(value(TAPE)); for (int i = 0; i < NMIX; i++) { const float x = value(MIXTUB + i); band.mix[mixOf(i)] = x < -29.5f ? 0.f : juce::Decibels::decibelsToGain(x); }
    gainTo = (instNow == CHOIR ? .1f : instNow == ENSEMBLE ? .080f : polyNow ? .092f : .165f);      /* so that chords still pass the guard */
    auto &s = band.s; g(s.slide, value(SLIDE)); g(s.tongue, value(TONGUE)); g(s.metal, value(METAL)); g(s.body, value(BODY)); g(s.life, value(LIFE)); g(s.vib, juce::jmin(1.2f, value(VIB) + turned * .8f)); g(s.vibHz, value(RATE)); s.sag = value(SAG) / 3.f; s.clean = value(CLEAN) > .5f; choir.s.cleanUp = s.clean ? 1.f : 0.f; band.expr = exprNow; band.blown = choir.chosen = blow; band.touchOnly = choir.touchOnly = blower.touch(); { float most = press1; if (fingers) for (float x : band.press) most = juce::jmax(most, x); hushTo = instNow == CHOIR ? swtd::Breath::fade(blow) : blower.down(most, 7); }      /* (the recorded players hardly get softer, only darker) */ band.push = press1; band.mpe = fingers;
    /* the choir breathes together, slowly; pressure or a breath controller takes over */
    swell += 32.f / (float)getSampleRate() / 5.2f; if (swell >= 1) swell -= 1; bool any = false; for (auto &p : choir.v) any |= p.on; if (!any) swell = 0;
    auto &c = choir.s; g(c.metal, value(METAL)); g(c.tongue, value(TONGUE)); g(c.life, value(LIFE)); g(c.vib, juce::jmin(1.f, value(VIB) + turned * .5f)); g(c.vibHz, value(RATE)); choir.expr = exprNow * (.86f + .18f * (.5f - .5f * std::cos(hb::TAU * swell))); choir.push = press1; choir.mpe = fingers; choir.bendAll = band.bendAll; for (int n = 0; n < 17; n++) { choir.press[n] = band.press[n]; choir.bend[n] = band.bend[n]; }
    room.set(hall, size, stage);
}
/* another instrument: before the block's notes, so that the first one already belongs to it */
void BlechleProcessor::choose() { const int in = juce::roundToInt(value(INST)); const bool poly = value(MODE) > .5f; if (in != instNow || poly != polyNow) { silence(); instNow = in; polyNow = poly; } }
void BlechleProcessor::silence() { band.allOff(); choir.allOff(); nheld = 0; soloNote = -1; std::fill(std::begin(waits), std::end(waits), false); std::fill(std::begin(isDown), std::end(isDown), false); }
/* one line that is bound: the last key wins, letting it go returns to the one still held */
void BlechleProcessor::press(int n, float v, int ch) { lift(-1 - n); if (nheld == 32) { for (int i = 1; i < 32; i++) held[i - 1] = held[i]; nheld--; } held[nheld++] = { n, v, ch }; }
void BlechleProcessor::lift(int code) { const int n = code < 0 ? -1 - code : code; int k = 0; for (int i = 0; i < nheld; i++) if (held[i].note != n) held[k++] = held[i]; nheld = k; }
/* where a soloist of POLY stands: a line stays in the middle, however its notes overlap. Only what is struck together (a chord) opens a little, low notes never */
float BlechleProcessor::seat(int n)
{
    static constexpr float AT[] = { 0, .22f, -.22f, .34f, -.34f, .12f, -.12f };
    inChord = samples - lastHit < (juce::int64)(.035 * getSampleRate()) ? inChord + 1 : 0; lastHit = samples;
    return AT[inChord % 7] * juce::jlimit(0.f, 1.f, (float)(n - 48) / 12.f);
}
void BlechleProcessor::play(int n, float v, int ch)
{
    auto &b = notes->bank; auto normal = [this] { float z = 0; for (int i = 0; i < 4; i++) z += dice.bi(); return z * .87f; };
    if (instNow == CHOIR) { if (blower.deaf()) v = .8f;      /* every key is a small section, nobody exactly together: the approved setting (tools/demos.py, d2) */
        struct Part { int in; float pan, g; }; Part p[4]; int k = 0; using namespace hb;
        /* the seven players of the approved choir; each comes in and leaves over a few keys, so that no key is a border */
        auto in = [&](int who, float pan, float g, int a, int b, int c, int d) { const float w = n < b ? (float)(n - a) / (float)(b - a) : n > c ? (float)(d - n) / (float)(d - c) : 1.f; if (w > .05f && k < 4) p[k++] = { who, pan, g * std::sqrt(juce::jmin(1.f, w)) }; };
        in(CONTRA, -.05f, 1.f, -9, -8, 33, 41); in(TUBA, -.1f + .22f * juce::jlimit(0.f, 1.f, (float)(38 - n) / 6.f), .85f, -9, -8, 41, 48); in(BASSBONE, .30f, .75f, 34, 41, 48, 56); in(EUPHONIUM, -.35f, .8f, 41, 48, 50, 58); in(TROMBONE, .55f, .6f, 48, 55, 57, 65); in(HORN, -.55f, .8f, 49, 56, 200, 201); in(FLUGEL, .3f, .5f, 56, 64, 200, 201);
        const float sag = value(SAG) / 3.f, wait = sag * (.002f + .075f * band.next()) * (1.25f - .5f * v);      /* OFF: exactly the approved choir */
        choir.noteOff(n); const float even = flow::dB(flow::even(CHOIR, (float)n, v)); for (int i = 0; i < k; i++) choir.noteOn(n, juce::jlimit(.05f, 1.f, .43f + .45f * v + .03f * normal()), p[i].in, ch, normal() * 4.5f, wait * (i ? .7f + .6f * band.next() : 1.f) + std::abs(normal()) * .014f + .006f * (float)i, p[i].pan, p[i].g * even); }
    else if (instNow == ENSEMBLE) { using namespace hb::flow; band.off(n);
        auto one = [&](int in, float vel, float pan, float soft = 0) { band.add(b, in, n, vel * v, ch, pan, normal() * 5, std::abs(normal()) * .009f, true, soft, vel); };
        /* nobody comes in or leaves from one key to the next: each has his own range and gets softer towards its ends */
        auto range = [n](std::initializer_list<std::pair<int, float>> l) { const std::pair<int, float> *a = nullptr; for (auto &b : l) { if (n <= b.first) return a == nullptr ? (n == b.first ? b.second : 0.f) : a->second + (b.second - a->second) * (float)(n - a->first) / (float)(b.first - a->first); a = &b; } return 0.f; };
        const float tub = n < 38 ? 1.f : range({ { 38, 1.f }, { 44, .72f }, { 50, .40f } }), tbn = range({ { 33, .32f }, { 39, .72f }, { 45, 1.f }, { 49, 1.f }, { 56, .72f }, { 64, .55f }, { 68, .38f } }), hrn = n > 58 ? 1 - .22f * juce::jmin(1.f, (float)(n - 58) / 11.f) : range({ { 43, .40f }, { 50, .75f }, { 55, 1.f }, { 58, 1.f } });
        const float tpt = n > 60 ? .48f + .14f * juce::jmin(1.f, (float)(n - 60) / 9.f) - .02f * (float)juce::jmax(0, n - 74) - .05f * juce::jlimit(0.f, 1.f, (float)(n - 73) / 4.f) : range({ { 56, .34f }, { 60, .48f } });
        if (tub > 0) one(TUB, tub, -.1f); if (tbn > 0) one(TBN, tbn, .40f); if (hrn > 0) one(HRN, hrn, -.5f); if (tpt > 0) one(TPT, tpt, .22f, .14f); }      /* (the trumpets stay round: tools/ens.py) */
    else if (polyNow) { band.off(n); band.add(b, instNow, n, v, ch, seat(n), normal() * 1.5f, std::abs(normal()) * .005f); }
    else { press(n, v, ch); soloNote = n; band.solo(b, instNow, n, v, ch); }
}
void BlechleProcessor::stop(int n)
{
    if (instNow >= CHOIR || polyNow) { choir.noteOff(n); band.off(n); return; }
    lift(n); if (n != soloNote) return;
    if (nheld > 0) { const auto h = held[nheld - 1]; soloNote = h.note; band.solo(notes->bank, instNow, h.note, h.vel, h.ch); } else { band.off(n); soloNote = -1; }
}
void BlechleProcessor::handle(const juce::MidiMessage &m)
{
    const int ch = juce::jlimit(1, 16, m.getChannel()); const bool own = value(MPE) > .5f && ch > 1;
    if (m.isNoteOn()) { if (tuning.skips(m.getNoteNumber())) return; const int n = m.getNoteNumber(); isDown[n] = true; waits[n] = false; play(n, m.getFloatVelocity(), ch); }
    else if (m.isNoteOff()) { const int n = m.getNoteNumber(); isDown[n] = false; if (pedal) waits[n] = true; else stop(n); }
    else if (m.isPitchWheel()) { const float x = (float)(m.getPitchWheelValue() - 8192) / 8192.f; if (own) band.bend[ch] = 48 * x; else band.bendAll = 2 * x; }
    else if (m.isChannelPressure()) { const float x = (float)m.getChannelPressureValue() / 127.f; if (own) band.press[ch] = x; else press1 = x; }
    else if (m.isAftertouch()) press1 = (float)m.getAfterTouchValue() / 127.f;
    else if (m.isAllNotesOff() || m.isAllSoundOff()) silence();
    else if (m.isController()) { const float x = (float)m.getControllerValue() / 127.f; switch (m.getControllerNumber()) {
        case 1: wheel = x; break; case 2: cc2 = .05f + 1.05f * x; break; case 11: cc11 = x; break;
        case 121:   /* all controllers back: the pedal is up */
        case 64: pedal = m.getControllerNumber() == 64 && x >= .5f; if (!pedal) for (int n = 0; n < 128; n++) if (waits[n]) { waits[n] = false; if (!isDown[n]) stop(n); } break; default: break; } }
}
void BlechleProcessor::render(float *l, float *r, int n)
{
    while (n > 0) {
        if (untilControls <= 0) { controls(); untilControls = 32; }
        const int k = juce::jmin(n, untilControls); float a[2][32] {}, c[2][32] {}; band.render(notes->bank, a[0], a[1], k); choir.render(c[0], c[1], k); const float to = juce::Decibels::decibelsToGain(value(VOL), -30.0f);
        for (int i = 0; i < k; i++) {
            vol += (to - vol) * .002f; gain += (gainTo - gain) * .0005f; const float gb = instNow == CHOIR ? .1f : gain;
            hushNow += (hushTo - hushNow) * .004f; float x = (gb * a[0][i] + 3.0f * c[0][i]) * hushNow, y = (gb * a[1][i] + 3.0f * c[1][i]) * hushNow; if (std::abs(x) + std::abs(y) > 1e-6f) quiet = 0; else if (quiet < 1 << 28) quiet++;
            if (quiet < (int)(getSampleRate() * 9)) room.run(x, y); else if (quiet == (int)(getSampleRate() * 9)) { room.clear(); const float a = tape.amt, b = tape.to; tape.prepare((float)getSampleRate()); tape.amt = a; tape.to = b; tape.tune(); }      /* nothing sounds: nothing is computed */
            if (quiet <= (int)(getSampleRate() * 9)) tape.run(x, y); else x = y = 0; x *= vol; y *= vol; guard.run(x, y);      /* the groups together, or VOLUME turned up; the bend at the top is only the last net */
            auto safe = [](float v) { return v > .9f ? .9f + .07f * std::tanh((v - .9f) / .07f) : v < -.9f ? -.9f + .07f * std::tanh((v + .9f) / .07f) : v; };
            l[i] = safe(x); r[i] = safe(y); if (!std::isfinite(l[i]) || !std::isfinite(r[i])) { l[i] = r[i] = 0; guard.prepare((float)getSampleRate(), .74f); room.clear(); tape.prepare((float)getSampleRate()); } }
        l += k; r += k; n -= k; untilControls -= k; }
}
void BlechleProcessor::processBlock(juce::AudioBuffer<float> &buf, juce::MidiBuffer &midi)
{
    juce::ScopedNoDenormals nd; tuning.update(); band.tuned = choir.tuned = tuning.semis; const int n = buf.getNumSamples(); if (L.empty()) return; if (isNonRealtime() && !loaded()) notes->wait(30000);
    auto out = [&](int from, int to) { while (from < to) { const int c = juce::jmin(to - from, (int)L.size()); render(L.data(), R.data(), c); samples += c;
        if (buf.getNumChannels() >= 2) { buf.copyFrom(0, from, L.data(), c); buf.copyFrom(1, from, R.data(), c); } else if (buf.getNumChannels() == 1) for (int i = 0; i < c; i++) buf.setSample(0, from + i, .5f * (L[(size_t)i] + R[(size_t)i]));
        from += c; } };
    choose(); int pos = 0;
    for (const auto meta : midi) { const int at = juce::jlimit(0, n, meta.samplePosition); if (at > pos) { out(pos, at); pos = at; } if (meta.numBytes > 3) continue; const auto m = meta.getMessage(); const bool blew = blower.take(m); if (!midiLearn.handle(m, *this, value(MPE) > .5f && m.getChannel() > 1) && !blew) handle(m); }
    if (pos < n) out(pos, n);
    for (int ch = 2; ch < buf.getNumChannels(); ch++) buf.clear(ch, 0, n);
    float e[5] {}; for (auto &p : band.p) if (p.on) e[p.in] = juce::jmax(e[p.in], juce::jlimit(0.f, 1.f, p.rel * band.blow(p))); for (auto &p : choir.v) if (p.on) e[4] = juce::jmax(e[4], juce::jlimit(0.f, 1.f, p.env * choir.expr * p.vel * 1.25f));
    for (int i = 0; i < 5; i++) breathShown[i] = e[i];
    for (int i = 0; i < 4; i++) levelShown[i] = band.level[i];
}
void BlechleProcessor::setCurrentProgram(int i)
{
    if (i < 0 || i >= getNumPrograms()) return;
    program = i; setUserName({}); { int in = (int)DEF[INST].def; for (auto &q : presets()[(size_t)i].set) if (q.p == INST) in = (int)q.v; soundInst = in; } float v[NPARAM]; for (int p = 0; p < NPARAM; p++) v[p] = DEF[p].def; for (auto &s : presets()[(size_t)i].set) v[s.p] = s.v;
    for (int p = 0; p < NPARAM; p++) if (ofTheSound(p)) params[p]->setValueNotifyingHost(params[p]->convertTo0to1(v[p]));
}
void BlechleProcessor::getStateInformation(juce::MemoryBlock &dest)
{
    auto st = apvts.copyState(); st.setProperty("uiScale", uiScale, nullptr); st.setProperty("program", program.load(), nullptr); st.setProperty("user", userName(), nullptr); st.setProperty("soundInst", soundInst.load(), nullptr); blower.save(st); midiLearn.save(st, *this);
    if (auto x = st.createXml()) copyXmlToBinary(*x, dest);
}
void BlechleProcessor::setStateInformation(const void *data, int size)
{
    if (auto x = getXmlFromBinary(data, size)) if (x->hasTagName(apvts.state.getType())) { auto t = juce::ValueTree::fromXml(*x); uiScale = (double)t.getProperty("uiScale", 0.0); program = juce::jlimit(0, getNumPrograms() - 1, (int)t.getProperty("program", 0)); setUserName(t.getProperty("user", "").toString()); soundInst = juce::jlimit(0, NINSTR - 1, (int)t.getProperty("soundInst", (int)DEF[INST].def)); blower.load(t); midiLearn.load(t, *this); apvts.replaceState(t); }
}
juce::AudioProcessorEditor *BlechleProcessor::createEditor() { return new BlechleEditor(*this); }
juce::AudioProcessor *JUCE_CALLTYPE createPluginFilter() { return new BlechleProcessor(); }
