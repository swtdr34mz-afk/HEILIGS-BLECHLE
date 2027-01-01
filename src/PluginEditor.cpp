/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (HEILIGS BLECHLE) */
#include "PluginEditor.h"
#include "SwtdGesture.h"
#include "WindowSize.h"
#include "UserPresets.h"
#include "TipsText.h"
#include "ManualText.h"
using namespace hb_ui; using namespace hbp; using juce::Colour;

/* the layout is that of tools/design/front.py */
namespace {
const Colour AMBER(0xffffa94a), INK(0xffffc98a);      /* one light for everything that shines: the amber of the street */
constexpr int YK = 818, FRAMES = 96, KNOB = 140;
constexpr int rowK[11] = { SLIDE, TONGUE, METAL, BODY, LIFE, VIB, RATE, HALL, SIZE, TAPE, VOL };
int col(int i) { return juce::roundToInt(50 + 1400.0 / 12 * (i + 0.5)); }
const juce::Rectangle<int> WINDOW(50, 44, 1400, 576), DISPLAY(1127, 645, 302, 32), PREV(1127, 645, 34, 32), NEXT(1395, 645, 34, 32), SAVE(1345, 645, 50, 32), NAME(1161, 645, 184, 32);
/* a square picture made for the screen's pixels, put exactly on them (while the window is being resized it only stretches) */
void exact(juce::Graphics &g, const juce::Image &im, const juce::Component &c)
{
    const float s = g.getInternalContext().getPhysicalPixelScaleFactor(), unit = (float)c.getWidth(); g.setOpacity(1.0f);
    auto snap = [s](int v) { const float at = (float)v * s; return (std::round(at) - at) / s; };
    if (std::abs((float)im.getWidth() - unit * s) < 1.0f) g.drawImageTransformed(im, juce::AffineTransform::scale(1.0f / s).translated(snap(c.getX()), snap(c.getY())));
    else g.drawImageTransformed(im, juce::AffineTransform::scale(unit / (float)im.getWidth()));
}
}

Control::Control(Panel &p, int pr) : param(pr), panel(p), shade(0.95f + 0.10f * (float)((pr * 37 + 11) % 26) / 25.0f) { setMouseCursor(juce::MouseCursor::UpDownResizeCursor); setTitle(DEF[pr].name); }
bool Control::hitTest(int x, int y) { const float c = (float)getWidth() * 0.5f - 7.0f; return juce::Point<float>((float)x, (float)y).getDistanceFrom({ c, c }) < 45.0f; }
/* traces of use, each knob its own: hair-thin scratches and a dull thumb mark on the cap, turning with it; dust in the grip */
void Control::wear(int size)
{
    juce::Graphics g(made); const float s = (float)size / KNOB, c = (float)size * 0.5f - 7 * s, cap = 34.0f * s; juce::Random r(param * 7919 + 13); const float turn = juce::degreesToRadians(drawn * 270.0f - 135.0f);
    { juce::Graphics::ScopedSaveState keep(g); juce::Path round; round.addEllipse(c - cap, c - cap, 2 * cap, 2 * cap); g.reduceClipRegion(round); g.addTransform(juce::AffineTransform::rotation(turn, c, c));
      const float a = r.nextFloat() * 6.28f, d = cap * (0.25f + 0.4f * r.nextFloat()), mx = c + d * std::cos(a), my = c + d * std::sin(a), m = cap * (0.45f + 0.35f * r.nextFloat());
      g.setGradientFill(juce::ColourGradient(Colour(0xff8a7a66).withAlpha(0.05f + 0.07f * r.nextFloat()), mx, my, Colour(0x008a7a66), mx + m, my, true)); g.fillEllipse(mx - m, my - m, 2 * m, 2 * m);
      for (int i = 3 + r.nextInt(5); i > 0; i--) { const float b = r.nextFloat() * 6.28f, e = cap * 0.9f * r.nextFloat(), x = c + e * std::cos(b), y = c + e * std::sin(b), w = r.nextFloat() * 6.28f, l = cap * (0.15f + 0.5f * r.nextFloat()); g.setColour((r.nextInt(3) ? juce::Colours::white : juce::Colours::black).withAlpha(0.05f + 0.10f * r.nextFloat())); g.drawLine(x, y, x + l * std::cos(w), y + l * std::sin(w), 0.55f * s); } }
    for (int i = 4 + r.nextInt(7); i > 0; i--) { const float b = r.nextFloat() * 6.28f + turn, e = (37.0f + 5 * r.nextFloat()) * s, q = (0.35f + 0.4f * r.nextFloat()) * s; g.setColour(Colour(0xffb8ab98).withAlpha(0.16f + 0.2f * r.nextFloat())); g.fillEllipse(c + e * std::cos(b) - q, c + e * std::sin(b) - q, 2 * q, 2 * q); }
}
void Control::paint(juce::Graphics &g)
{
    auto *pr = panel.proc.param(param); const float n = pr->getValue();
    if (!panel.look().knob.empty()) {
        if (!made.isValid() || std::abs(n - drawn) > 1e-5f || madeFor != panel.look().knobSize) {      /* between two pictures of the turn: both, by their share */
            drawn = n; madeFor = panel.look().knobSize; const float p = n * (FRAMES - 1); const int a = juce::jlimit(0, FRAMES - 2, (int)p); const int m = juce::roundToInt((p - (float)a) * 256), u = juce::roundToInt(shade * 256);
            const auto &A = panel.look().knob[(size_t)a], &B = panel.look().knob[(size_t)a + 1];
            made = juce::Image(juce::Image::ARGB, madeFor, madeFor, false, juce::SoftwareImageType());
            { juce::Image::BitmapData o(made, juce::Image::BitmapData::writeOnly), x(A, juce::Image::BitmapData::readOnly), y(B, juce::Image::BitmapData::readOnly);
            for (int r = 0; r < madeFor; r++) { auto *d = o.getLinePointer(r); auto *s = x.getLinePointer(r); auto *t = y.getLinePointer(r);
                for (int c = 0; c < madeFor * 4; c += 4) { const int al = t[c + juce::PixelARGB::indexA]; for (int k = 0; k < 4; k++) { const int v = (s[c + k] * (256 - m) + t[c + k] * m) >> 8; d[c + k] = (uint8_t)(k == juce::PixelARGB::indexA ? v : juce::jmin(al, v * u >> 8)); } } } }
            wear(madeFor); made = pics::finished(made);
        }
        exact(g, made, *this);
    }
    if (panel.proc.midiLearn.isLearning(pr->getParameterIndex())) { const float c = (float)getWidth() * 0.5f - 7; g.setColour(AMBER); g.drawEllipse(c - 49, c - 49, 98, 98, 2.5f); }
}
void Control::mouseEnter(const juce::MouseEvent &) { panel.show(param); }
void Control::mouseExit(const juce::MouseEvent &) { if (!open) panel.show(-1); }
void Control::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(param);
    if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    if (e.mods.isCommandDown()) return;      /* (typing a value: swtd::ValueEntry) */
    start = p->getValue(); open = true; swtd::gestureBegin(p); panel.show(param);
}
void Control::mouseDrag(const juce::MouseEvent &e)
{
    if (!open) return;
    auto *p = panel.proc.param(param); const float v = juce::jlimit(0.0f, 1.0f, start - (float)e.getDistanceFromDragStartY() / (e.mods.isShiftDown() ? 1100.0f : 240.0f));
    if (std::abs(v - p->getValue()) > 1e-6f) p->setValueNotifyingHost(v);
}
void Control::mouseUp(const juce::MouseEvent &) { if (!open) return; open = false; swtd::gestureEnd(panel.proc.param(param)); if (!isMouseOver()) panel.show(-1); }
void Control::mouseDoubleClick(const juce::MouseEvent &e)
{
    if (e.mods.isPopupMenu()) return;
    auto *p = panel.proc.param(param); swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->getDefaultValue()); start = p->getValue();
}
void Control::mouseWheelMove(const juce::MouseEvent &, const juce::MouseWheelDetails &w)
{
    const int s = swtd::wheelSteps(this, w); if (s == 0) return;
    auto *p = panel.proc.param(param); const float v = juce::jlimit(0.0f, 1.0f, p->getValue() + (float)s * 0.02f); if (std::abs(v - p->getValue()) < 1e-6f) return;
    swtd::gestureTouch(this, p); p->setValueNotifyingHost(v);
}


Pearl::Pearl(Panel &p, int pr, int v, juce::Point<int> at, juce::Rectangle<int> area) : param(pr), value(v), panel(p), centre(at) { setBounds(area); setMouseCursor(juce::MouseCursor::PointingHandCursor); setTitle(shownAs(pr, (float)v)); }
/* the groups are many players: POLY is lit, SOLO is the way back to one */
bool Pearl::on() const { if (param == MODE && juce::roundToInt(panel.proc.value(INST)) >= CHOIR) return value == 1; return juce::roundToInt(panel.proc.value(param)) == value; }
void Pearl::tick(float dt) { const float to = param == SAG ? std::array<float, 4> { 0.0f, 0.30f, 0.58f, 1.0f }[(size_t)juce::jlimit(0, 3, juce::roundToInt(panel.proc.value(SAG)))] : on() ? 1.0f : 0.0f; glow = glow < 0 ? to : glow + (to - glow) * juce::jmin(1.0f, dt * 16); if (std::abs(glow - to) < 0.01f) glow = to; if (std::abs(glow - shown) > 0.004f || panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) repaint(); }
void Pearl::paint(juce::Graphics &g)
{
    shown = glow; const auto c = (centre - getPosition()).toFloat(); const float k = juce::jmax(0.0f, glow);
    auto disc = [&](float r, juce::ColourGradient q) { g.setGradientFill(q); g.fillEllipse(c.x - r, c.y - r, 2 * r, 2 * r); };
    if (k < 1) { g.setColour(Colour(0xff080a0e).withAlpha(0.42f * (1 - k))); g.fillEllipse(c.x - 14.2f, c.y - 14.2f, 28.4f, 28.4f); }       /* unlit: the pearl rests in its own shade */
    {   /* traces of use, every pearl its own: a dull spot from the finger, a hair-thin scratch or two, grease at the rim */
        juce::Random r(param * 131 + value * 977 + 5); const float a = r.nextFloat() * 6.28f, d = 2 + 5 * r.nextFloat(), m = 7 + 5 * r.nextFloat(); juce::Graphics::ScopedSaveState keep(g); juce::Path round; round.addEllipse(c.x - 13.6f, c.y - 13.6f, 27.2f, 27.2f); g.reduceClipRegion(round);
        const juce::Point<float> q(c.x + d * std::cos(a), c.y + d * std::sin(a)); g.setGradientFill(juce::ColourGradient(Colour(0xff4a4034).withAlpha(0.16f + 0.12f * r.nextFloat()), q.x, q.y, Colour(0x004a4034), q.x + m, q.y, true)); g.fillEllipse(q.x - m, q.y - m, 2 * m, 2 * m);
        for (int i = 2 + r.nextInt(3); i > 0; i--) { const float b = r.nextFloat() * 6.28f, e = 10 * r.nextFloat(), w = r.nextFloat() * 6.28f, l = 4 + 9 * r.nextFloat(), x = c.x + e * std::cos(b), y = c.y + e * std::sin(b); g.setColour((r.nextInt(2) ? juce::Colours::white : juce::Colours::black).withAlpha(0.14f + 0.14f * r.nextFloat())); g.drawLine(x, y, x + l * std::cos(w), y + l * std::sin(w), 0.5f); }
        const float t = r.nextFloat() * 6.28f; juce::Path rim; rim.addCentredArc(c.x, c.y, 13, 13, 0, t, t + 1.2f + 1.5f * r.nextFloat(), true); g.setColour(Colour(0xff1d1812).withAlpha(0.20f + 0.15f * r.nextFloat())); g.strokePath(rim, juce::PathStrokeType(1.3f, juce::PathStrokeType::curved, juce::PathStrokeType::rounded));
    }
    if (k > 0) {
        const float rim = param == SAG || param == CLEAN ? 27.0f : 21.6f; juce::ColourGradient halo(AMBER.withAlpha(0.40f * k), c.x, c.y, AMBER.withAlpha(0.0f), c.x + rim, c.y, true); halo.addColour(0.50, AMBER.withAlpha(0.30f * k)); halo.addColour(0.74, AMBER.withAlpha(0.08f * k)); disc(rim, halo);
        juce::ColourGradient in(Colour(0xfffff0d8).withAlpha(0.96f * k), c.x, c.y, Colour(0xffe0761a).withAlpha(0.80f * k), c.x + 14.4f, c.y, true); in.addColour(0.45, Colour(0xffffc070).withAlpha(0.92f * k)); disc(14.4f, in); }
    if (panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) { g.setColour(AMBER); g.drawRoundedRectangle(getLocalBounds().toFloat().reduced(2), 6, 2); }
}
void Pearl::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(param); if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    if (param == INST) { panel.choose(value); return; }
    if (param == MODE && juce::roundToInt(panel.proc.value(INST)) >= CHOIR) { if (value == 1) { panel.say("MODE   POLY"); return; } panel.choose(juce::roundToInt(panel.proc.value(INST))); }
    const float to = p->convertTo0to1((float)(param == SAG ? (juce::roundToInt(panel.proc.value(SAG)) + 1) % 4 : param == MPE || param == CLEAN ? (on() ? 0 : 1) : value)); if (std::abs(to - p->getValue()) > 1e-6f) { swtd::gestureTouch(this, p); p->setValueNotifyingHost(to); }
    if (param == SAG) winsize::keep("sag", juce::roundToInt(panel.proc.value(SAG)));
    panel.say(juce::String(DEF[param].name) + "   " + shownAs(param, panel.proc.value(param)));
}

/* ---- the night: where the bells hang (window units), whose they are; -1: the three small ones belong to the ensemble */
namespace { struct Bell { float x, y, r; int inst; }; const Bell BELL[City::BELLS] = { { 700, 330, 206, CHOIR }, { 338, 400, 150, hb::flow::TUB }, { 1062, 400, 150, hb::flow::HRN }, { 115, 246, 106, hb::flow::TPT }, { 1285, 246, 106, hb::flow::TBN }, { 1295, 480, 78, ENSEMBLE }, { 105, 480, 78, ENSEMBLE }, { 398, 176, 56, ENSEMBLE } };
/* the lit windows of the machine: middle, half width, half height */
const float LIGHTS[][4] = { { 228, 152, 8, 31 }, { 260, 144, 8, 39 }, { 1172, 152, 8, 31 }, { 1140, 144, 8, 39 }, { 210, 519, 6, 31 }, { 1190, 519, 6, 31 }, { 1002, 178, 8, 30 }, { 1030, 169, 8, 39 }, { 1058, 178, 8, 30 } }; }
City::City(Panel &p) : panel(p) { setOpaque(true); for (int i = 0; i < NMIX; i++) { auto *f = faders.add(new Fader(p, i)); f->setBounds(Fader::x(i) - 48, 190, 154, 340); addChildComponent(f); } }
void City::fit(int w, int h) { night = pics::finished(pics::image(pics::sized("night_jpg", w, h))); deck = pics::finished(pics::image(pics::sized("mixer_jpg", w, h))); repaint(); }
void City::mixer(bool open) { if (open == mix) return; mix = open; for (auto *f : faders) f->setVisible(open); hover = -1; repaint(); }
int City::who(juce::Point<int> p) { for (auto &b : BELL) if (p.toFloat().getDistanceFrom({ b.x, b.y }) < b.r) return b.inst; return -1; }
void City::mouseMove(const juce::MouseEvent &e)
{
    const bool t = tabThere && tab().contains(e.getPosition()); if (t != tabOver) { tabOver = t; repaint(tab().expanded(4)); }
    const int h = t || mix ? -1 : who(e.getPosition()); setMouseCursor(t || h >= 0 ? juce::MouseCursor::PointingHandCursor : juce::MouseCursor::NormalCursor); if (h != hover) { hover = h; if (h >= 0) panel.say(instName(h), 900); }
}
void City::mouseExit(const juce::MouseEvent &) { hover = -1; if (tabOver) { tabOver = false; repaint(tab().expanded(4)); } }
void City::mouseDown(const juce::MouseEvent &e)
{
    if (tabThere && tab().contains(e.getPosition())) { mixer(!mix); return; }
    if (mix) return;
    if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, panel.proc.param(INST)); return; } if (const int i = who(e.getPosition()); i >= 0) panel.choose(i);
}
void City::step(float dt)
{
    const int inst = juce::roundToInt(panel.proc.value(INST)); float all = 0; if (const bool t = inst == ENSEMBLE; t != tabThere) { tabThere = t; if (!t) mixer(false); repaint(tab().expanded(4)); } if (mix) for (auto *f : faders) f->tick(dt);
    for (int i = 0; i < 5; i++) all = juce::jmax(all, panel.proc.breathOf(i));
    for (int i = 0; i < BELLS; i++) {
        const int who = BELL[i].inst; const bool lit = inst == who || (inst == ENSEMBLE && who < CHOIR) || (inst == CHOIR && (who == hb::flow::TUB || who == ENSEMBLE)); const float br = who < CHOIR ? panel.proc.breathOf(who) : 0, ch = panel.proc.breathOf(4);
        const float blown = who == CHOIR ? ch : who == ENSEMBLE ? (inst == ENSEMBLE || inst == CHOIR ? 0.8f * all : 0.0f) : juce::jmax(br, who == hb::flow::TUB ? 0.8f * ch : 0.0f), to = (lit ? 0.20f : hover == who ? 0.12f : 0.0f) + 0.80f * blown, shade = lit || blown > 0.02f ? 0.0f : hover == who ? 0.16f : 0.42f;
        if (first) { glow[i] = to; dim[i] = shade; } glow[i] += (to - glow[i]) * juce::jmin(1.0f, dt * (to > glow[i] ? 22.0f : 7.0f)); dim[i] += (shade - dim[i]) * juce::jmin(1.0f, dt * 7); if (std::abs(glow[i] - to) < 0.002f) glow[i] = to; if (std::abs(dim[i] - shade) < 0.002f) dim[i] = shade;
        if (first || std::abs(glow[i] - shown[i]) > 0.006f || std::abs(dim[i] - dimShown[i]) > 0.006f || (glow[i] == to && shown[i] != to) || (dim[i] == shade && dimShown[i] != shade)) { shown[i] = glow[i]; dimShown[i] = dim[i]; const float r = BELL[i].r * 1.5f; if (!mix) repaint(juce::Rectangle<float>(2 * r, 2 * r).withCentre({ BELL[i].x, BELL[i].y }).getSmallestIntegerContainer()); else for (int f = 0; f < NMIX; f++) if (mixOf(f) == who) repaint(juce::Rectangle<int>(166, 166).withCentre({ Fader::x(f), 110 })); } }
    town += (all - town) * juce::jmin(1.0f, dt * (all > town ? 9.0f : 1.6f)); if (all < 0.002f && town < 0.006f) town = 0;
    if (!mix && std::abs(town - townShown) > 0.012f || (town == 0 && townShown != 0)) { townShown = town; for (auto &l : LIGHTS) repaint(juce::Rectangle<float>(8 * l[2] + 40, 2 * l[3] + 60).withCentre({ l[0], l[1] }).getSmallestIntegerContainer()); }
    first = false;
}
/* one bell's light: in the city, and in the round windows of the mixer */
void City::bell(juce::Graphics &g, int i, juce::Point<float> p, float r, bool around)
{
    const float k = juce::jlimit(0.0f, 1.0f, shown[i]), d = dimShown[i], R = r * 1.48f; auto disc = [&](float q, juce::ColourGradient c) { g.setGradientFill(c); g.fillEllipse(p.x - q, p.y - q, 2 * q, 2 * q); };
    if (d > 0.003f) { g.setColour(Colour(0xff04060a).withAlpha(d)); g.fillEllipse(p.x - r, p.y - r, 2 * r, 2 * r); }
    if (k <= 0.003f) return;
    if (around) { juce::ColourGradient halo(Colour(0xffff9336).withAlpha(0.0f), p.x, p.y, Colour(0xffff9336).withAlpha(0.0f), p.x + R, p.y, true); halo.addColour(0.60, Colour(0xffff9336).withAlpha(0.0f)); halo.addColour(0.68, Colour(0xffff9336).withAlpha(0.20f * k)); halo.addColour(0.80, Colour(0xffff7a20).withAlpha(0.07f * k)); disc(R, halo); }      /* on the machine around it */
    juce::ColourGradient wall(Colour(0xffff9a3c).withAlpha(0.66f * k), p.x, p.y, Colour(0xffff7a1c).withAlpha(0.04f * k), p.x + r * 0.985f, p.y, true); wall.addColour(0.30, Colour(0xffff8a2c).withAlpha(0.52f * k)); wall.addColour(0.62, Colour(0xffff7a1c).withAlpha(0.20f * k)); disc(r * 0.985f, wall);
    const float t = r * (0.30f + 0.07f * k); juce::ColourGradient core(Colour(0xfffff0cf).withAlpha(juce::jmin(1.0f, 1.05f * k * k + 0.10f * k)), p.x, p.y, Colour(0x00ff9a3c), p.x + t, p.y, true); core.addColour(0.42, Colour(0xffffcf86).withAlpha(0.80f * k * k)); core.addColour(0.72, Colour(0xffffa44a).withAlpha(0.34f * k)); disc(t, core);      /* the throat, white hot at full breath */
}
void City::tabPaint(juce::Graphics &g)      /* the way into the mixer and back, in the middle below the great bell */
{
    if (!tabThere) return; const auto t = tab().toFloat(); g.setColour(Colour(0xff07090c).withAlpha(0.88f)); g.fillRoundedRectangle(t, 5); g.setColour(AMBER.withAlpha(tabOver ? 1.0f : 0.75f)); g.drawRoundedRectangle(t.reduced(0.6f), 4.6f, 1.1f);
    g.setColour(tabOver ? INK.brighter(0.2f) : INK); g.setFont(juce::Font(juce::FontOptions(panel.face)).withHeight(16).withExtraKerningFactor(0.12f)); g.drawText(mix ? "CITY" : "MIXER", t, juce::Justification::centred, false);
}
void City::paint(juce::Graphics &g)
{
    if (!night.isValid()) { g.fillAll(Colour(0xff05070b)); return; }
    g.setImageResamplingQuality(juce::Graphics::mediumResamplingQuality); g.drawImage(mix ? deck : night, getLocalBounds().toFloat());
    juce::Graphics::ScopedSaveState keep(g); juce::Path edge; edge.addRoundedRectangle(getLocalBounds().toFloat().reduced(2), 11); g.reduceClipRegion(edge); const auto clip = g.getClipBounds().toFloat();
    if (mix) {
        for (int f = 0; f < NMIX; f++) for (int i = 0; i < BELLS; i++) if (BELL[i].inst == mixOf(f)) {
            const juce::Point<float> p((float)Fader::x(f), 110); const float r = 80.5f, z = r / BELL[i].r; if (!clip.intersects(juce::Rectangle<float>(2 * r, 2 * r).withCentre(p))) continue;
            juce::Graphics::ScopedSaveState s(g); juce::Path round; round.addEllipse(p.x - r, p.y - r, 2 * r, 2 * r); g.reduceClipRegion(round); g.setImageResamplingQuality(juce::Graphics::highResamplingQuality);
            const float u = 1400.0f / (float)night.getWidth(); g.drawImageTransformed(night, juce::AffineTransform::scale(u).translated(-BELL[i].x, -BELL[i].y).scaled(z).translated(p.x, p.y)); bell(g, i, p, r, false);
            juce::ColourGradient in(juce::Colours::transparentBlack, p.x, p.y, juce::Colours::black.withAlpha(0.6f), p.x + r, p.y, true); in.addColour(0.86, juce::Colours::transparentBlack); g.setGradientFill(in); g.fillEllipse(p.x - r, p.y - r, 2 * r, 2 * r); }      /* the ring's shadow */
        tabPaint(g); return; }
    if (townShown > 0) for (auto &l : LIGHTS) { const float w = 3.4f * l[2] + 16, h = l[3] + 26; if (!clip.intersects(juce::Rectangle<float>(l[0] - w, l[1] - h, 2 * w, 2 * h))) continue; juce::ColourGradient q(Colour(0xffffb060).withAlpha(0.42f * townShown), 0, 0, Colour(0x00ff8a30), 1, 0, true); q.addColour(0.4, Colour(0xffff9a40).withAlpha(0.18f * townShown)); juce::Graphics::ScopedSaveState s(g); g.addTransform(juce::AffineTransform::scale(w, h).translated(l[0], l[1])); g.setGradientFill(q); g.fillEllipse(-1, -1, 2, 2); }
    for (int i = 0; i < BELLS; i++) { const float R = BELL[i].r * 1.48f; if (clip.intersects(juce::Rectangle<float>(BELL[i].x - R, BELL[i].y - R, 2 * R, 2 * R))) bell(g, i, { BELL[i].x, BELL[i].y }, BELL[i].r, true); }
    tabPaint(g);
}

Fader::Fader(Panel &p, int w) : Control(p, MIXTUB + w), which(w), panel(p) {}
float Fader::at() const { return (float)BOTTOM - panel.proc.param(param)->getValue() * (BOTTOM - TOP) - (float)getY(); }
bool Fader::hitTest(int x, int y) { return std::abs(x - 48) < 26 && std::abs((float)y - at()) < 37; }
void Fader::tick(float dt)
{
    const float in = juce::jlimit(0.0f, 1.0f, (juce::Decibels::gainToDecibels(panel.proc.level(mixOf(which)), -60.0f) + 34) / 44); meter = in > meter ? in : juce::jmax(in, meter - dt * 0.9f); const float v = panel.proc.param(param)->getValue();
    if (std::abs(v - drawn) > 1e-5f) { drawn = v; repaint(); panel.repaintDisplay(param); } if (std::abs(meter - meterShown) > 0.012f || (meter == 0 && meterShown != 0)) { meterShown = meter; repaint(134, TOP - getY() - 6, 20, BOTTOM - TOP + 16); }
    if (panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) repaint();
}
void Fader::paint(juce::Graphics &g)
{
    const int n = 20; const float top = (float)(TOP - getY()), h = (float)(BOTTOM - TOP) / n;      /* the meter: twenty small lamps behind the metal, lit from below */
    for (int i = 0; i < n; i++) { const float on = juce::jlimit(0.0f, 1.0f, meterShown * n - (float)i); const juce::Rectangle<float> r(140, top + (float)(n - 1 - i) * h + 2.2f, 8, h - 4.4f); g.setColour(Colour(0xff050505)); g.fillRoundedRectangle(r.expanded(1), 2); g.setColour(Colour(0xff3a2412)); g.fillRoundedRectangle(r, 1.6f); if (on > 0) { g.setColour(Colour(0xffff8a2c).withAlpha(0.20f * on)); g.fillRoundedRectangle(r.expanded(3, 2), 3); g.setColour((i > 17 ? Colour(0xffff6a2c) : Colour(0xffffb45c)).withAlpha(on)); g.fillRoundedRectangle(r, 1.6f); g.setColour(Colour(0xfffff0d0).withAlpha(0.55f * on)); g.fillRoundedRectangle(r.reduced(2.2f, 2.4f), 1); } }
    if (const auto &c = panel.caps; c.isValid()) { const int q = c.getHeight(); g.setImageResamplingQuality(juce::Graphics::highResamplingQuality); g.setOpacity(1); const float s = 106; g.drawImage(c, juce::roundToInt(48 + 5 - s / 2), juce::roundToInt(at() + 5 - s / 2), (int)s, (int)s, which * q, 0, q, q); }
    if (panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) { g.setColour(AMBER); g.drawRoundedRectangle(juce::Rectangle<float>(48 - 27, at() - 38, 54, 76), 6, 2); }
}

Breath::Breath(Panel &p) : swtd::BreathKey(p.proc.blower, "WHAT BLOWS THE BRASS"), panel(p) {}
void Breath::draw(juce::Graphics &g, const juce::String &says, float level, bool over)
{
    const auto f = juce::Font(juce::FontOptions(panel.face)).withHeight(17); const auto wide = f.withExtraKerningFactor(0.20f), close = f.withExtraKerningFactor(0.08f);
    const float a = juce::GlyphArrangement::getStringWidth(wide, "BREATH"), b = juce::GlyphArrangement::getStringWidth(close, says), gap = 8, edge = 22, y = 16, x = ((float)getWidth() - a - gap - b) * 0.5f, x1 = x + a + gap + b;
    /* the line along the foot of the panel stops for the words, as the ones at the top do: what lies just above it lies over it there */
    if (const auto &back = panel.look().back; back.isValid()) { const double k = (double)back.getWidth() / Panel::W; const int l = (int)(x - edge), w = (int)(x1 + edge) - l, sx = juce::roundToInt((getX() + l) * k), sy = juce::roundToInt((getY() + y - 17) * k); g.drawImage(back, l, (int)y - 5, w, 10, sx, sy, juce::roundToInt(w * k), juce::jmax(1, juce::roundToInt(10 * k))); }
    auto lit = [&](juce::Rectangle<float> r, juce::Justification j) { for (int i = 0; i < 8; i++) { const float q = (float)i * juce::MathConstants<float>::pi / 4; g.setColour(AMBER.withAlpha(0.055f)); g.drawText(says, r.translated(2.2f * std::cos(q), 2.2f * std::sin(q)), j, false); } g.setColour(over ? INK.brighter(0.2f) : INK); g.drawText(says, r, j, false); };
    g.setFont(wide); g.setColour(Colour(0xffd6b791).withAlpha(over ? 1.0f : 0.92f)); g.drawText("BREATH", juce::Rectangle<float>(x, y - 12, a + 4, 24), juce::Justification::centredLeft, false); g.setFont(close); lit({ x + a + gap, y - 12, b + 6, 24 }, juce::Justification::centredLeft);
    if (level >= 0) for (const bool left : { true, false }) thread(g, { left ? x - edge - 156 : x1 + edge + 6, y - 1, 150, 2 }, level, juce::Colours::transparentBlack, AMBER, INK, left);      /* and then it is the breath that lights it, away from the words */
}
Panel::Panel(BlechleProcessor &p) : proc(p), window(*this), blows(*this)
{
    setSize(W, H); setOpaque(true);
    { const auto m = pics::data("BarlowSemiBold_ttf"); face = juce::Typeface::createSystemTypefaceFor(m.getData(), m.getSize()); }
    window.setBounds(WINDOW); addAndMakeVisible(window);
    auto pearl = [&](int pr, int v, juce::Point<int> at, juce::Rectangle<int> r) { addAndMakeVisible(pearls.add(new Pearl(*this, pr, v, at, r))); };
    for (int i = 0; i < 3; i++) pearl(i < 2 ? MODE : MPE, i < 2 ? i : 1, { 74, 776 + 44 * i }, { 50, 754 + 44 * i, 98, 44 });
    pearl(SAG, 0, { 450, 661 }, { 420, 629, 96, 64 }); pearl(CLEAN, 1, { 1050, 661 }, { 984, 629, 96, 64 });
    for (int i = 0; i < 11; i++) { auto *c = controls.add(new Control(*this, rowK[i])); c->setBounds(col(i + 1) + 7 - KNOB / 2, YK + 7 - KNOB / 2, KNOB, KNOB); addAndMakeVisible(c); }
    help.withManual(kManual, "HEILIGS BLECHLE"); help.setBounds(244, 647, 28, 28); addAndMakeVisible(help); kofi.setBounds(280, 647, 28, 28); addAndMakeVisible(kofi);
    blows.setBounds(W / 2 - 340, 925, 680, 32); addAndMakeVisible(blows);
    tag = pics::load("swtdr34mztag_png"); caps = pics::finished(pics::load("caps_png"));
    entry.setBounds(NAME.reduced(2, 2)); entry.setFont(juce::Font(juce::FontOptions(face)).withHeight(20)); entry.setJustification(juce::Justification::centred); entry.setInputRestrictions(24); entry.setSelectAllWhenFocused(true); entry.setTextToShowWhenEmpty("NAME", AMBER.withAlpha(0.4f));
    entry.setColour(juce::TextEditor::backgroundColourId, Colour(0xff17130a)); entry.setColour(juce::TextEditor::outlineColourId, AMBER.withAlpha(0.5f)); entry.setColour(juce::TextEditor::focusedOutlineColourId, AMBER); entry.setColour(juce::TextEditor::textColourId, INK); entry.setColour(juce::TextEditor::highlightColourId, AMBER.withAlpha(0.35f)); entry.setColour(juce::TextEditor::highlightedTextColourId, juce::Colours::white);
    entry.onReturnKey = [this] { done(true); }; entry.onEscapeKey = [this] { done(false); }; addChildComponent(entry);
    startTimerHz(60);
}
/* a section: the knobs under its name, the name itself is the click */
std::vector<szoom::Section> Panel::sections()
{
    std::vector<szoom::Section> v; const float w = 1400.0f / 12;
    for (auto q : { std::pair<int, int> { 0, 2 }, { 3, 5 }, { 6, 7 }, { 8, 9 }, { 10, 11 } }) {
        const float x = 50 + w * (float)q.first, wide = w * (float)(q.second - q.first + 1);
        v.push_back({ { x + 2, 722, wide - 4, 194 }, juce::Rectangle<float>(x, 722, wide, 26).withSizeKeepingCentre(116, 26) }); }
    return v;
}
void Panel::fit(double s, double near)
{
    auto at = [s](int v) { return juce::jmax(1, juce::roundToInt(v * s)); }; bool changed = zoomed != (near > 0); zoomed = near > 0; near = juce::jmin(near, 2.0);
    if (std::abs(s - plain.px) > 1e-4) { window.fit(at(WINDOW.getWidth()), at(WINDOW.getHeight())); make(plain, s); changed = true; }
    if (zoomed && near <= s) near = s;
    if (zoomed && std::abs(near - closer.px) > 1e-4) { make(closer, near); changed = true; }
    if (changed) repaint();
}
void Panel::make(Look &l, double s)
{
    auto at = [s](int v) { return juce::jmax(1, juce::roundToInt(v * s)); }; l.px = s; auto &knob = l.knob;
    l.back = pics::finished(pics::image(pics::sized("panel_jpg", at(W), at(H))));
    const int knobSize = l.knobSize = at(KNOB); knob.clear(); for (int i = 0; i < FRAMES; i++) knob.emplace_back(juce::Image::ARGB, knobSize, knobSize, true, juce::SoftwareImageType());
    const auto sheet = pics::unpack(pics::load("knobs_jpg")), mask = pics::unpack(pics::load("knobs_alpha_png")); const int q = mask.w;
    auto put = [&](const std::vector<uint8_t> &src, int from, juce::Image &to) {      /* RGBA, premultiplied, scaled */
        std::vector<uint8_t> r((size_t)(to.getWidth() * to.getHeight() * 4)); pics::scale(src.data(), from, from, from * 4, r.data(), to.getWidth(), to.getHeight(), 4);
        juce::Image::BitmapData b(to, juce::Image::BitmapData::writeOnly); const uint8_t *c = r.data();
        for (int y = 0; y < to.getHeight(); y++) for (int x = 0; x < to.getWidth(); x++, c += 4) ((juce::PixelARGB *)b.getPixelPointer(x, y))->setARGB(c[3], juce::jmin(c[0], c[3]), juce::jmin(c[1], c[3]), juce::jmin(c[2], c[3]));
    };
    pics::each(FRAMES, [&](int i) {
        std::vector<uint8_t> t((size_t)(q * q * 4)); const int ox = i % 12 * q, oy = i / 12 * q;
        for (int y = 0; y < q; y++) for (int x = 0; x < q; x++) { const uint8_t *c = &sheet.p[(size_t)(((oy + y) * sheet.w + ox + x) * 3)]; uint8_t *o = &t[(size_t)((y * q + x) * 4)]; const int a = mask.p[(size_t)((y * q + x) * 3)]; for (int k = 0; k < 3; k++) o[k] = (uint8_t)(c[k] * a / 255); o[3] = (uint8_t)a; }
        put(t, q, knob[(size_t)i]);
    });
}
void Panel::paint(juce::Graphics &g)
{
    if (const auto &back = look().back; back.isValid()) g.drawImage(back, getLocalBounds().toFloat()); else g.fillAll(Colour(0xff0b0a0a));
    { const juce::Rectangle<float> m(71, 645, 242, 32); g.setGradientFill(juce::ColourGradient(Colour(0xff131211), m.getCentreX(), m.getCentreY(), Colour(0xff080808), m.getX(), m.getY(), true)); g.fillRoundedRectangle(m, 4); }
    if (tag.isValid()) { g.setOpacity(0.86f); g.drawImage(tag, juce::Rectangle<float>(80, 649, 156, 24), juce::RectanglePlacement::centred); g.setOpacity(1.0f); }
    const auto r = DISPLAY.toFloat(); g.setGradientFill(juce::ColourGradient(Colour(0xff151107), r.getCentreX(), r.getCentreY(), Colour(0xff080604), r.getX(), r.getY(), true)); g.fillRoundedRectangle(r, 4);
    const juce::String t = shown >= 0 ? juce::String(shown == VIB ? "DEPTH" : DEF[shown].name) + "   " + shownAs(shown, proc.value(shown)) : note.isNotEmpty() ? note : !proc.loaded() ? juce::String("LOADING") : soundName();
    { auto f = juce::Font(juce::FontOptions(face)).withHeight(21).withExtraKerningFactor(0.06f); const float w = juce::GlyphArrangement::getStringWidth(f, t), room = (float)NAME.getWidth() - 8; if (w > room) f = f.withHeight(juce::jmax(12.0f, 21 * room / w)); g.setFont(f); }
    for (int i = 0; i < 8; i++) { const float a = (float)i * juce::MathConstants<float>::pi / 4; g.setColour(AMBER.withAlpha(0.055f)); g.drawText(t, NAME.toFloat().translated(2.2f * std::cos(a), 2.2f * std::sin(a)), juce::Justification::centred, false); }
    g.setColour(INK); g.drawText(t, NAME, juce::Justification::centred, false);
    auto arrow = [&](juce::Rectangle<int> b, float d) { const auto c = b.getCentre().toFloat(); juce::Path p; p.addTriangle(c.x - d * 4, c.y - 7, c.x - d * 4, c.y + 7, c.x + d * 7, c.y); g.setColour(AMBER.withAlpha(0.9f)); g.fillPath(p); };
    arrow(PREV, -1); arrow(NEXT, 1);
    g.setColour(AMBER.withAlpha(0.8f)); g.setFont(juce::Font(juce::FontOptions(face)).withHeight(14).withExtraKerningFactor(0.06f)); g.drawText(entry.isVisible() ? "OK" : "SAVE", SAVE, juce::Justification::centred, false); g.drawRoundedRectangle(SAVE.toFloat().withSizeKeepingCentre(46, 20), 4, 1.0f);
    { juce::Graphics::ScopedSaveState s(g); juce::Path c; c.addRoundedRectangle(r, 4); g.reduceClipRegion(c); g.setGradientFill(juce::ColourGradient(juce::Colours::white.withAlpha(0.10f), r.getX() + 60, r.getY(), juce::Colours::transparentWhite, r.getX() + 90, r.getBottom() + 6, false)); g.fillRect(r); }
}
void Panel::repaintDisplay(int p) { if (p == shown) repaint(DISPLAY); }
void Panel::show(int p) { shown = p; repaint(DISPLAY.expanded(2)); }
void Panel::say(const juce::String &t, double ms) { note = t; noteEnd = juce::Time::getMillisecondCounterHiRes() + ms; repaint(DISPLAY.expanded(2)); }
void Panel::choose(int i)
{
    const int now = juce::roundToInt(proc.value(INST)); if (i == now) { if (i < CHOIR) { say(instName(i)); return; } i = lastSolo; }
    auto *p = proc.param(INST); swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->convertTo0to1((float)i)); say(instName(i));
}
/* the row: the built-in sounds, then the player's own */
void Panel::step(int d)
{
    done(false); const auto own = userpresets::names(); const int f = proc.getNumPrograms(), n = f + own.size(); const auto u = proc.userName(); const int at = u.isNotEmpty() && own.contains(u) ? f + own.indexOf(u) : proc.program.load(), to = (at + d + n) % n;
    if (to < f) proc.setCurrentProgram(to); else userpresets::load(proc, own[to - f]);
}
void Panel::askName() { entry.setText(proc.userName(), false); entry.setVisible(true); entry.grabKeyboardFocus(); repaint(DISPLAY); }
void Panel::done(bool keep)
{
    if (!entry.isVisible()) return;
    const auto t = entry.getText(); if (keep && t.trim().isEmpty()) return;
    entry.setVisible(false); repaint(DISPLAY);
    if (keep) { note = userpresets::save(proc, t, proc.userName()).isNotEmpty() ? "SAVED" : "NOT SAVED"; noteEnd = juce::Time::getMillisecondCounterHiRes() + 1300; }
}
void Panel::menu()
{
    enum { ASK = 1, OVER, DEL, OPEN, FACTORY = 100, OWN = 1000 }; const auto u = proc.userName(); const auto own = userpresets::names(); juce::PopupMenu m;
    for (int i = 0; i < proc.getNumPrograms(); i++) m.addItem(FACTORY + i, proc.getProgramName(i), true, u.isEmpty() && i == proc.program);
    if (!own.isEmpty()) { m.addSectionHeader("YOUR SOUNDS"); for (int i = 0; i < own.size(); i++) m.addItem(OWN + i, own[i], true, own[i] == u); }
    m.addSeparator(); if (u.isNotEmpty()) m.addItem(OVER, "Save \"" + u + "\""); m.addItem(ASK, "Save as..."); if (u.isNotEmpty() && own.contains(u)) { juce::PopupMenu d; d.addItem(DEL, "Yes, delete it"); m.addSubMenu("Delete \"" + u + "\"", d); } m.addItem(OPEN, "Open the folder");
    juce::Component::SafePointer<Panel> me(this);
    m.showMenuAsync(juce::PopupMenu::Options().withTargetComponent(this).withTargetScreenArea(localAreaToGlobal(DISPLAY)), [me, own, u](int r) {
        if (me == nullptr || r == 0) return;
        auto &p = me->proc;
        if (r >= OWN) userpresets::load(p, own[r - OWN]);
        else if (r >= FACTORY) p.setCurrentProgram(r - FACTORY);
        else if (r == ASK) me->askName();
        else if (r == OVER) { me->note = userpresets::save(p, u, u).isNotEmpty() ? "SAVED" : "NOT SAVED"; me->noteEnd = juce::Time::getMillisecondCounterHiRes() + 1300; me->repaint(DISPLAY); }
        else if (r == DEL) { userpresets::file(u).moveToTrash(); p.setCurrentProgram(p.program); }
        else if (r == OPEN) { userpresets::folder().createDirectory(); userpresets::folder().startAsProcess(); }
    });
}
juce::String Panel::at(juce::Point<int> p) const { return SAVE.contains(p) ? "SAVE" : NAME.contains(p) ? "THE DISPLAY" : ""; }
void Panel::mouseDown(const juce::MouseEvent &e)
{
    const auto at = e.getPosition();
    if (SAVE.contains(at)) { if (entry.isVisible()) done(true); else askName(); }
    else if (PREV.contains(at)) step(-1);
    else if (NEXT.contains(at)) step(1);
    else if (DISPLAY.contains(at)) menu();
    else done(false);
}
void Help::paint(juce::Graphics &g)
{
    const auto c = getLocalBounds().toFloat().reduced(1); const bool over = isMouseOver();
    g.setColour(Colour(0xff0b1012).withAlpha(over ? 1.0f : 0.85f)); g.fillEllipse(c); g.setColour(Colour(0xffffa94a).withAlpha(over ? 1.0f : 0.8f)); g.drawEllipse(c.reduced(0.6f), 1.2f);
    g.setFont(juce::Font(juce::FontOptions(c.getWidth() * 0.68f, juce::Font::bold))); g.drawText("?", c.translated(0, -0.3f), juce::Justification::centred);
}
void Panel::tick(float dt)
{
    if (const int i = juce::roundToInt(proc.value(INST)); i < CHOIR) lastSolo = i;
    window.step(dt); blows.tick(); for (auto *k : pearls) k->tick(dt);
    for (auto *c : controls) { auto *p = proc.param(c->param); if (std::abs(p->getValue() - c->drawn) > 1e-5f) { c->repaint(); if (c->param == shown) repaint(DISPLAY); } else if (proc.midiLearn.isLearning(p->getParameterIndex())) c->repaint(); }
    if (note.isNotEmpty() && juce::Time::getMillisecondCounterHiRes() > noteEnd) { note = {}; repaint(DISPLAY); }
    if (const auto now = proc.loaded() ? soundName() : juce::String("LOADING"); seen != now) { seen = now; repaint(DISPLAY); }
}
void Panel::timerCallback() { const double now = juce::Time::getMillisecondCounterHiRes(); const float dt = last > 0 ? (float)juce::jlimit(0.001, 0.05, (now - last) * 0.001) : 0.016f; last = now; tick(dt); }

BlechleEditor::BlechleEditor(BlechleProcessor &p) : AudioProcessorEditor(p), panel(p), zoom(*this, panel, Panel::W, Panel::H, Colour(0xffffa94a), Colour(0xffffa94a)), proc(p)
{
    addAndMakeVisible(panel); zoom.setSections(Panel::sections());
    setResizable(true, true); setResizeLimits(Panel::W * 2 / 5, Panel::H * 2 / 5, Panel::W * 2, Panel::H * 2); getConstrainer()->setFixedAspectRatio((double)Panel::W / Panel::H);
    const bool kept = proc.uiScale > 0.1; double s = kept ? proc.uiScale : winsize::last(0);
    if (auto *d = juce::Desktop::getInstance().getDisplays().getPrimaryDisplay()) { const auto a = d->userArea; const double part = s > 0.1 ? 0.92 : 0.70, most = juce::jmin(a.getWidth() * part / Panel::W, a.getHeight() * part / Panel::H); s = s > 0.1 ? juce::jmin(s, most) : juce::jmin(1.0, most); }
    if (s <= 0.1) s = 0.8;
    s = juce::jlimit(0.4, 2.0, s); setSize(juce::roundToInt(Panel::W * s), juce::roundToInt(Panel::H * s)); ready = true; sharp();
    tips = std::make_unique<swtd::Tips>(this, "heiligs-blechle", kTips);
    tips->setFinder([this](juce::Component &c, juce::Point<int> at) {
        swtd::Found f; if (auto *k = dynamic_cast<hb_ui::Control *>(&c)) { f.param = proc.param(k->param); f.label = k->param == VIB ? "DEPTH" : DEF[k->param].name; }
        else if (auto *b = dynamic_cast<hb_ui::Pearl *>(&c)) f.label = b->param == MPE || b->param == SAG || b->param == CLEAN ? juce::String(DEF[b->param].name) : shownAs(b->param, (float)b->value);
        else if (&c == &panel.window) f.label = juce::roundToInt(proc.value(INST)) == ENSEMBLE && (panel.window.mixing() || City::tab().contains(at)) ? "MIXER" : "THE BELLS";
        else if (&c == &panel.blows) f.label = "BREATH";
        else if (&c == &panel) f.label = panel.at(at);
        return f; });
    values = std::make_unique<swtd::ValueEntry>(this, *tips);
    welcome::firstRun("HEILIGS BLECHLE", false);
    if (welcome::pending("HEILIGS BLECHLE")) {
        welcome::Card::Info i; i.plugin = "HEILIGS BLECHLE"; i.title = "Heiligs Blechle"; i.signature = { "DEEP CHOIR", "ENSEMBLE", "NIGHT TRUMPET" }; i.glow = Colour(0xffffa94a);
        card = std::make_unique<welcome::Card>(i); card->onClose = [me = juce::Component::SafePointer<BlechleEditor>(this)] { if (me != nullptr) me->card.reset(); }; addAndMakeVisible(*card); card->setBounds(getLocalBounds());
    }
}
BlechleEditor::~BlechleEditor() { stopTimer(); if (proc.uiScale > 0.1) winsize::remember(proc.uiScale); }
double BlechleEditor::wanted() const
{
    double screen = 1; if (auto *d = juce::Desktop::getInstance().getDisplays().getDisplayForRect(getScreenBounds())) screen = d->scale;
    return juce::jlimit(0.3, 2.5, (double)getWidth() / Panel::W * screen * (double)juce::jmax(0.1f, juce::Component::getApproximateScaleFactorForComponent(this)));
}
void BlechleEditor::timerCallback()      /* also when the window moves to a screen with other pixels */
{
    const double s = wanted(), near = zoom.zoomedSection() < 0 ? 0.0 : s * panel.getTransform().mat00 * Panel::W / juce::jmax(1, getWidth());
    if (std::abs(near - nearBefore) < 1e-4) panel.fit(s, near);      /* (under way to a section: wait) */
    nearBefore = near; startTimer(150);
}
void BlechleEditor::resized()
{
    const float s = (float)getWidth() / (float)Panel::W; panel.setTopLeftPosition(0, 0); zoom.resized(); if (card != nullptr) card->setBounds(getLocalBounds());
    if (ready) { proc.uiScale = s; startTimer(160); }       /* while it is drawn larger the pictures only stretch */
}
